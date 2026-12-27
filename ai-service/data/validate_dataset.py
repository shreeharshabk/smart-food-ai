import json
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

LABELS_FILE = BASE_DIR / "labels.json"
DATASET_FILE = BASE_DIR / "raw" / "food_queries.jsonl"


def load_labels():
    with open(LABELS_FILE, "r", encoding="utf-8") as file:
        labels = json.load(file)

    return set(labels["intents"]), set(labels["entity_types"])


def validate_example(example, valid_intents, valid_entities):
    errors = []

    # Check required fields
    for field in ["text", "intent", "entities"]:
        if field not in example:
            errors.append(f"Missing required field: {field}")

    if errors:
        return errors

    text = example["text"]
    intent = example["intent"]
    entities = example["entities"]

    # Validate text
    if not isinstance(text, str) or not text.strip():
        errors.append("Text must be a non-empty string")
        return errors

    # Validate intent
    if intent not in valid_intents:
        errors.append(f"Invalid intent: {intent}")

    # Validate entities
    if not isinstance(entities, list):
        errors.append("Entities must be a list")
        return errors

    valid_spans = []

    for index, entity in enumerate(entities):
        if not isinstance(entity, dict):
            errors.append(f"Entity {index} must be an object")
            continue

        start = entity.get("start")
        end = entity.get("end")
        label = entity.get("label")

        if label not in valid_entities:
            errors.append(
                f"Entity {index}: Invalid label {label}"
            )

        # bool is a subclass of int, so use exact type checks.
        if type(start) is not int or type(end) is not int:
            errors.append(
                f"Entity {index}: Start and end must be integers"
            )
            continue

        if not (0 <= start < end <= len(text)):
            errors.append(
                f"Entity {index}: Invalid span [{start}, {end})"
            )
            continue

        extracted_text = text[start:end]

        # Optional: verify the intended entity text
        if "value" in entity and entity["value"] != extracted_text:
            errors.append(
                f"Entity {index}: Expected '{entity['value']}', "
                f"but span extracts '{extracted_text}'"
            )

        valid_spans.append((start, end))

    # Detect overlapping entities
    valid_spans.sort()

    for previous, current in zip(valid_spans, valid_spans[1:]):
        if current[0] < previous[1]:
            errors.append(
                f"Overlapping entities: {previous} and {current}"
            )

    return errors


def validate_dataset():
    valid_intents, valid_entities = load_labels()

    total = 0
    invalid = 0
    seen_queries = set()

    with open(DATASET_FILE, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            total += 1

            try:
                example = json.loads(line)
            except json.JSONDecodeError as error:
                print(f"Line {line_number}: Invalid JSON: {error}")
                invalid += 1
                continue

            if not isinstance(example, dict):
                print(f"Line {line_number}: Expected a JSON object")
                invalid += 1
                continue

            errors = validate_example(
                example,
                valid_intents,
                valid_entities
            )

            text = example.get("text")

            if isinstance(text, str):
                normalized_text = " ".join(
                    text.casefold().split()
                )

                if normalized_text in seen_queries:
                    errors.append("Duplicate query detected")

                seen_queries.add(normalized_text)

            if errors:
                invalid += 1

                print(f"\nLine {line_number}: FAILED")

                for error in errors:
                    print(f"  - {error}")

            else:
                print(f"Line {line_number}: PASSED")

    print("\nDataset Validation Summary")
    print("--------------------------")
    print(f"Total examples: {total}")
    print(f"Valid examples: {total - invalid}")
    print(f"Invalid examples: {invalid}")

    return invalid == 0 and total > 0


if __name__ == "__main__":
    try:
        success = validate_dataset()
    except (OSError, KeyError, ValueError) as error:
        print(f"Validation setup error: {error}")
        success = False

    sys.exit(0 if success else 1)
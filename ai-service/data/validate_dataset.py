import json
import sys
from pathlib import Path

# --------------------------------------------------
# 1. File paths
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

LABELS_FILE = BASE_DIR / "labels.json"

DATASET_FILES = [
    BASE_DIR / "processed" / "train.jsonl",
    BASE_DIR / "processed" / "validation.jsonl",
    BASE_DIR / "processed" / "test.jsonl",
]


# --------------------------------------------------
# 2. Load valid intent and entity labels
# --------------------------------------------------

def load_labels():
    with open(LABELS_FILE, "r", encoding="utf-8") as file:
        labels = json.load(file)

    valid_intents = set(labels["intents"])
    valid_entities = set(labels["entity_types"])

    return valid_intents, valid_entities


# --------------------------------------------------
# 3. Validate a single example
# --------------------------------------------------

def validate_example(example, valid_intents, valid_entities):
    errors = []

    # Check required fields
    required_fields = ["text", "intent", "entities"]

    for field in required_fields:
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
    if not isinstance(intent, str) or intent not in valid_intents:
        errors.append(f"Invalid intent: {intent}")

    # Validate entities
    if not isinstance(entities, list):
        errors.append("Entities must be a list")
        return errors

    valid_spans = []

    for index, entity in enumerate(entities):

        if not isinstance(entity, dict):
            errors.append(
                f"Entity {index}: Entity must be a JSON object"
            )
            continue

        start = entity.get("start")
        end = entity.get("end")
        label = entity.get("label")
        value = entity.get("value")

        # Validate entity label
        if not isinstance(label, str) or label not in valid_entities:
            errors.append(
                f"Entity {index}: Invalid entity label: {label}"
            )

        # Validate start and end types
        if type(start) is not int or type(end) is not int:
            errors.append(
                f"Entity {index}: Start and end must be integers"
            )
            continue

        # Validate character positions
        if not (0 <= start < end <= len(text)):
            errors.append(
                f"Entity {index}: Invalid span [{start}, {end})"
            )
            continue

        # Extract actual text using character positions
        extracted_text = text[start:end]

        # Validate entity value
        if not isinstance(value, str):
            errors.append(
                f"Entity {index}: Missing or invalid value"
            )
        elif extracted_text != value:
            errors.append(
                f"Entity {index}: Value mismatch. "
                f"Expected '{value}', "
                f"but extracted '{extracted_text}'"
            )

        valid_spans.append((start, end, label))

    # --------------------------------------------------
    # Check overlapping entities
    # --------------------------------------------------

    valid_spans.sort(key=lambda span: span[0])

    for previous, current in zip(
        valid_spans,
        valid_spans[1:]
    ):
        previous_start, previous_end, previous_label = previous
        current_start, current_end, current_label = current

        if current_start < previous_end:
            errors.append(
                f"Overlapping entities: "
                f"{previous_label}[{previous_start}, {previous_end}) "
                f"and "
                f"{current_label}[{current_start}, {current_end})"
            )

    return errors


# --------------------------------------------------
# 4. Normalize queries for duplicate detection
# --------------------------------------------------

def normalize_query(text):
    return " ".join(text.casefold().split())


# --------------------------------------------------
# 5. Validate all dataset files
# --------------------------------------------------

def validate_dataset():

    valid_intents, valid_entities = load_labels()

    total_examples = 0
    invalid_examples = 0

    # Track duplicates across all three datasets
    seen_queries = {}

    for dataset_file in DATASET_FILES:

        print(f"\nValidating dataset: {dataset_file.name}")
        print("-" * 50)

        if not dataset_file.exists():
            print(f"ERROR: File not found: {dataset_file}")
            return False

        file_total = 0
        file_invalid = 0

        with open(
            dataset_file,
            "r",
            encoding="utf-8"
        ) as file:

            for line_number, line in enumerate(file, start=1):

                if not line.strip():
                    continue

                total_examples += 1
                file_total += 1

                # Parse JSON
                try:
                    example = json.loads(line)

                except json.JSONDecodeError as error:
                    print(
                        f"Line {line_number}: Invalid JSON: {error}"
                    )

                    invalid_examples += 1
                    file_invalid += 1
                    continue

                # Ensure JSON object
                if not isinstance(example, dict):
                    print(
                        f"Line {line_number}: Expected a JSON object"
                    )

                    invalid_examples += 1
                    file_invalid += 1
                    continue

                # Validate fields and entities
                errors = validate_example(
                    example,
                    valid_intents,
                    valid_entities
                )

                # --------------------------------------
                # Duplicate detection
                # --------------------------------------

                text = example.get("text")

                if isinstance(text, str):

                    normalized = normalize_query(text)

                    if normalized in seen_queries:

                        previous_file, previous_line = (
                            seen_queries[normalized]
                        )

                        errors.append(
                            f"Duplicate query detected. "
                            f"Already exists in "
                            f"{previous_file}, line {previous_line}"
                        )

                    else:
                        seen_queries[normalized] = (
                            dataset_file.name,
                            line_number
                        )

                # --------------------------------------
                # Report validation results
                # --------------------------------------

                if errors:

                    invalid_examples += 1
                    file_invalid += 1

                    print(
                        f"\n{dataset_file.name}, "
                        f"Line {line_number}: FAILED"
                    )

                    for error in errors:
                        print(f"  - {error}")

        # ----------------------------------------------
        # Individual dataset summary
        # ----------------------------------------------

        print(f"\n{dataset_file.name} Summary")
        print(f"Total examples: {file_total}")
        print(f"Valid examples: {file_total - file_invalid}")
        print(f"Invalid examples: {file_invalid}")

    # --------------------------------------------------
    # Final validation summary
    # --------------------------------------------------

    print("\n" + "=" * 50)
    print("FINAL DATASET VALIDATION SUMMARY")
    print("=" * 50)

    print(f"Total examples: {total_examples}")
    print(f"Valid examples: {total_examples - invalid_examples}")
    print(f"Invalid examples: {invalid_examples}")

    if invalid_examples == 0 and total_examples > 0:
        print("\nSUCCESS: All dataset examples passed validation!")
        return True

    print("\nFAILED: Dataset contains validation errors.")
    return False


# --------------------------------------------------
# 6. Program entry point
# --------------------------------------------------

if __name__ == "__main__":

    try:
        success = validate_dataset()

    except (OSError, KeyError, ValueError) as error:
        print(f"Validation setup error: {error}")
        success = False

    sys.exit(0 if success else 1)
import json
import random
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "processed"

RANDOM_SEED = 42

TARGETS = {
    "train": 1500,
    "validation": 300,
    "test": 300,
}

# Values used to generate synthetic queries
VALUES = {
    "FOOD": [
        "Chicken Biryani",
        "Veg Biryani",
        "Paneer Biryani",
        "Masala Dosa",
        "Butter Chicken",
        "Paneer Butter Masala",
        "Veg Pizza",
        "Chicken Pizza",
        "Margherita Pizza",
        "Chicken Burger",
        "Veg Burger",
        "Fried Rice",
        "Chicken Fried Rice",
        "Gobi Manchurian",
        "Idli Vada",
        "French Fries",
        "Chicken Shawarma",
        "Chocolate Brownie",
        "Pasta",
        "Chicken Momos",
    ],
    "RESTAURANT": [
        "Meghana Foods",
        "Paradise Biryani",
        "Empire Restaurant",
        "Domino's Pizza",
        "Pizza Hut",
        "Burger King",
        "McDonald's",
        "KFC",
        "A2B",
        "Truffles",
    ],
    "PLATFORM": [
        "Swiggy",
        "Zomato",
        "Ownly",
        "Toing",
    ],
    "CARD": [
        "HDFC",
        "ICICI",
        "SBI",
        "Axis",
        "Kotak",
    ],
    "LOCATION": [
        "Bengaluru",
        "Hyderabad",
        "Chennai",
        "Mumbai",
        "Delhi",
        "Pune",
        "Whitefield",
        "Hoskote",
        "Electronic City",
        "Koramangala",
    ],
    "BUDGET": [
        "₹100",
        "₹150",
        "₹200",
        "₹250",
        "₹300",
        "₹350",
        "₹400",
        "₹450",
        "₹500",
        "₹600",
        "₹800",
        "₹1000",
    ],
}

# Different sentence structures for each dataset split.
# Keeping templates separate reduces exact-template leakage.
TEMPLATES = {
    "train": {
        "SEARCH_FOOD": [
            "Find {FOOD} under {BUDGET}",
            "Search for {FOOD} near {LOCATION}",
            "Show me {FOOD} from {RESTAURANT}",
            "I want {FOOD} within {BUDGET}",
        ],
        "COMPARE_PRICES": [
            "Compare {FOOD} prices on {PLATFORM} and {PLATFORM}",
            "Compare {FOOD} from {RESTAURANT} under {BUDGET}",
            "Which platform has cheaper {FOOD} in {LOCATION}",
            "Compare {FOOD} offers on {PLATFORM} using {CARD} card",
        ],
        "FIND_OFFERS": [
            "Show {CARD} card offers",
            "Find discounts for {FOOD} on {PLATFORM}",
            "Are there any {CARD} offers for {RESTAURANT}",
            "Find coupon offers for {FOOD} under {BUDGET}",
        ],
        "CHECK_AVAILABILITY": [
            "Is {RESTAURANT} available in {LOCATION}",
            "Can I order {FOOD} from {RESTAURANT}",
            "Check {FOOD} availability on {PLATFORM}",
            "Is {RESTAURANT} delivering to {LOCATION}",
        ],
        "RECOMMEND_FOOD": [
            "Recommend {FOOD} under {BUDGET}",
            "Suggest food from {RESTAURANT} within {BUDGET}",
            "What should I eat in {LOCATION} under {BUDGET}",
            "Recommend something like {FOOD} on {PLATFORM}",
        ],
    },
    "validation": {
        "SEARCH_FOOD": [
            "Can you find {FOOD} for less than {BUDGET}",
            "Look for {FOOD} around {LOCATION}",
        ],
        "COMPARE_PRICES": [
            "Where is {FOOD} cheaper between {PLATFORM} and {PLATFORM}",
            "Check the price difference for {FOOD} from {RESTAURANT}",
        ],
        "FIND_OFFERS": [
            "What discounts can I get with my {CARD} card",
            "Are coupons available for {FOOD} on {PLATFORM}",
        ],
        "CHECK_AVAILABILITY": [
            "Does {RESTAURANT} deliver {FOOD} to {LOCATION}",
            "Can I get {FOOD} through {PLATFORM}",
        ],
        "RECOMMEND_FOOD": [
            "What {FOOD} would you suggest below {BUDGET}",
            "Suggest a meal near {LOCATION} within {BUDGET}",
        ],
    },
    "test": {
        "SEARCH_FOOD": [
            "Help me locate {FOOD} below {BUDGET}",
            "I'm looking for {FOOD} in {LOCATION}",
        ],
        "COMPARE_PRICES": [
            "Which costs less for {FOOD}, {PLATFORM} or {PLATFORM}",
            "Tell me the cheapest option for {FOOD} from {RESTAURANT}",
        ],
        "FIND_OFFERS": [
            "Do I have any {CARD} discounts on {PLATFORM}",
            "Help me find deals on {FOOD} from {RESTAURANT}",
        ],
        "CHECK_AVAILABILITY": [
            "Can {RESTAURANT} send {FOOD} to {LOCATION}",
            "Tell me if {FOOD} is available through {PLATFORM}",
        ],
        "RECOMMEND_FOOD": [
            "Help me choose {FOOD} within {BUDGET}",
            "What would you recommend from {RESTAURANT} under {BUDGET}",
        ],
    },
}

PLACEHOLDER_PATTERN = re.compile(r"\{([A-Z_]+)\}")


def generate_example(template, intent, rng):
    """
    Replace placeholders and calculate entity positions.

    Each placeholder occurrence is annotated separately.
    """
    text_parts = []
    entities = []
    position = 0
    cursor = 0

    for match in PLACEHOLDER_PATTERN.finditer(template):
        # Add the text before the placeholder.
        prefix = template[cursor:match.start()]
        text_parts.append(prefix)
        position += len(prefix)

        label = match.group(1)

        if label not in VALUES:
            raise ValueError(f"Unknown placeholder: {label}")

        value = rng.choice(VALUES[label])

        start = position
        end = start + len(value)

        text_parts.append(value)

        entities.append({
            "start": start,
            "end": end,
            "label": label,
            "value": value,
        })

        position = end
        cursor = match.end()

    # Add the remaining template text.
    text_parts.append(template[cursor:])

    return {
        "text": "".join(text_parts),
        "intent": intent,
        "entities": entities,
    }


def generate_split(split_name, target, rng, used_queries):
    """
    Generate unique examples for a dataset split.

    Each intent receives an equal number of examples.
    """
    intent_templates = TEMPLATES[split_name]
    intents = list(intent_templates)

    if target % len(intents) != 0:
        raise ValueError("Target must be divisible by intent count")

    examples = []
    examples_per_intent = target // len(intents)

    for intent in intents:
        generated = 0
        attempts = 0
        max_attempts = examples_per_intent * 100

        while generated < examples_per_intent:
            attempts += 1

            if attempts > max_attempts:
                raise RuntimeError(
                    f"Could not generate enough unique {intent} "
                    f"examples for {split_name}"
                )

            template = rng.choice(intent_templates[intent])

            example = generate_example(
                template,
                intent,
                rng,
            )

            normalized = " ".join(
                example["text"].casefold().split()
            )

            if normalized in used_queries:
                continue

            used_queries.add(normalized)
            examples.append(example)
            generated += 1

    rng.shuffle(examples)

    return examples


def save_jsonl(path, examples):
    with open(path, "w", encoding="utf-8") as file:
        for example in examples:
            file.write(
                json.dumps(example, ensure_ascii=False) + "\n"
            )


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rng = random.Random(RANDOM_SEED)
    used_queries = set()

    for split_name, target in TARGETS.items():
        examples = generate_split(
            split_name,
            target,
            rng,
            used_queries,
        )

        output_file = OUTPUT_DIR / f"{split_name}.jsonl"

        save_jsonl(output_file, examples)

        print(
            f"{split_name}: {len(examples)} examples "
            f"saved to {output_file}"
        )

    print("\nDataset generation completed successfully!")


if __name__ == "__main__":
    main()
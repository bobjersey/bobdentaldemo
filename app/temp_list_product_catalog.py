import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS_PATH = ROOT / "data" / "documents.json"

PRODUCT_PATTERN = re.compile(
    r"\b(P\d{2}):\s*(.*?),\s*(OTC|prescription-only)\b",
    re.IGNORECASE,
)


def main():
    documents = json.loads(DOCUMENTS_PATH.read_text(encoding="utf-8"))

    count = 0
    for document in documents:
        text = document.get("text", "")
        scenario_tags = document.get("scenario_tags", [])

        for match in PRODUCT_PATTERN.finditer(text):
            product_id, name, classification = match.groups()
            scenario = scenario_tags[0] if scenario_tags else "unknown"

            print(
                f"{product_id} | {name.strip()} | "
                f"{classification.lower()} | {scenario}"
            )
            count += 1

    print(f"\nFound {count} product entries.")


if __name__ == "__main__":
    main()

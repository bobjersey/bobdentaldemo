import json
import re
from pathlib import Path


PRODUCT_PATTERN = re.compile(
    r"(P\d{2}): ([^,.]+), "
    r"(OTC|prescription-only in the fictional catalog)\."
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PRODUCT_IMAGE_DIR = PROJECT_ROOT / "assets" / "products"


def get_product_image_path(product_id: str) -> Path | None:
    path = PRODUCT_IMAGE_DIR / f"{product_id.lower()}A.png"
    return path if path.is_file() else None

def load_products(documents_path: Path) -> dict[str, dict[str, str]]:
    with documents_path.open(encoding="utf-8") as file:
        documents = json.load(file)

    products = {}

    for document in documents:
        if document.get("title") != "BobDentalDemo Fictional Product Catalog":
            continue

        for match in PRODUCT_PATTERN.finditer(document["text"]):
            product_id, name, classification = match.groups()
            scenario_tags = document.get("scenario_tags", [])

            products[product_id] = {
                "id": product_id,
                "name": name,
                "classification": (
                    "Prescription Only"
                    if classification.startswith("prescription-only")
                    else "OTC"
                ),
                "scenario": scenario_tags[0] if scenario_tags else "Unspecified",
                "source_title": document["title"],
                "source_section": document["section"],
                "source_id": document["source_id"],
                "catalog_entry": match.group(0),
            }

    for document in documents:
        product_id = document.get("product_id")
        if product_id in products and document.get("description"):
            products[product_id]["description"] = document["description"]
            products[product_id]["description_source_title"] = document["title"]
            products[product_id]["description_source_section"] = document["section"]
            products[product_id]["description_source_id"] = document["source_id"]

    return products


def link_product_names(text: str, products: dict[str, dict[str, str]]) -> str:
    # Replace longer names first so a shorter name can't match part of a longer one.
    for product in sorted(
        products.values(), key=lambda item: len(item["name"]), reverse=True
    ):
        name = product["name"]
        linked_name = f"[**{name}**](?product={product['id']})"

        # Handle the exact Streamlit format requested in the assistant prompt.
        text = text.replace(f":blue[**{name}**]", linked_name)

        # Also link any plain occurrences of that product name.
        text = re.sub(
            rf"(?<![\w\]]){re.escape(name)}(?![\w\[])",
            lambda _: linked_name,
            text,
        )

    return text


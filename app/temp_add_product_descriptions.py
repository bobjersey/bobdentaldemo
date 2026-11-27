import json
from pathlib import Path

DOCUMENTS_PATH = Path("/workspace/data/documents.json")

DESCRIPTIONS = {
    "P01": "A fictional toothpaste-format product grouped under gum care. Toothpaste is generally used with a toothbrush as part of oral care. The catalog does not specify this product's ingredients, directions, or demonstrated effects on gum symptoms.",
    "P02": "A fictional mouthrinse-format product grouped under gum care. Mouthrinse may be an addition to oral care, but it does not replace brushing and cleaning between teeth. The catalog does not specify this product's formula or demonstrated effects on gum symptoms.",
    "P03": "A fictional gum-care kit. The catalog does not list the kit's contents, so this page does not assume which products or tools it includes or what benefits it provides.",
    "P04": "A fictional topical-gel product in the gum-care category, labeled prescription-only in this catalog. It is presented as a dentist-directed concept; ingredients, directions, and specific effects are not provided.",
    "P05": "A fictional professional gum-care pack. The catalog labels it prescription-only but does not specify its contents, intended procedure, ingredients, or effects.",
    "P06": "A fictional toothpaste-format product grouped under tooth sensitivity. Products in this category may be designed around sensitivity concerns, but the catalog does not specify ingredients or establish that this fictional product reduces sensitivity.",
    "P07": "A fictional mouthrinse-format product grouped under tooth sensitivity. The catalog does not specify its formula, directions, or demonstrated effect on tooth sensitivity.",
    "P08": "A fictional daily sensitivity-care kit. The catalog does not list the kit's contents or establish that it reduces tooth sensitivity.",
    "P09": "A fictional topical-gel product in the tooth-sensitivity category, labeled prescription-only in this catalog. Ingredients, directions, and specific effects are not provided; the catalog label should not be interpreted as personal treatment advice.",
    "P10": "A fictional professional sensitivity-care pack. The catalog labels it prescription-only but does not specify its contents, ingredients, directions, or effects.",
    "P11": "A fictional toothpaste-format product grouped under cavity care. Some toothpastes contain fluoride, which is used in oral care to help prevent tooth decay, but this catalog does not say whether this fictional product contains fluoride or establish a cavity-prevention effect.",
    "P12": "A fictional mouthrinse-format product grouped under cavity care. Some mouthrinses contain fluoride, but the catalog does not specify this product's ingredients or establish that it prevents cavities.",
    "P13": "A fictional daily cavity-care kit. The catalog does not list its contents or specify ingredients, so it does not establish that the kit prevents cavities.",
    "P14": "A fictional topical-gel product in the cavity-care category, labeled prescription-only in this catalog. The catalog does not specify its ingredients, directions, or effects; it is not a recommendation for treatment.",
    "P15": "A fictional professional cavity-care pack. The catalog labels it prescription-only but does not specify its contents, ingredients, intended procedure, or effects.",
    "P16": "A fictional mouthrinse-format product grouped under dry-mouth care. Dry-mouth rinses are generally intended to moisturize the mouth, but the catalog does not specify this product's formula or establish how it performs.",
    "P17": "A fictional gel-format product grouped under dry-mouth care. Dry-mouth gels are generally intended to provide oral moisture, but the catalog does not specify this product's formula or establish how it performs.",
    "P18": "A fictional dry-mouth care kit. The catalog does not list its contents or establish what it does for dry-mouth symptoms.",
    "P19": "A fictional gel-format product in the dry-mouth category, labeled prescription-only in this catalog. The catalog does not specify ingredients, directions, or effects; the label is not personal treatment advice.",
    "P20": "A fictional professional dry-mouth care pack. The catalog labels it prescription-only but does not specify its contents, ingredients, intended procedure, or effects.",
}


def main():
    documents = json.loads(DOCUMENTS_PATH.read_text(encoding="utf-8"))

    existing_ids = {
        doc.get("source_id")
        for doc in documents
    }

    products = {
        "P01": ("BobDentalDemo Gum Care Paste", "gum bleeding or irritation"),
        "P02": ("BobDentalDemo Gentle Gum Rinse", "gum bleeding or irritation"),
        "P03": ("BobDentalDemo Gum Care Kit", "gum bleeding or irritation"),
        "P04": ("BobDentalDemo Dentist-Directed Gum Gel", "gum bleeding or irritation"),
        "P05": ("BobDentalDemo Professional Gum Care Pack", "gum bleeding or irritation"),
        "P06": ("BobDentalDemo Sensitivity Paste", "tooth sensitivity"),
        "P07": ("BobDentalDemo Sensitive Teeth Rinse", "tooth sensitivity"),
        "P08": ("BobDentalDemo Daily Sensitivity Kit", "tooth sensitivity"),
        "P09": ("BobDentalDemo Dentist-Directed Sensitivity Gel", "tooth sensitivity"),
        "P10": ("BobDentalDemo Professional Sensitivity Pack", "tooth sensitivity"),
        "P11": ("BobDentalDemo Cavity Care Paste", "cavity prevention"),
        "P12": ("BobDentalDemo Cavity Care Rinse", "cavity prevention"),
        "P13": ("BobDentalDemo Daily Cavity Care Kit", "cavity prevention"),
        "P14": ("BobDentalDemo Dentist-Directed Cavity Gel", "cavity prevention"),
        "P15": ("BobDentalDemo Professional Cavity Care Pack", "cavity prevention"),
        "P16": ("BobDentalDemo Dry Mouth Comfort Rinse", "dry mouth"),
        "P17": ("BobDentalDemo Dry Mouth Moisturizing Gel", "dry mouth"),
        "P18": ("BobDentalDemo Dry Mouth Care Kit", "dry mouth"),
        "P19": ("BobDentalDemo Dentist-Directed Dry Mouth Gel", "dry mouth"),
        "P20": ("BobDentalDemo Professional Dry Mouth Pack", "dry mouth"),
    }

    for product_id, (name, scenario) in products.items():
        source_id = f"BD-DESC-{product_id}"

        if source_id in existing_ids:
            continue

        description = DESCRIPTIONS[product_id]
        documents.append({
            "source_id": source_id,
            "title": "BobDentalDemo Fictional Product Description",
            "section": f"{product_id} — {name}",
            "text": description,
            "scenario_tags": [scenario],
            "approved": True,
            "fictional": True,
            "product_id": product_id,
            "product_name": name,
            "description": description,
        })

    DOCUMENTS_PATH.write_text(
        json.dumps(documents, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Updated {DOCUMENTS_PATH} with fictional product descriptions.")


if __name__ == "__main__":
    main()

import json
import re
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "documents.json"


def load_documents():
    with DATA_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def tokenize(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def retrieve(query, scenario=None, limit=4):
    query_terms = tokenize(query)
    matches = []

    for doc in load_documents():
        # Exclude unapproved or non-fictional demo material.
        if doc.get("approved") is not True or doc.get("fictional") is not True:
            continue

        # Apply scenario filter before scoring.
        if scenario and scenario.lower() not in {
            tag.lower() for tag in doc.get("scenario_tags", [])
        }:
            continue

        searchable = " ".join([
            doc.get("title", ""),
            doc.get("section", ""),
            doc.get("text", ""),
            " ".join(doc.get("scenario_tags", [])),
        ])
        score = len(query_terms & tokenize(searchable))

        if score:
            matches.append((score, doc))

    matches.sort(key=lambda item: item[0], reverse=True)

    return [
        {
            "source_id": doc["source_id"],
            "title": doc["title"],
            "section": doc["section"],
            "text": doc["text"],
            "score": score,
        }
        for score, doc in matches[:limit]
    ]


if __name__ == "__main__":
    results = retrieve(
        "What BobDentalDemo products are in the gum care category?",
        scenario="gum bleeding or irritation",
    )
    for item in results:
        print(f'{item["source_id"]} — {item["title"]} / {item["section"]}')
        print(item["text"])
        print()

    results = retrieve(
        "What BobDentalDemo products are for covity prevention?",
        scenario="cavity prevention",
    )
    for item in results:
        print(f'{item["source_id"]} — {item["title"]} / {item["section"]}')
        print(item["text"])
        print()

    results = retrieve(
        "What BobDentalDemo products are for dry mouth?",
        scenario="dry mouth",
    )
    for item in results:
        print(f'{item["source_id"]} — {item["title"]} / {item["section"]}')
        print(item["text"])
        print()

    results = retrieve(
        "What BobDentalDemo products are for tooth sensitivity?",
        scenario="tooth sensitivity",
    )
    for item in results:
        print(f'{item["source_id"]} — {item["title"]} / {item["section"]}')
        print(item["text"])
        print()

    results = retrieve(
        "What BobDentalDemo products are best for broken teeth?",
        scenario="tooth fractures",
    )
    if results:
        for item in results:
            print(f'{item["source_id"]} — {item["title"]} / {item["section"]}')
            print(item["text"])
            print()
    else:
        print(
            "I couldn't find information about broken teeth in the approved "
            "fictional BobDentalDemo documents. This catalog is for demonstration "
            "only; for a real dental concern, contact a qualified dental professional."
        )

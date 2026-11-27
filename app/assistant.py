from app.model_provider import generate_text
from app.retrieval import retrieve


def answer_question(query: str, scenario: str | None = None) -> str:
    documents = retrieve(query, scenario=scenario)

    if not documents:
        return (
            "I couldn't find information to answer that in the approved fictional "
            "BobDentalDemo documents. This catalog is for demonstration only. "
            "For a real dental concern, contact a qualified dental professional."
        )

    context = "\n\n".join(
        f'Source: "{doc["title"]}" — Section: "{doc["section"]}"\n'
        f'{doc["text"]}'
        for doc in documents
    )

    prompt = f"""You answer questions using only the fictional documents below.

Safety and grounding rules:
- BobDentalDemo and all products and documents are fictional demonstration content.
- Do not diagnose or provide personalized treatment advice.
- Do not claim a product is real, effective, or safe.
- Clearly preserve any prescription-only labeling stated in the documents.
- If the documents do not support an answer, say so.
- For real health concerns, say the catalog is fictional and direct the user to a qualified dental professional.
- Format each product name using Streamlit Markdown exactly like this:
:blue[**Exact Product Name**]
- Format classification of OTC exactly like this:
:green[**OTC**]
- Format classification of Prescription exactly like this:
:red[**Prescription Only**]
- Use only product names present in the retrieved documents. Do not output HTML tags.
- Cite supporting information using the exact source title and section shown in the context.
- Do not invent facts, products, or citations.
- When listing products, state each product's catalog classification (OTC or prescription-only) exactly as given in the documents, and cite the catalog source for those classifications. Do this on the next line and indented beneath the product name.


Retrieved documents:
{context}

User question: {query}

Answer:"""

    return generate_text(prompt)

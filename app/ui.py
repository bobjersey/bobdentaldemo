import os
import sys
from pathlib import Path
from google.auth.transport.requests import Request as GoogleAuthRequest
from google.oauth2.id_token import fetch_id_token

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import requests

from app.assistant import answer_question
from app.products import link_product_names, load_products
from app.products import get_product_image_path

API_BASE_URL = os.getenv(
    "HANDOFF_API_URL",
    "http://host.docker.internal:8000",
).rstrip("/")

st.set_page_config(
    page_title="BobDentalDemo",
    page_icon="🦷",
    layout="wide",
)

products = load_products(PROJECT_ROOT / "data" / "documents.json")
product_id = st.query_params.get("product")

if product_id:
    product = products.get(product_id)

    if product is None:
        st.error("That product page was not found in the fictional catalog.")
    else:
        image_col, details_col = st.columns([1, 1])

        with image_col:
            image_path = get_product_image_path(product["id"])
            if image_path:
                st.image(
                    str(image_path),
                    alt=product["name"],
                    use_container_width=True,
                )

        with details_col:
            st.title(product["name"])
            st.caption("Fictional product page — for demonstration only.")
            st.write(f"Scenario category: {product['scenario']}")

            if product["classification"] == "Prescription Only":
                st.error("Prescription Only — fictional catalog classification")
            else:
                st.success("OTC — fictional catalog classification")

            st.markdown("**Fictional product description**")
            st.write(product.get("description", "No description is available."))

            if product.get("description_source_id"):
                st.caption(
                    f'Source: "{product["description_source_title"]}" — '
                    f'Section: "{product["description_source_section"]}" '
                    f'({product["description_source_id"]})'
                )

            st.markdown("**Catalog entry**")
            st.write(product["catalog_entry"])

            st.caption(
                f'Source: "{product["source_title"]}" — '
                f'Section: "{product["source_section"]}" '
                f'({product["source_id"]})'
            )

    if st.button("Back to assistant"):
        del st.query_params["product"]
        st.rerun()

    st.stop()

SCENARIOS = [
    "Gum bleeding or irritation",
    "Tooth sensitivity",
    "Cavity prevention",
    "Dry mouth",
]

st.markdown(
    """
    <style>
    .stApp {
        background: #e9ecef;
        color: #18313a;
    }

    .block-container {
        max-width: 1440px;
        padding: 1.5rem 2rem 2rem;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #ffffff;
        border: 1px solid #e2eaea;
        border-radius: 18px;
        box-shadow: 0 8px 28px rgba(23, 53, 61, 0.06);
    }

    [data-testid="stImage"] img {
        border-radius: 14px;
    }

    [data-testid="stChatMessage"] {
        border-radius: 14px;
        padding: 0.75rem 1rem;
    }

    [data-testid="stChatInput"] {
        border-radius: 14px;
    }

    .stButton > button {
        min-height: 2.8rem;
        border-radius: 12px;
        font-weight: 600;
        border: 1px solid #d3e1df;
    }

    .stButton > button[kind="primary"] {
        background: #087f78;
        color: white;
        border: none;
    }

    @media (max-width: 760px) {
        .block-container {
            padding: 1rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

@st.dialog("Mock customer support chat", width="large")
def show_support_dialog(scenario: str, summary: str) -> None:
    st.markdown("### Customer support")
    st.info("Simulated status: waiting for a customer-service representative.")
    st.caption(
        "Demo only — no live agent will join, and no real chat is being started."
    )

    with st.chat_message("assistant"):
        st.write(
            "Welcome to BobDentalDemo mock support. "
            f"I see your selected scenario is **{scenario}**."
        )
        st.write("A fictional representative will be available shortly.")

    if st.button("Prepare mock support handoff", key="confirm_support_handoff"):
        submit_handoff("service", scenario, summary)


def submit_handoff(endpoint: str, scenario: str, summary: str) -> None:

    destination = "customer_service" if endpoint == "service" else "lms"

    payload = {
       "scenario": scenario,
       "summary": summary[:1000],
       "destination": destination,
       }

    try:
         
        headers = {}
        audience = os.getenv("HANDOFF_API_AUDIENCE")

        if audience:
            auth_request = GoogleAuthRequest()
            token = fetch_id_token(auth_request, audience)
            headers["Authorization"] = f"Bearer {token}"

        response = requests.post(
            f"{API_BASE_URL}/{endpoint}/handoff",
            json=payload,
            headers=headers,
            timeout=10,
        )
                 
        response.raise_for_status()
        result = response.json()
        st.success(result["message"])
        st.caption(f"Request ID: {result['request_id']}")
    except requests.RequestException as exc:
        if exc.response is not None:
            st.error(f"API error {exc.response.status_code}: {exc.response.text}")
        else:
            st.error(f"Could not reach the handoff API: {exc}")

@st.dialog("Mock LMS connection", width="large")
def show_lms_dialog(scenario: str, summary: str) -> None:
    logo_path = PROJECT_ROOT / "assets" / "bobdentaldemo-logo.jpeg"

    col_image, col_info = st.columns([1, 2], vertical_alignment="center")

    with col_image:
        st.image(str(logo_path), width='stretch')

    with col_info:
        st.subheader("BobDentalDemo Learning Portal")
        st.write("Suggested fictional training:")
        st.info(f"Product education for: {scenario}")
        st.caption("Demo only — this does not connect to a real LMS.")

    if st.button("Prepare mock LMS handoff", key="confirm_lms_handoff"):
        submit_handoff("lms", scenario, summary)


# Header
logo_col, title_col = st.columns([1, 5], vertical_alignment="center")

with logo_col:
    st.image(
        str(PROJECT_ROOT / "assets" / "bobdentaldemo-logo.jpeg"),
        width=150,
        alt="BobDentalDemo logo",
    )

with title_col:
    st.title("Professional Engagement Assistant")
    st.caption("Explore the fictional catalog and get answers from its demo documents.")

st.caption(
    "Fictional demonstration only. This catalog is not medical advice "
    "or a real product recommendation."
)

left, right = st.columns([0.9, 1.7], gap="large")

with left:
    with st.container(border=True):
        st.subheader("Your demo companion")
        st.image(
            str(PROJECT_ROOT / "assets" / "side-image.jpeg"),
            width="stretch",
            alt="Dog photo for this demo",
        )
        st.caption("A little company while you explore the demo.")

with right:
    with st.container(border=True):
        st.subheader("Ask the assistant")
        scenario = st.selectbox(
            "Choose a fictional scenario",
            SCENARIOS,
        )

        if "messages" not in st.session_state:
            st.session_state.messages = []

        chat_history = st.container(height=420)

        if not st.session_state.messages:
            with chat_history:
                st.info(
                    "Choose a scenario, then ask a question about the "
                    "fictional catalog."
                )

        for message in st.session_state.messages:
            with chat_history.chat_message(message["role"]):
                st.markdown(message["content"])

        if prompt := st.chat_input("Ask about the fictional catalog…"):
            st.session_state.messages.append(
                {"role": "user", "content": prompt}
            )

            with chat_history.chat_message("user"):
                st.markdown(prompt)

            with chat_history.chat_message("assistant"):
                with st.spinner("Searching the fictional documents…"):
                    try:
                        answer = answer_question(prompt, scenario=scenario)
                    except Exception:
                        answer = (
                            "The assistant is temporarily unavailable. "
                            "Please try again."
                        )

                display_answer = link_product_names(answer, products)
                st.markdown(display_answer)

            st.session_state.last_prompt = prompt
            st.session_state.last_answer = answer

            st.session_state.messages.append(
                {"role": "assistant", "content": display_answer}
            )

        handoff_summary = ""
        if st.session_state.get("last_answer"):
            handoff_summary = (
                f"User question: {st.session_state.last_prompt}\n\n"
                f"Assistant response: {st.session_state.last_answer}"
            )

        st.divider()
        st.caption("Need a demo handoff? Choose an option below.")

        col_lms, col_service = st.columns(2)

        with col_lms:
            if st.button(
                "Learning portal",
                disabled=not handoff_summary,
                width="stretch",
            ):
                show_lms_dialog(scenario, handoff_summary)

        with col_service:
            if st.button(
                "Customer support",
                disabled=not handoff_summary,
                width="stretch",
            ):
                show_support_dialog(scenario, handoff_summary)

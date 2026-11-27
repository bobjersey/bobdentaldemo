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

MOCK_SAMPLE_ADDRESSES = (
    "123 Demo Lane, Sample City",
    "456 Mock Road, Example Town",
)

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
def show_support_dialog(
    scenario: str,
    summary: str,
    last_answer: str,
) -> None:
    suggested_products = _products_mentioned_in_answer(last_answer)

    messages_key = f"support_messages_{scenario}"
    source_answer_key = f"support_source_answer_{scenario}"
    prompt_key = f"support_prompt_{scenario}"
    pending_prompt_key = f"support_pending_prompt_{scenario}"
    retailer_key = f"support_retailer_{scenario}"
    sample_address_key = f"support_sample_address_{scenario}"
    sample_result_key = f"support_sample_result_{scenario}"

    if (
        messages_key not in st.session_state
        or st.session_state.get(source_answer_key) != last_answer
    ):
        if suggested_products:
            product_list = "\n".join(
                f"- **{product['name']}** ({product['classification']})"
                for product in suggested_products
            )
            product_intro = (
                f"Your latest assistant answer for **{scenario}** mentioned "
                "these fictional "
                f"catalog products:\n\n{product_list}"
            )
        else:
            product_intro = (
                f"Your latest assistant answer for **{scenario}** didn't "
                "mention a specific "
                "catalog product. You can still ask me about the fictional "
                "catalog."
            )

        st.session_state[messages_key] = [
            {
                "role": "assistant",
                "content": (
                    f"Hi, I'm Maya, your fictional support guide.\n\n"
                    f"{product_intro}\n\n"
                    "Would you like to hear about one, request a mock retailer "
                    "connection, or ask me something else? This is a demo, "
                    "not a product recommendation."
                ),
            }
        ]
        st.session_state[source_answer_key] = last_answer

    avatar_col, intro_col = st.columns([1, 4], vertical_alignment="center")
    with avatar_col:
        st.markdown(
            """
            <style>
            .support-avatar {
                display: flex;
                justify-content: center;
                width: 100%;
            }
            .support-avatar svg {
                width: 112px;
                height: 128px;
            }
            .support-avatar .avatar-bob {
                transform-origin: 60px 112px;
                animation: support-bob 2.8s ease-in-out infinite;
            }
            .support-avatar .avatar-wave {
                transform-origin: 79px 87px;
                animation: support-wave 2.8s ease-in-out infinite;
            }
            @keyframes support-bob {
                0%, 100% { transform: translateY(0); }
                50% { transform: translateY(-4px); }
            }
            @keyframes support-wave {
                0%, 18%, 100% { transform: rotate(0); }
                8%, 14% { transform: rotate(-12deg); }
            }
            @media (prefers-reduced-motion: reduce) {
                .support-avatar .avatar-bob,
                .support-avatar .avatar-wave {
                    animation: none;
                }
            }
            </style>
            <div class="support-avatar" role="img"
                 aria-label="Animated illustration of Maya, a fictional woman customer support representative">
              <svg viewBox="0 0 120 136" xmlns="http://www.w3.org/2000/svg">
                <circle cx="60" cy="68" r="58" fill="#e2f4f0"/>
                <g class="avatar-bob">
                  <path d="M22 133c2-25 16-37 38-37s36 12 38 37" fill="#087f78"/>
                  <path d="M43 48c-9 4-13 13-13 29v23c0 8-5 13-10 18 13 3 21-4 23-13z" fill="#493346"/>
                  <path d="M77 48c9 4 13 13 13 29v23c0 8 5 13 10 18-13 3-21-4-23-13z" fill="#493346"/>
                  <path d="M51 79h18v23H51z" fill="#f3bd9f"/>
                  <ellipse cx="60" cy="59" rx="23" ry="28" fill="#f6c6a9"/>
                  <path d="M37 59c-2-26 10-38 27-36 17 2 24 13 20 34-4-4-6-10-6-16-9 8-22 11-40 10z" fill="#493346"/>
                  <path d="M45 62c3-2 6-2 9 0m12 0c3-2 6-2 9 0" fill="none" stroke="#493346" stroke-width="2" stroke-linecap="round"/>
                  <path d="M56 75c3 3 7 3 10 0" fill="none" stroke="#a95758" stroke-width="2" stroke-linecap="round"/>
                  <path d="M60 99l-9 12 9 7 9-7z" fill="#fff"/>
                  <g class="avatar-wave">
                    <path d="M78 104c5-12 9-19 13-26l9 5-10 27-12 8z" fill="#087f78"/>
                    <circle cx="96" cy="76" r="6" fill="#f6c6a9"/>
                  </g>
                </g>
              </svg>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with intro_col:
        st.markdown("### Maya · fictional support guide")
        st.caption(
            "Animated demo character — no live representative, retailer, or "
            "sample fulfillment is involved."
        )

    st.info(
        "Maya is our customer support representative."
    )

    pending_prompt = st.session_state.pop(pending_prompt_key, None)
    if pending_prompt:
        st.session_state[messages_key].append(
            {"role": "user", "content": pending_prompt}
        )
        with st.spinner("Maya is checking the fictional catalog…"):
            answer = answer_question(pending_prompt, scenario=scenario)
        st.session_state[messages_key].append(
            {"role": "assistant", "content": answer}
        )

    chat_history = st.container(height=320)
    with chat_history:
        for message in st.session_state[messages_key]:
            with st.chat_message(message["role"]):
                if message["role"] == "assistant":
                    st.markdown(link_product_names(message["content"], products))
                else:
                    st.write(message["content"])

    with st.form(f"support_chat_form_{scenario}"):
        st.text_input(
            "Message Maya",
            key=prompt_key,
            placeholder="Ask about a fictional catalog product…",
            help=(
                "Replies use Gemini and the fictional catalog. Don't include "
                "real addresses or personal information in your message."
            ),
        )
        st.form_submit_button(
            "Send message",
            on_click=_queue_support_message,
            args=(prompt_key, pending_prompt_key),
        )

    st.divider()
    retailer_col, sample_col = st.columns(2)
    with retailer_col:
        st.markdown("**Mock retailer connection**")
        st.caption("Simulates a referral; it does not contact a retailer.")
        if st.button("Prepare mock retailer connection", key=retailer_key):
            st.session_state[f"{retailer_key}_ready"] = True
        if st.session_state.get(f"{retailer_key}_ready"):
            st.success(
                "Mock retailer connection prepared. No retailer was contacted."
            )

    with sample_col:
        st.markdown("**Free sample request · demo only**")
        st.caption(
            "Choose a preset fictional address. Real addresses cannot be "
            "entered; the selection is cleared and never sent to a retailer "
            "or external API."
        )
        with st.form(f"support_sample_form_{scenario}"):
            st.selectbox(
                "Where should Maya send the mock samples?",
                ["", *MOCK_SAMPLE_ADDRESSES],
                format_func=lambda address: (
                    address or "Choose a fictional demo address"
                ),
                key=sample_address_key,
            )
            st.form_submit_button(
                "Request mock samples",
                on_click=_confirm_mock_sample_request,
                args=(sample_address_key, sample_result_key),
            )
        if sample_result_key in st.session_state:
            if st.session_state[sample_result_key]:
                st.success(
                    "Mock sample request noted. The selection was cleared and "
                    "not added to chat, logs, handoff requests, or external "
                    "services."
                )
            else:
                st.warning(
                    "Choose a fictional demo address to try the mock request."
                )

    st.divider()
    st.caption(
        "Prepare a separate mock customer-service handoff using the original "
        "assistant conversation:"
    )
    if st.button("Prepare mock support handoff", key="confirm_support_handoff"):
        submit_handoff("service", scenario, summary)


def _queue_support_message(prompt_key: str, pending_prompt_key: str) -> None:
    prompt = st.session_state.get(prompt_key, "").strip()
    if prompt:
        st.session_state[pending_prompt_key] = prompt
    st.session_state[prompt_key] = ""


def _products_mentioned_in_answer(
    answer: str,
) -> list[dict[str, str]]:
    normalized_answer = answer.casefold()
    mentioned_products = []

    for product in products.values():
        position = normalized_answer.find(product["name"].casefold())
        if position >= 0:
            mentioned_products.append((position, product))

    mentioned_products.sort(key=lambda item: item[0])
    return [product for _, product in mentioned_products]


def _confirm_mock_sample_request(address_key: str, result_key: str) -> None:
    demo_address = st.session_state.get(address_key, "")
    st.session_state[result_key] = demo_address in MOCK_SAMPLE_ADDRESSES
    st.session_state[address_key] = ""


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
                show_support_dialog(
                    scenario,
                    handoff_summary,
                    st.session_state.last_answer,
                )

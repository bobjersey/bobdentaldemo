# BobDentalDemo

BobDentalDemo is a demonstration dental product catalog and assistant built with Streamlit. It uses approved, fictional documents to answer questions with Google Gemini and provides simulated handoff workflows for customer service and learning management systems.

> The catalog, products, and documents are fictional. The app must not be used for real dental diagnosis or treatment advice.

## Features

- Searchable fictional dental product catalog
- Product detail pages with linked catalog entries and images
- Grounded assistant responses based on approved demo documents
- Prescriptive and OTC classification labels
- Scenario filtering for catalog questions
- Simulated LMS and customer-service handoffs
- Optional Google Cloud authentication for handoff requests

## Screenshots

Screenshots from the running application are stored in `assets/screenshots/`.

### Home

![BobDentalDemo home](assets/screenshots/home.png)

### Product detail

![BobDentalDemo product detail](assets/screenshots/product-detail.png)

### Assistant answer

![BobDentalDemo assistant answer](assets/screenshots/assistant-answer.png)

### Handoff

![BobDentalDemo handoff](assets/screenshots/handoff.png)

## Requirements

- Docker and Docker Compose, or
- Python 3.12+

The Python dependencies are listed in `requirements.txt`:

- Streamlit
- Google Gen AI SDK
- FastAPI and Uvicorn
- Requests
- Pillow
- Google Authentication

## Configuration

Set these environment variables as needed:

| Variable | Required | Description |
| --- | --- | --- |
| `GEMINI_API_KEY` | Yes for AI answers | Gemini API key |
| `GEMINI_MODEL` | No | Model override; defaults to `gemini-3.5-flash-lite` |
| `HANDOFF_API_URL` | No | Handoff API base URL; Docker default is `http://host.docker.internal:8000` |
| `HANDOFF_API_AUDIENCE` | No | Google Cloud audience used to fetch an identity token |
| `SERVICE` | No | Set to `api` to run the FastAPI mock service |
| `PORT` | No | Container listen port; defaults to `8080` |

Do not commit API keys or a `.env` file to source control. The Docker image excludes `.env`, and the API key should be supplied through the shell or an external secret mechanism.

## Run with Docker Compose

PowerShell:

```powershell
$env:GEMINI_API_KEY = "your-api-key"
docker compose up --build
```

Open http://localhost:8501.

Stop the demo:

```powershell
docker compose down
```

To run the mock handoff API separately:

```powershell
$env:SERVICE = "api"
uvicorn app.mock_routes:app --host 0.0.0.0 --port 8000
```

The Streamlit container's default handoff URL uses `host.docker.internal:8000`, allowing it to call an API exposed on the host.

## Run locally without Docker

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
$env:GEMINI_API_KEY = "your-api-key"
streamlit run app/ui.py --server.address 0.0.0.0 --server.port 8501
```

Run the mock API in another terminal:

```powershell
uvicorn app.mock_routes:app --host 127.0.0.1 --port 8000
```

Set `HANDOFF_API_URL` if the API does not use `http://host.docker.internal:8000`:

```powershell
$env:HANDOFF_API_URL = "http://127.0.0.1:8000"
```

## Architecture

The application has a Streamlit presentation layer and a small Python service layer:

1. The Streamlit UI loads fictional products from `data/documents.json`.
2. User questions pass to `app.assistant.answer_question`.
3. `app.retrieval.retrieve` filters approved and fictional documents, applies an optional scenario filter, and selects relevant text.
4. `app.assistant` constructs a grounded Gemini prompt containing only the retrieved context.
5. `app.model_provider.generate_text` reads `GEMINI_API_KEY` and calls the Gemini API.
6. Product names in generated responses are converted into links to product detail pages.
7. Handoff requests are posted to a configurable LMS or customer-service endpoint.

The Docker image uses one entrypoint for both modes. It starts Streamlit normally or runs the FastAPI mock handoff API when `SERVICE=api`. Optional handoffs use Google identity tokens when `HANDOFF_API_AUDIENCE` is configured.

## Project structure

```text
.
├── app/
│   ├── assistant.py          # Grounded assistant prompt and response flow
│   ├── mock_routes.py        # FastAPI mock LMS and customer-service handoffs
│   ├── model_provider.py     # Gemini client integration
│   ├── products.py           # Product parsing, catalog links, and image lookup
│   ├── retrieval.py          # Approved-document filtering and local text retrieval
│   ├── temp_*                # Temporary catalog maintenance scripts
│   └── ui.py                 # Streamlit interface and handoff UI
├── assets/
│   ├── bobdentaldemo-logo.jpeg
│   ├── products/             # Fictional product images
│   ├── screenshots/          # Application screenshots for GitHub
│   └── side-image.jpeg
├── data/
│   └── documents.json        # Approved fictional knowledge and catalog data
├── compose.yaml              # Streamlit container and environment configuration
├── Dockerfile                # Python image and Streamlit/API entrypoint
├── requirements.txt          # Python dependencies
└── README.md
```

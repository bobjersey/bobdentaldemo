FROM python:3.12-slim

WORKDIR /workspace

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["sh", "-c", "if [ \"$SERVICE\" = \"api\" ]; then exec uvicorn app.mock_routes:app --host 0.0.0.0 --port \"${PORT:-8080}\"; else exec streamlit run app/ui.py --server.address 0.0.0.0 --server.port \"${PORT:-8080}\" --server.headless true; fi"]

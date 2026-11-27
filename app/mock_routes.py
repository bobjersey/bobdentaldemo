from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI
from pydantic import BaseModel, Field
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("mock_handoff")

app = FastAPI(title="BobDentalDemo Mock Handoff API")


class HandoffRequest(BaseModel):
    scenario: str = Field(min_length=1, max_length=100)
    summary: str = Field(min_length=1, max_length=1000)
    destination: Literal["lms", "customer_service"]


class HandoffResponse(BaseModel):
    simulated: bool = True
    request_id: str
    destination: str
    status: str
    message: str
    created_at: str


@app.get("/health")
def health():
    return {"status": "ok", "mode": "mock"}


def create_handoff(request: HandoffRequest) -> HandoffResponse:
    labels = {
        "lms": "LMS",
        "customer_service": "customer service",
    }
    destination_label = labels[request.destination]
    logger.info(
    	"Mock handoff received: destination=%s scenario=%r summary=%r",
	request.destination,
	request.scenario,
	request.summary,
	)	

    return HandoffResponse(
        request_id=str(uuid4()),
        destination=request.destination,
        status="simulated",
        message=(
            f"Mock handoff prepared for {destination_label}. "
            "No information was actually sent."
        ),
        created_at=datetime.now(timezone.utc).isoformat(),
    )


@app.post("/lms/handoff", response_model=HandoffResponse)
def lms_handoff(request: HandoffRequest):
    request.destination = "lms"
    return create_handoff(request)


@app.post("/service/handoff", response_model=HandoffResponse)
def service_handoff(request: HandoffRequest):
    request.destination = "customer_service"
    return create_handoff(request)

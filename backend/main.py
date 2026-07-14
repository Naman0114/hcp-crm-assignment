from datetime import datetime
from typing import Any, Dict, List

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from agent import SalesAgent
from database import Interaction, get_session, init_db

app = FastAPI(title="HCP CRM Agent API")
agent = SalesAgent()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class InteractionRecord(BaseModel):
    hcp_name: str = ""
    interaction_type: str = "Call"
    interaction_date: str = ""
    interaction_time: str = ""
    attendees: str = ""
    topic_discussed: str = ""
    specialty: str = ""
    product: str = ""
    notes: str = ""
    next_step: str = ""


class ChatRequest(BaseModel):
    message: str


class AgentResponse(BaseModel):
    response: str
    tools_used: List[str]
    updated_fields: Dict[str, Any] = Field(default_factory=dict)
    timestamp: str


@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/interactions", response_model=Dict[str, Any])
def create_interaction(payload: InteractionRecord, db: Session = Depends(get_session)):
    record = Interaction(
        hcp_name=payload.hcp_name,
        specialty=payload.specialty,
        product=payload.product,
        notes=payload.notes,
        next_step=payload.next_step,
        interaction_type=payload.interaction_type,
        interaction_date=payload.interaction_date,
        interaction_time=payload.interaction_time,
        attendees=payload.attendees,
        topic_discussed=payload.topic_discussed,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "status": "saved",
        "record": {
            "id": record.id,
            "hcp_name": record.hcp_name,
            "interaction_type": record.interaction_type,
            "interaction_date": record.interaction_date,
            "interaction_time": record.interaction_time,
            "attendees": record.attendees,
            "topic_discussed": record.topic_discussed,
            "specialty": record.specialty,
            "product": record.product,
            "notes": record.notes,
            "next_step": record.next_step,
            "saved_at": record.created_at.isoformat(),
        },
    }


@app.post("/chat", response_model=AgentResponse)
def chat(payload: ChatRequest):
    result = agent.run(payload.message)
    return AgentResponse(
        response=result["response"],
        tools_used=result["tools_used"],
        updated_fields=result.get("updated_fields", {}),
        timestamp=datetime.utcnow().isoformat(),
    )

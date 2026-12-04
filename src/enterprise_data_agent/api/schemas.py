"""Request schemas for the HTTP API."""
from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    sql: str = Field(min_length=1)


class WriteProposalRequest(BaseModel):
    sql: str = Field(min_length=1)
    preview_select: str | None = None


class ViewProposalRequest(BaseModel):
    view_name: str = Field(min_length=1)
    select_sql: str = Field(min_length=1)
    description: str = ""


class DaxRequest(BaseModel):
    dax: str = Field(min_length=1)


class AgentRequest(BaseModel):
    question: str = Field(min_length=1)
    session_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=128,
        pattern=r"^[A-Za-z0-9_.:-]+$",
    )


class ApprovalActionRequest(BaseModel):
    approver: str = "operator"

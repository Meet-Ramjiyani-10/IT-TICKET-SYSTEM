from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class UserDTO(BaseModel):
    id: str
    email: Optional[str] = None
    name: str = "User"


class LoginResponse(BaseModel):
    token: str
    user: UserDTO


class PredictionRequest(BaseModel):
    priority: str
    impact: str
    urgency: str
    category: str
    subcategory: str
    opened_at: datetime


class PredictionResponse(BaseModel):
    breach_probability: float
    breach_flag: bool


class TicketCreateRequest(BaseModel):
    model_config = ConfigDict(extra="allow")

    title: str
    description: str
    category: str
    subcategory: Optional[str] = None
    priority: str
    impact: Optional[str] = None
    urgency: Optional[str] = None
    assignee: Optional[str] = None
    reporter_name: Optional[str] = None
    reporter_email: Optional[str] = None
    reporter_department: Optional[str] = None
    environment: Optional[str] = None
    location: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    opened_at: Optional[datetime] = None
    attachments: list[str] = Field(default_factory=list)
    slaPrediction: Optional[dict[str, Any]] = None


class TicketUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="allow")

    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    priority: Optional[str] = None
    impact: Optional[str] = None
    urgency: Optional[str] = None
    status: Optional[str] = None
    assignee: Optional[str] = None
    predicted_risk: Optional[int] = None
    resolved_at: Optional[datetime] = None
    csat_score: Optional[float] = None
    tags: Optional[list[str]] = None
    attachments: Optional[list[str]] = None

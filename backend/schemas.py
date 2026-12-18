"""Pydantic schemas for FastAPI requests and responses."""

from typing import Dict, List, Optional, Union
from pydantic import BaseModel, Field, field_validator


class SourceReference(BaseModel):
    """Document citation returned alongside an AI answer."""

    source: str
    page: Optional[Union[int, str]] = None
    state: Optional[str] = None
    similarity: Optional[float] = None


class ChatRequest(BaseModel):
    """Incoming agricultural advisory question from the frontend."""

    question: str = Field(..., min_length=1, max_length=2000)
    crop: Optional[str] = Field(default=None, max_length=50)
    state: Optional[str] = Field(default="Telangana", max_length=80)
    language: str = Field(default="en", max_length=10)

    @field_validator("question")
    @classmethod
    def validate_question_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Question cannot be empty or whitespace only.")
        return cleaned


class ChatResponse(BaseModel):
    """Grounded RAG response payload."""

    answer: str
    sources: List[SourceReference]
    detected_crop: Optional[str] = None
    state: str
    language: str = "en"


class HealthResponse(BaseModel):
    """Service health and RAG readiness status."""

    status: str
    rag_loaded: bool
    index_exists: bool
    metadata_exists: bool
    gemini_configured: bool
    indexed_vectors: Optional[int] = None


class CropInfo(BaseModel):
    """Supported crop descriptor for frontend selectors."""

    id: str
    name: str
    description: str
    emoji: str


class StateInfo(BaseModel):
    """State/region availability descriptor."""

    id: str
    name: str
    enabled: bool
    status_label: str


class LanguageInfo(BaseModel):
    """Language availability descriptor."""

    code: str
    name: str
    native_name: str
    enabled: bool
    status_label: str


class MetadataResponse(BaseModel):
    """Supported crops, states, languages, and knowledge base metadata."""

    default_state: str
    crops: List[CropInfo]
    states: List[StateInfo]
    languages: List[LanguageInfo]
    knowledge_base: List[str]
    features: Dict[str, str]

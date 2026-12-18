
"""Metadata endpoint exposing supported crops, states, and languages."""

from fastapi import APIRouter

from backend.config import DEFAULT_STATE
from backend.schemas import (
    CropInfo,
    LanguageInfo,
    MetadataResponse,
    StateInfo,
)

router = APIRouter(tags=["metadata"])

CROPS = [
    CropInfo(
        id="paddy",
        name="Paddy",
        description="Rice cultivation and nursery management",
        emoji="🌾",
    ),
    CropInfo(
        id="cotton",
        name="Cotton",
        description="Fibre crop and bollworm advisories",
        emoji="🌱",
    ),
    CropInfo(
        id="maize",
        name="Maize",
        description="Cereal crop cultivation and pest care",
        emoji="🌽",
    ),
    CropInfo(
        id="chilli",
        name="Chilli",
        description="Spice crop management and advisories",
        emoji="🌶️",
    ),
    CropInfo(
        id="turmeric",
        name="Turmeric",
        description="Rhizome crop cultivation practices",
        emoji="🟠",
    ),
]

STATES = [
    StateInfo(
        id="telangana",
        name="Telangana",
        enabled=True,
        status_label="Active",
    ),
    StateInfo(
        id="andhra_pradesh",
        name="Andhra Pradesh",
        enabled=False,
        status_label="Coming Soon",
    ),
    StateInfo(
        id="karnataka",
        name="Karnataka",
        enabled=False,
        status_label="Coming Soon",
    ),
    StateInfo(
        id="maharashtra",
        name="Maharashtra",
        enabled=False,
        status_label="Coming Soon",
    ),
]

LANGUAGES = [
    LanguageInfo(
        code="te",
        name="Telugu",
        native_name="తెలుగు",
        enabled=True,
        status_label="Active",
    ),
    LanguageInfo(
        code="en",
        name="English",
        native_name="English",
        enabled=True,
        status_label="Active",
    ),
    LanguageInfo(
        code="hi",
        name="Hindi",
        native_name="हिन्दी",
        enabled=False,
        status_label="Coming Soon",
    ),
]


@router.get("/metadata", response_model=MetadataResponse)
async def get_metadata() -> MetadataResponse:

    return MetadataResponse(
        default_state=DEFAULT_STATE,
        crops=CROPS,
        states=STATES,
        languages=LANGUAGES,
        knowledge_base=[
            "ICAR En-Kharif Agro-Advisories for Farmers 2025.pdf",
            "ICAR-Kharif-Agro-Advisories-for-Farmers-2025__multi-language.pdf",
            "Technical-Compendium-Climate-Resilient-Agriculture-Telangana.pdf",
        ],
        features={
            "rag_chat": "active",
            "multilingual": "active",
            "crop_vision": "planned",
            "chat_history_db": "planned",
        },
    )

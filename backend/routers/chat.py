
"""Chat and crop-image advisory endpoints."""

from typing import Optional

from fastapi import (
    APIRouter,
    HTTPException,
    UploadFile,
    File,
    Form,
)

from backend.config import DEFAULT_STATE
from backend.schemas import ChatRequest, ChatResponse, SourceReference
from backend.services.rag_service import rag_service

router = APIRouter(tags=["chat"])

MAX_IMAGE_SIZE = 5 * 1024 * 1024

ALLOWED_IMAGE_TYPES = {
    "image/jpeg",
    "image/png",
}


def validate_request(state: str, language: str):
    requested_state = (state or DEFAULT_STATE).strip()

    if requested_state.casefold() != DEFAULT_STATE.casefold():
        raise HTTPException(
            status_code=400,
            detail="Currently only Telangana is supported.",
        )

    requested_language = (language or "en").strip().lower()

    if requested_language not in {"en", "te"}:
        raise HTTPException(
            status_code=400,
            detail="Currently supported languages are English and Telugu.",
        )

    return requested_state, requested_language


def build_response(result, requested_language):
    sources = [
        SourceReference(**src)
        for src in result.get("sources", [])
    ]

    return ChatResponse(
        answer=result["answer"],
        sources=sources,
        detected_crop=result.get("detected_crop"),
        state=result.get("state", DEFAULT_STATE),
        language=result.get("language", requested_language),
    )


@router.post("/chat", response_model=ChatResponse)
async def ask_agronomist(payload: ChatRequest) -> ChatResponse:

    requested_state, requested_language = validate_request(
        payload.state,
        payload.language,
    )

    try:
        result = await rag_service.ask_async(
            question=payload.question,
            crop=payload.crop,
            state=requested_state,
            language=requested_language,
        )

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="Agricultural vector store files are missing or unavailable.",
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=503,
            detail="AI service configuration is incomplete or invalid.",
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate an agricultural answer. Please try again.",
        ) from exc

    return build_response(result, requested_language)


@router.post("/chat/image", response_model=ChatResponse)
async def ask_agronomist_with_image(
    image: UploadFile = File(...),
    question: str = Form(""),
    crop: Optional[str] = Form(None),
    state: str = Form(DEFAULT_STATE),
    language: str = Form("en"),
) -> ChatResponse:

    requested_state, requested_language = validate_request(
        state,
        language,
    )

    if image.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Please upload a JPG, JPEG, or PNG image.",
        )

    image_bytes = await image.read(MAX_IMAGE_SIZE + 1)
    await image.close()

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded image is empty.",
        )

    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 5 MB.",
        )

    mime_type = image.content_type

    try:
        observations = await rag_service.analyze_image_async(
            image_bytes=image_bytes,
            mime_type=mime_type,
            question=question.strip(),
        )

        farmer_question = question.strip() or (
            "Please examine this uploaded crop photograph "
            "and provide relevant agricultural guidance."
        )

        combined_question = f"""
FARMER'S QUESTION:
{farmer_question}

OBSERVATIONS FROM THE UPLOADED CROP IMAGE:
{observations}

IMPORTANT:
Treat image observations as preliminary visual clues,
not as a confirmed disease or pest diagnosis.
Use the retrieved agricultural documents as evidence
for the final advisory.
"""

        result = await rag_service.ask_async(
            question=combined_question,
            crop=crop,
            state=requested_state,
            language=requested_language,
        )

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="Agricultural vector store files are missing or unavailable.",
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=503,
            detail="AI service configuration is incomplete or invalid.",
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to analyze the crop image or generate an "
                "agricultural answer. Please try again."
            ),
        ) from exc

    return build_response(result, requested_language)

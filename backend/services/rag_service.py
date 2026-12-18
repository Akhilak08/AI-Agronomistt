
"""Lazy-initialized adapter connecting FastAPI to the existing RAG engine."""

import asyncio
import sys
import threading
from typing import Any, Dict, Optional

from backend.config import PROJECT_ROOT, DEFAULT_STATE

SUPPORTED_CROPS = {"paddy", "cotton", "maize", "chilli", "turmeric"}
SUPPORTED_LANGUAGES = {"en", "te"}


class RagService:
    """Thread-safe, lazy wrapper around the existing RAG engine."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._answer_generator_module: Any = None
        self._retriever_module: Any = None

    @property
    def is_loaded(self) -> bool:
        return self._answer_generator_module is not None

    def ensure_loaded(self) -> None:
        if self._answer_generator_module is not None:
            return

        with self._lock:
            if self._answer_generator_module is not None:
                return

            project_root_str = str(PROJECT_ROOT)

            if project_root_str not in sys.path:
                sys.path.insert(0, project_root_str)

            import rag.answer_generator as answer_generator_module
            import rag.retriever as retriever_module

            self._answer_generator_module = answer_generator_module
            self._retriever_module = retriever_module

    def get_indexed_vector_count(self) -> Optional[int]:
        if not self.is_loaded:
            return None

        return int(self._answer_generator_module.retriever.index.ntotal)

    def _build_effective_question(
        self,
        question: str,
        crop: Optional[str],
        state: Optional[str],
    ) -> str:
        effective = question.strip()

        if crop:
            normalized_crop = crop.strip().lower()

            if (
                normalized_crop in SUPPORTED_CROPS
                and self._retriever_module.detect_crop(effective) is None
            ):
                effective = f"{normalized_crop}: {effective}"

        if state:
            normalized_state = state.strip()

            if (
                normalized_state
                and normalized_state.casefold() != DEFAULT_STATE.casefold()
                and self._retriever_module.detect_state(effective) is None
            ):
                effective = f"{effective} ({normalized_state})"

        return effective

    def ask(
        self,
        question: str,
        crop: Optional[str] = None,
        state: Optional[str] = None,
        language: str = "en",
    ) -> Dict[str, Any]:

        self.ensure_loaded()

        normalized_language = (language or "en").strip().lower()

        if normalized_language not in SUPPORTED_LANGUAGES:
            raise ValueError("Unsupported language.")

        effective_question = self._build_effective_question(
            question,
            crop,
            state,
        )

        # Pass the selected language to the existing Gemini answer generator.
        result = self._answer_generator_module.generate_answer(
            effective_question,
            language=normalized_language,
        )

        detected_crop = self._retriever_module.detect_crop(effective_question)

        resolved_state = (
            self._retriever_module.detect_state(effective_question)
            or DEFAULT_STATE
        )

        raw_sources = result.get("sources", []) if isinstance(result, dict) else []

        sources = [
            {
                "source": str(item.get("source", "Unknown")),
                "page": item.get("page"),
                "state": item.get("state"),
                "similarity": item.get("similarity"),
            }
            for item in raw_sources
            if isinstance(item, dict)
        ]

        answer = (
            result.get("answer", "")
            if isinstance(result, dict)
            else str(result)
        )

        return {
            "answer": answer,
            "sources": sources,
            "detected_crop": detected_crop,
            "state": resolved_state,
            "language": normalized_language,
        }

    async def ask_async(
        self,
        question: str,
        crop: Optional[str] = None,
        state: Optional[str] = None,
        language: str = "en",
    ) -> Dict[str, Any]:

        return await asyncio.to_thread(
            self.ask,
            question,
            crop,
            state,
            language,
        )



    def analyze_image(
        self,
        image_bytes: bytes,
        mime_type: str,
        question: str = "",
    ) -> str:
        self.ensure_loaded()

        return self._answer_generator_module.analyze_crop_image(
            image_bytes=image_bytes,
            mime_type=mime_type,
            question=question,
        )

    async def analyze_image_async(
        self,
        image_bytes: bytes,
        mime_type: str,
        question: str = "",
    ) -> str:
        return await asyncio.to_thread(
            self.analyze_image,
            image_bytes,
            mime_type,
            question,
        )


rag_service = RagService()

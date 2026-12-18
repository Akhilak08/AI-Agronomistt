import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

try:
    from .retriever import AgricultureRetriever, detect_crop, detect_state
except ImportError:
    from retriever import AgricultureRetriever, detect_crop, detect_state

try:
    from multilingual.language_handler import (
        get_empty_question_message,
        get_generation_error_message,
        get_language_instruction,
        get_no_results_message,
        resolve_response_language,
    )
except ImportError:
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from multilingual.language_handler import (
        get_empty_question_message,
        get_generation_error_message,
        get_language_instruction,
        get_no_results_message,
        resolve_response_language,
    )


PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env", override=True)

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Check your project's .env file."
    )

MODEL_NAME = "gemini-3.5-flash-lite"

client = genai.Client(api_key=API_KEY)
retriever = AgricultureRetriever()


def collect_sources(results):
    """Return unique source-page references."""

    sources = []
    seen = set()

    for result in results:
        key = (
            result.get("source"),
            result.get("page"),
            result.get("state"),
        )

        if key in seen:
            continue

        seen.add(key)

        sources.append({
            "source": result.get("source"),
            "page": result.get("page"),
            "state": result.get("state"),
            "similarity": round(result.get("score", 0), 4),
        })

    return sources


def generate_answer(question, language=None):
    """Generate an answer grounded in retrieved agricultural documents."""

    target_language = resolve_response_language(question or "", language)

    if not question or not question.strip():
        return {
            "answer": get_empty_question_message(target_language),
            "sources": [],
            "language": target_language,
        }

    question = question.strip()

    crop = detect_crop(question)
    state = detect_state(question) or "Telangana"

    results = retriever.search(question, top_k=5)

    if not results:
        return {
            "answer": get_no_results_message(target_language, state),
            "sources": [],
            "language": target_language,
        }

    sources = collect_sources(results)

    context_parts = []

    for number, result in enumerate(results, start=1):
        context_parts.append(
            f"""
REFERENCE {number}
Source: {result.get('source')}
Page: {result.get('page')}
State: {result.get('state') or 'Not specified'}
Crop metadata: {result.get('crop') or 'Not classified'}
Similarity: {result.get('score', 0):.4f}

Passage:
{result.get('text', '')}
"""
        )

    context = "\n\n".join(context_parts)
    language_instruction = get_language_instruction(target_language)

    prompt = f"""
You are AI Agronomist, an agricultural information assistant
for farmers in Telangana, India.

{language_instruction}

FARMER QUESTION:
{question}

DETECTED CROP:
{crop or "Not identified"}

REQUESTED REGION:
{state}

RETRIEVED DOCUMENT PASSAGES:
{context}

STRICT EVIDENCE RULES:

1. Answer using the supplied document passages as your evidence.

2. Never invent crop varieties, dates, statistics, cultivation
   methods, fertilizer recommendations, or treatments.

3. Prioritize passages from the requested region.

4. Use only passages that genuinely support the answer.

5. Do not mix advice for different crops.

6. Do not use livestock or fisheries passages to answer
   crop-specific questions.

7. Do not provide pesticide doses, chemical mixtures,
   or independent chemical-treatment instructions.

8. If the documents mention chemical treatments, explain
   that farmers should verify current official guidance
   with a qualified local agricultural expert.

9. Do not claim a crop disease is confirmed from incomplete
   information.

10. If evidence is missing, clearly say that the documents
    do not provide enough information.

11. Explain technical words in simple language.

12. Mention the source document and page number for
    important claims.

13. Never cite a page that does not support the claim.

14. Distinguish source recommendations from general explanations.

ANSWER FORMAT:

- Give a direct introduction.
- Use short headings and clear bullet points.
- Explain only supported practices.
- Include a source section with document name and page.
- Mention important limitations.

Write a clear, cautious and farmer-friendly answer.
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )

        answer = response.text

        if not answer:
            answer = get_generation_error_message(target_language)

    except Exception:
        return {
            "answer": get_generation_error_message(target_language),
            "sources": sources,
            "language": target_language,
        }

    return {
        "answer": answer,
        "sources": sources,
        "language": target_language,
    }


if __name__ == "__main__":

    print("\n================================")
    print("       AI AGRONOMIST")
    print("================================")

    question = input("\nAsk an agricultural question: ")

    result = generate_answer(question)

    print("\nAI AGRONOMIST ANSWER:")
    print(result["answer"])

    print("\nREFERENCE SOURCES:")

    if not result["sources"]:
        print("No source references available.")

    for source in result["sources"]:
        print(
            f"- {source['source']} | "
            f"Page {source['page']} | "
            f"State: {source['state']} | "
            f"Similarity: {source['similarity']}"
        )
def analyze_crop_image(image_bytes, mime_type, question=""):
    """
    Examine a crop image and return cautious visual observations.
    This does not confirm a crop disease.
    """

    prompt = f"""
You are the image observation component of an agricultural
assistant for Telangana, India.

Examine the uploaded crop photograph.

Farmer's question:
{question or "Please examine this crop photograph."}

Describe only what is visibly present:
1. Which plant or crop can be recognized, if possible.
2. Visible leaf, stem, fruit, or plant changes.
3. Any visible discoloration, spots, holes, wilting,
   drying, or other symptoms.
4. Whether the photograph is clear enough to assess.

Important rules:
- Do not claim a disease is confirmed.
- Do not guess a pest or disease when evidence is unclear.
- Do not invent symptoms that are not visible.
- Do not recommend pesticides or chemical treatments.
- Clearly state when the image is insufficient.
- Keep observations concise and factual.
- Write observations in English. The main RAG system
  will prepare the final answer in the farmer's language.
"""

    image_part = types.Part.from_bytes(
        data=image_bytes,
        mime_type=mime_type,
    )

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[prompt, image_part],
    )

    observations = response.text

    if not observations:
        raise RuntimeError("The image model returned no observations.")

    return observations.strip()

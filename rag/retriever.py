import re
import json
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = PROJECT_ROOT / "models"

INDEX_PATH = MODEL_DIR / "agriculture.index"
METADATA_PATH = MODEL_DIR / "agriculture_metadata.json"

MODEL_NAME = "intfloat/multilingual-e5-small"

TELUGU_SCRIPT_RE = re.compile(r"[\u0c00-\u0c7f]")

# Used to understand the crop mentioned in English or Telugu questions.
CROP_DETECTION_KEYWORDS = {
    "paddy": [
        "paddy",
        "rice",
        "rice nursery",
        "rice cultivation",
        "వరి",
        "వరిి",
        "ధాన్యం",
        "నారుమడి",
    ],
    "cotton": [
        "cotton",
        "pink bollworm",
        "పత్తి",
        "పరత్తి",
        "ప్రత్తి",
        "గులాబీ రంగు పురుగు",
    ],
    "maize": [
        "maize",
        "corn",
        "మొక్కజొన్న",
        "మొక్కజొన",
    ],
    "chilli": [
        "chilli",
        "chili",
        "chilies",
        "chillies",
        "మిరప",
        "మిర్చి",
        "మిరి",
    ],
    "turmeric": [
        "turmeric",
        "haldi",
        "పసుపు",
    ],
}

# Stronger evidence required inside a retrieved passage (English + Telugu).
CROP_EVIDENCE_KEYWORDS = {
    "paddy": [
        "paddy",
        "rice nursery",
        "rice crop",
        "rice cultivation",
        "rice seedlings",
        "rice varieties",
        "direct seeded rice",
        "transplanted rice",
        "paddy field",
        "paddy cultivation",
        "rice transplanting",
        "rice sowing",
        "rice production",
        "వరి",
        "వరిి",
        "నారుమడి",
        "నారు",
    ],
    "cotton": [
        "cotton",
        "pink bollworm",
        "cotton crop",
        "cotton cultivation",
        "పత్తి",
        "పరత్తి",
        "ప్రత్తి",
        "గులాబీ రంగు పురుగు",
    ],
    "maize": [
        "maize",
        "corn crop",
        "maize crop",
        "maize cultivation",
        "maize stem borer",
        "మొక్కజొన్న",
        "మొక్కజొన",
    ],
    "chilli": [
        "chilli",
        "chili",
        "chilies",
        "chillies",
        "chilli crop",
        "chilli cultivation",
        "మిరప",
        "మిర్చి",
        "మిరి",
    ],
    "turmeric": [
        "turmeric",
        "haldi",
        "turmeric crop",
        "turmeric cultivation",
        "పసుపు",
    ],
}


STATE_ALIASES = {
    "Andaman & Nicobar Islands": [
        "andaman and nicobar islands",
        "andaman & nicobar islands",
    ],
    "Andhra Pradesh": ["andhra pradesh", "ఆంధ్రప్రదేశ్"],
    "Arunachal Pradesh": ["arunachal pradesh"],
    "Assam": ["assam"],
    "Bihar": ["bihar"],
    "Chhattisgarh": ["chhattisgarh"],
    "Goa": ["goa"],
    "Gujarat": ["gujarat"],
    "Haryana & Delhi": ["haryana and delhi", "haryana", "delhi"],
    "Himachal Pradesh": ["himachal pradesh"],
    "Jammu & Kashmir": [
        "jammu and kashmir",
        "jammu & kashmir",
        "kashmir",
    ],
    "Jharkhand": ["jharkhand"],
    "Karnataka": ["karnataka"],
    "Kerala": ["kerala"],
    "Ladakh": ["ladakh"],
    "Lakshadweep": ["lakshadweep"],
    "Madhya Pradesh": ["madhya pradesh"],
    "Maharashtra": ["maharashtra"],
    "Manipur": ["manipur"],
    "Meghalaya": ["meghalaya"],
    "Mizoram": ["mizoram"],
    "Nagaland": ["nagaland"],
    "Odisha": ["odisha", "orissa"],
    "Punjab": ["punjab"],
    "Rajasthan": ["rajasthan"],
    "Sikkim": ["sikkim"],
    "Tamil Nadu": ["tamil nadu"],
    "Telangana": ["telangana", "తెలంగాణ"],
    "Tripura": ["tripura"],
    "Uttar Pradesh": ["uttar pradesh"],
    "Uttarakhand": ["uttarakhand"],
    "West Bengal": ["west bengal"],
}


def contains_keyword(text, keyword):
    if TELUGU_SCRIPT_RE.search(keyword):
        # Allow Telugu inflectional suffixes (e.g. వరిలో, తెలంగాణలో) while anchoring word start.
        pattern = r"(?:^|(?<=\s)|(?<=[^\u0c00-\u0c7f]))" + re.escape(keyword)
        return bool(re.search(pattern, text))
    pattern = r"(?<!\w)" + re.escape(keyword) + r"(?!\w)"
    return bool(re.search(pattern, text, flags=re.IGNORECASE))


def detect_crop(question):
    """
    Detect the crop mentioned in a question.

    Give priority to specific crop names. The Telugu word
    'పసుపు' can mean either turmeric or yellow, so it should
    identify turmeric only when the question is actually
    about turmeric.
    """
    matches = []

    for crop, keywords in CROP_DETECTION_KEYWORDS.items():
        for keyword in keywords:
            if not contains_keyword(question, keyword):
                continue

            # Avoid treating "పసుపు" (yellow colour) as
            # turmeric when it describes another crop.
            if crop == "turmeric" and keyword == "పసుపు":
                if any(
                    contains_keyword(question, other_keyword)
                    for other_crop, other_keywords
                    in CROP_DETECTION_KEYWORDS.items()
                    if other_crop != "turmeric"
                    for other_keyword in other_keywords
                ):
                    continue

            matches.append(crop)
            break

    return matches[0] if len(matches) == 1 else None




def detect_state(question):
    for state, aliases in STATE_ALIASES.items():
        for alias in aliases:
            if contains_keyword(question, alias):
                return state

    return None


def calculate_crop_relevance(text, crop):
    if not crop:
        return 0

    keywords = CROP_EVIDENCE_KEYWORDS.get(crop, [])

    return sum(
        1
        for keyword in keywords
        if contains_keyword(text, keyword)
    )

# Symptoms and agricultural problems mentioned in farmer questions.
SYMPTOM_KEYWORDS = {
    "yellowing": [
        "yellow leaves",
        "yellowing",
        "yellowing leaves",
        "leaves turning yellow",
        "leaves are turning yellow",
        "leaves turn yellow",
        "turning yellow",
        "yellow colour",
        "yellow color",
        "chlorosis",
        "nutrient deficiency",
        "micronutrient deficiency",
        "magnesium deficiency",
        "iron deficiency",
        "zinc deficiency",
        "ఆకులు పసుపు",
        "ఆకులు పసుపు రంగులో",
        "పసుపు రంగులోకి మారుతున్నాయి",
        "ఆకుల పసుపు",
        "పోషక లోపం",
        "సూక్ష్మ పోషకాల లోపం",
    ],
    "wilting": [
        "wilting",
        "wilt",
        "plants are wilting",
        "leaves are wilting",
        "drooping leaves",
        "leaves drooping",
        "ఆకులు వాడిపోవడం",
        "వాడిపోతున్నాయి",
    ],
    "leaf_spots": [
        "leaf spots",
        "brown spots",
        "black spots",
        "spots on leaves",
        "spots on the leaves",
        "ఆకులపై మచ్చలు",
        "ఆకులపై గోధుమ మచ్చలు",
    ],
    "leaf_curling": [
        "leaf curling",
        "curled leaves",
        "leaves curling",
        "leaves are curling",
        "curling leaves",
        "leaves curl",
        "ఆకులు ముడుచుకోవడం",
        "ఆకులు ముడుచుకుంటున్నాయి",
    ],
}


def symptom_keyword_matches(text, keyword):
    """Match English and Telugu symptom phrases, including PDF text variants."""
    import unicodedata

    if TELUGU_SCRIPT_RE.search(keyword):
        return contains_keyword(text, keyword)

    normalized_text = unicodedata.normalize(
        "NFKC", str(text)
    ).casefold().replace("ϐ", "f")

    normalized_keyword = unicodedata.normalize(
        "NFKC", str(keyword)
    ).casefold()

    if normalized_keyword in normalized_text:
        return True

    # Recognize singular and plural forms of deficiency.
    if normalized_keyword.endswith(" deficiency"):
        prefix = normalized_keyword[:-len("deficiency")]
        pattern = re.escape(prefix) + r"deficienc(?:y|ies)"
        return bool(re.search(pattern, normalized_text))

    return False



def detect_symptoms(question):
    """Identify symptoms mentioned in a farmer's question."""
    detected = []

    for symptom, keywords in SYMPTOM_KEYWORDS.items():
        if any(
            symptom_keyword_matches(question, keyword)
            for keyword in keywords
        ):
            detected.append(symptom)

    return detected


def calculate_symptom_relevance(text, symptoms):
    """Count symptom categories supported by a passage."""
    matches = 0

    for symptom in symptoms:
        keywords = SYMPTOM_KEYWORDS.get(symptom, [])

        if any(
            symptom_keyword_matches(text, keyword)
            for keyword in keywords
        ):
            matches += 1

    return matches


def format_query_for_embedding(question, model_name=MODEL_NAME):
    """Apply required E5 query prefix when using an E5 embedding model."""
    if "e5" in model_name.lower():
        return f"query: {question}"
    return question


class AgricultureRetriever:

    def __init__(self):

        if not INDEX_PATH.exists():
            raise FileNotFoundError(
                "FAISS index not found. Run python -m rag.embeddings first."
            )

        if not METADATA_PATH.exists():
            raise FileNotFoundError(
                "Agricultural metadata file not found."
            )

        print("Loading FAISS index...")
        self.index = faiss.read_index(str(INDEX_PATH))

        with open(METADATA_PATH, "r", encoding="utf-8") as file:
            self.metadata = json.load(file)

        if self.index.ntotal != len(self.metadata):
            raise ValueError(
                "FAISS index and metadata counts do not match."
            )

        print(f"Loading embedding model ({MODEL_NAME})...")
        self.model = SentenceTransformer(MODEL_NAME)

        print("Agriculture retriever is ready!")

    def search(self, question, top_k=5):

        if not question or not question.strip():
            return []

        question = question.strip()

        crop = detect_crop(question)
        symptoms = detect_symptoms(question)

        # Telangana is the default region for the current release.
        requested_state = detect_state(question) or "Telangana"

        query_text = format_query_for_embedding(question)

        query_embedding = self.model.encode(
            [query_text],
            convert_to_numpy=True,
            normalize_embeddings=True,
        )

        query_embedding = np.asarray(
            query_embedding,
            dtype=np.float32,
        )

        candidate_count = self.index.ntotal

        scores, indices = self.index.search(
            query_embedding,
            candidate_count,
        )

        results = []

        for score, index_position in zip(scores[0], indices[0]):

            if index_position < 0:
                continue

            document = self.metadata[index_position].copy()

            document_state = document.get("state")

            if (
                (document_state or "").casefold()
                != requested_state.casefold()
            ):
                continue

            text = document.get("text", "")

            crop_matches = calculate_crop_relevance(text, crop)
            symptom_matches = calculate_symptom_relevance(text, symptoms)

            # A passage must contain explicit crop evidence.
            if crop and crop_matches == 0:
                continue

            metadata_crop = document.get("crop")

            crop_metadata_match = (
                1 if crop and metadata_crop == crop else 0
            )

            document["score"] = float(score)
            document["crop_matches"] = crop_matches
            document["symptom_matches"] = symptom_matches
            document["crop_metadata_match"] = crop_metadata_match
            document["requested_crop"] = crop
            document["requested_state"] = requested_state

            # Explicit crop evidence is more important than metadata.
            document["ranking_score"] = (
                float(score)
                + min(crop_matches, 4) * 0.02
                + crop_metadata_match * 0.01
                + min(symptom_matches, 2) * 0.04
            )

            results.append(document)

        results.sort(
            key=lambda item: item["ranking_score"],
            reverse=True,
        )

        return results[:top_k]


if __name__ == "__main__":

    retriever = AgricultureRetriever()

    question = input("\nEnter an agricultural question: ")

    results = retriever.search(question, top_k=5)

    print("\nDetected crop:", detect_crop(question))
    print(
        "Detected state:",
        detect_state(question) or "Telangana (default)",
    )

    print("\nRetrieved agricultural information:")

    if not results:
        print("No matching passages found in the available documents.")

    for number, result in enumerate(results, start=1):

        print(f"\nResult {number}")
        print("Source:", result["source"])
        print("Page:", result["page"])
        print("State:", result.get("state"))
        print("Crop metadata:", result.get("crop"))
        print("Crop evidence matches:", result["crop_matches"])
        print("Similarity:", round(result["score"], 4))
        print("Ranking score:", round(result["ranking_score"], 4))
        print("Text:")
        print(result["text"][:700])

import re

CROP_KEYWORDS = {
    "paddy": [
        "paddy",
        "rice",
        "transplanting",
        "rice nursery",
        "direct seeded rice",
        "వరి",
        "వరిి",
        "ధాన్యం",
        "నారుమడి",
    ],
    "cotton": [
        "cotton",
        "bollworm",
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

TELUGU_SCRIPT_RE = re.compile(r"[\u0c00-\u0c7f]")


def _keyword_matches(text, keyword):
    if TELUGU_SCRIPT_RE.search(keyword):
        pattern = r"(?:^|(?<=\s)|(?<=[^\u0c00-\u0c7f]))" + re.escape(keyword.casefold())
        return bool(re.search(pattern, text))
    pattern = r"(?<!\w)" + re.escape(keyword.casefold()) + r"(?!\w)"
    return bool(re.search(pattern, text))


def count_crop_matches(text, crop):
    text = text.casefold()
    count = 0

    for keyword in CROP_KEYWORDS[crop]:
        if _keyword_matches(text, keyword):
            count += 1

    return count


def detect_crop_in_text(text):
    counts = {
        crop: count_crop_matches(text, crop)
        for crop in CROP_KEYWORDS
    }

    highest = max(counts.values())

    if highest == 0:
        return None

    winners = [
        crop for crop, count in counts.items()
        if count == highest
    ]

    return winners[0] if len(winners) == 1 else None


def split_into_sentences(text):
    text = re.sub(r"[ \t]+", " ", text.strip())
    parts = re.split(r"(?<=[.!?।])\s+|\n+", text)

    return [
        part.strip()
        for part in parts
        if part.strip()
    ]


def chunk_documents(documents, chunk_size=180, overlap=40):
    all_chunks = []

    for document in documents:
        text = document.get("text", "").strip()

        if not text:
            continue

        sentences = split_into_sentences(text)

        current_sentences = []
        current_words = 0
        chunk_number = 1

        def save_chunk(sentence_list):
            chunk_text = " ".join(sentence_list).strip()

            if not chunk_text:
                return

            all_chunks.append({
                "text": chunk_text,
                "source": document["source"],
                "page": document["page"],
                "chunk_id": chunk_number,
                "state": document.get("state"),
                "crop": detect_crop_in_text(chunk_text),
            })

        for sentence in sentences:
            sentence_word_count = len(sentence.split())

            if (
                current_sentences
                and current_words + sentence_word_count > chunk_size
            ):
                save_chunk(current_sentences)
                chunk_number += 1

                overlap_sentences = []
                overlap_words = 0

                for previous in reversed(current_sentences):
                    previous_count = len(previous.split())

                    if overlap_words + previous_count > overlap:
                        break

                    overlap_sentences.insert(0, previous)
                    overlap_words += previous_count

                current_sentences = overlap_sentences
                current_words = overlap_words

            current_sentences.append(sentence)
            current_words += sentence_word_count

        if current_sentences:
            save_chunk(current_sentences)

    crop_counts = {}

    for chunk in all_chunks:
        crop = chunk.get("crop") or "Unclassified"
        crop_counts[crop] = crop_counts.get(crop, 0) + 1

    print(f"Total chunks created: {len(all_chunks)}")
    print("\nChunks grouped by detected crop:")

    for crop, count in sorted(crop_counts.items()):
        print(f"{crop}: {count}")

    return all_chunks


if __name__ == "__main__":
    try:
        from .document_loader import load_pdf_documents
    except ImportError:
        from document_loader import load_pdf_documents

    documents = load_pdf_documents()
    chunks = chunk_documents(documents)

    if chunks:
        print("\nFirst chunk:")
        print(chunks[0]["text"])

        print("\nMetadata:")
        print("Source:", chunks[0]["source"])
        print("Page:", chunks[0]["page"])
        print("Chunk ID:", chunks[0]["chunk_id"])
        print("State:", chunks[0]["state"])
        print("Crop:", chunks[0]["crop"])

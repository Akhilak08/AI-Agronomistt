
import streamlit as st

from rag.answer_generator import generate_answer


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AI Agronomist | Telangana",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# 2. CUSTOM STYLING
# =========================================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background: #080d09;
    color: #f1f5f2;
}

/* Main content */
.block-container {
    max-width: 1350px;
    padding: 2rem 2rem 3rem 2rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #101b13;
    border-right: 1px solid #294332;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #e8f5e9 !important;
}

/* General text */
p, li, label {
    color: #c5d3c8;
}

/* Main headings */
h1, h2, h3 {
    color: #f4f8f4 !important;
}

/* Welcome panel */
[data-testid="stVerticalBlockBorderWrapper"] {
    border: 1px solid #315b3c;
    border-radius: 18px;
}

/* Crop cards */
[data-testid="stHorizontalBlock"] [data-testid="stVerticalBlockBorderWrapper"] {
    background: #111d14;
}

/* Buttons */
.stButton > button {
    background: #176b38;
    color: white;
    border: 1px solid #2c9953;
    border-radius: 10px;
    min-height: 42px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #218849;
    border-color: #55c878;
    color: white;
}

/* Chat input */
[data-testid="stChatInput"] {
    background: #151d17;
    border: 1px solid #3b6045;
    border-radius: 14px;
}

[data-testid="stChatInput"] textarea {
    color: #ffffff !important;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: #111a13;
    border: 1px solid #294332;
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 12px;
}

/* Source expanders */
[data-testid="stExpander"] {
    background: #111b14;
    border: 1px solid #31543a;
    border-radius: 12px;
}

/* Captions */
[data-testid="stCaptionContainer"] {
    color: #91a397;
}

/* Divider */
hr {
    border-color: #294332;
}

/* Responsive design */
@media (max-width: 768px) {

    .block-container {
        padding: 1rem 0.8rem 2rem 0.8rem;
    }

    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap;
        gap: 0.7rem;
    }

    [data-testid="column"] {
        min-width: 125px;
        flex: 1 1 125px;
    }

    h1 {
        font-size: 28px !important;
    }

    h2 {
        font-size: 22px !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. SESSION STATE
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# =========================================================
# 4. CROP INFORMATION
# =========================================================

crops = [
    {"emoji": "🌾", "name": "Paddy", "description": "Rice cultivation"},
    {"emoji": "🌱", "name": "Cotton", "description": "Fibre crop"},
    {"emoji": "🌽", "name": "Maize", "description": "Cereal crop"},
    {"emoji": "🌶️", "name": "Chilli", "description": "Spice crop"},
    {"emoji": "🟠", "name": "Turmeric", "description": "Rhizome crop"}
]


# =========================================================
# 5. SIDEBAR
# =========================================================

with st.sidebar:

    st.title("🌾 AI Agronomist")

    st.caption("TELANGANA AGRICULTURAL ASSISTANT")

    st.divider()

    st.subheader("🌱 Supported Crops")

    for crop in crops:

        st.markdown(
            f"{crop['emoji']} **{crop['name']}**"
        )

    st.divider()

    st.subheader("About the Project")

    st.write(
        "AI Agronomist is an intelligent agricultural "
        "knowledge assistant that uses Retrieval-Augmented "
        "Generation (RAG) to answer farming-related questions."
    )

    st.divider()

    st.subheader("Knowledge Base")

    st.write("📚 ICAR Kharif Agro-Advisories 2025")

    st.caption(
        "Information availability varies by crop, "
        "region and uploaded documents."
    )

    st.divider()

    if st.button("🗑️ Clear Conversation", use_container_width=True):

        st.session_state.messages = []
        st.rerun()


# =========================================================
# 6. WELCOME SECTION
# =========================================================

with st.container(border=True):

    st.title("🌾 AI Agronomist")

    st.subheader(
        "Smart Agricultural Guidance for Telangana"
    )

    st.write(
        "Namaste! Welcome to your intelligent agricultural assistant."
    )

    st.write(
        "Explore agricultural knowledge about crop cultivation, "
        "soil management, seasonal advisories and farming practices."
    )

    st.caption(
        "🌿 RAG Technology  |  FAISS  |  Sentence Transformers  |  Gemini"
    )


# =========================================================
# 7. SUPPORTED CROP CARDS
# =========================================================

st.subheader("🌱 Explore Supported Crops")

columns = st.columns(5)

for index, crop in enumerate(crops):

    with columns[index]:

        with st.container(border=True):

            st.markdown(
                f"## {crop['emoji']}"
            )

            st.markdown(
                f"**{crop['name']}**"
            )

            st.caption(
                crop["description"]
            )


st.divider()


# =========================================================
# 8. CHAT HEADER
# =========================================================

st.subheader("💬 Ask AI Agronomist")

st.caption(
    "Ask your agricultural question in simple English."
)


# =========================================================
# 9. SOURCE DISPLAY FUNCTION
# =========================================================

def display_sources(sources):

    if not sources:
        return

    with st.expander("📚 View Agricultural Sources"):

        for source in sources:

            if not isinstance(source, dict):
                continue

            st.markdown(
                f"**Document:** {source.get('source', 'Unknown')}"
            )

            st.markdown(
                f"**Page:** {source.get('page', 'Unknown')}"
            )

            st.divider()


# =========================================================
# 10. DISPLAY CHAT HISTORY
# =========================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            display_sources(
                message.get("sources", [])
            )


# =========================================================
# 11. USER QUESTION
# =========================================================

question = st.chat_input(
    "🌱 Ask about paddy, cotton, maize, chilli or turmeric..."
)


if question:

    # Display user question

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):

        st.markdown(question)


    # =====================================================
    # 12. GENERATE AI ANSWER
    # =====================================================

    with st.chat_message("assistant"):

        with st.spinner(
            "🌿 Analysing agricultural information..."
        ):

            try:

                result = generate_answer(question)

                # Dictionary response

                if isinstance(result, dict):

                    answer = result.get(
                        "answer",
                        "No answer was generated."
                    )

                    sources = result.get("sources", [])

                # Tuple response

                elif isinstance(result, tuple):

                    answer = result[0]

                    sources = (
                        result[1]
                        if len(result) > 1
                        else []
                    )

                # String response

                else:

                    answer = str(result)
                    sources = []


                # Display answer

                st.markdown(answer)

                # Display references

                display_sources(sources)

                # Save conversation

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })


            except Exception as error:

                error_message = (
                    "Sorry, I couldn't generate an answer right now. "
                    "Please try again."
                )

                st.error(error_message)

                print("AI Agronomist Error:", error)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message,
                    "sources": []
                })


# =========================================================
# 13. FOOTER
# =========================================================

st.divider()

st.markdown(
    "🌾 **AI Agronomist – Telangana Edition**"
)

st.caption(
    "An AI-powered Agricultural Knowledge Assistant"
)

st.caption(
    "Powered by RAG • FAISS • Sentence Transformers • Google Gemini"
)


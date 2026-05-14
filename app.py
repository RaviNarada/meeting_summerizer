import streamlit as st
import os
from src.chunker import chunk_text
from src.embeddings import get_embeddings
from src.vectordb import store_chunks
from src.qa import ask_question
from src.summarizer import generate_summary, extract_action_items, extract_decisions, analyze_sentiment

# --- UI CONFIGURATION ---
st.set_page_config(page_title="Meeting Notes GenAI", page_icon="🧠", layout="wide")

# Custom CSS for better aesthetics
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    h1 { color: #1e3a8a; }
    .stButton>button { border-radius: 8px; width: 100%; font-weight: bold; }
    .stTextArea>div>div>textarea { border-radius: 8px; }
    </style>
""", unsafe_allow_html=True)

st.title("🧠 AI Meeting Notes Summarizer")
st.markdown("Upload your meeting transcripts and let GenAI extract insights, action items, and answer your questions.")

# --- ENV CHECK ---
if not os.getenv("GROQ_API_KEY"):
    st.error("⚠️ GROQ_API_KEY is not set. Please add it to your `.env` file.")
    st.stop()

# --- FILE UPLOAD ---
st.sidebar.header("📂 1. Upload Transcript")
uploaded_file = st.sidebar.file_uploader("Upload .txt file", type=["txt"])

if uploaded_file:
    try:
        # --- THE FIX: NEW FILE DETECTION ---
        # Check if this is a brand new file being uploaded
        if "current_file" not in st.session_state or st.session_state.current_file != uploaded_file.name:
            st.session_state.current_file = uploaded_file.name
            # Wipe out the old database and all old insights
            keys_to_clear = ["db", "summary", "decisions", "actions", "sentiment"]
            for key in keys_to_clear:
                if key in st.session_state:
                    del st.session_state[key]

        # Read the file content
        text = uploaded_file.read().decode("utf-8")
        
        if len(text.strip()) == 0:
            st.sidebar.error("The uploaded file is empty.")
            st.stop()

        with st.expander("📄 View Raw Transcript", expanded=False):
            st.text_area("Transcript Content", text, height=250)

        # Only process and build the DB if we haven't done it yet for THIS specific file
        if "db" not in st.session_state:
            with st.spinner("Processing document and generating vector embeddings..."):
                chunks = chunk_text(text)
                embeddings = get_embeddings()
                st.session_state.db = store_chunks(chunks, embeddings)
            st.sidebar.success(f"✅ Data processed! ({len(chunks)} chunks created)")

        # Retrieve the saved DB from session state
        db = st.session_state.db

        # --- ANALYSIS TABS ---
        st.markdown("### 📊 2. Meeting Insights")
        tab1, tab2, tab3, tab4 = st.tabs(["📝 Summary", "📌 Decisions", "✅ Action Items", "🎭 Sentiment"])
        
        with tab1:
            if st.button("Generate Executive Summary"):
                with st.spinner("Analyzing text..."):
                    st.session_state.summary = generate_summary(text)
            if st.session_state.get("summary"):
                st.info(st.session_state.summary)

        with tab2:
            if st.button("Extract Key Decisions"):
                with st.spinner("Finding decisions..."):
                    st.session_state.decisions = extract_decisions(text)
            if st.session_state.get("decisions"):
                st.success(st.session_state.decisions)

        with tab3:
            if st.button("Extract Action Items"):
                with st.spinner("Identifying tasks and owners..."):
                    st.session_state.actions = extract_action_items(text)
            if st.session_state.get("actions"):
                st.warning(st.session_state.actions)

        with tab4:
            if st.button("Analyze Meeting Sentiment"):
                with st.spinner("Gauging team mood..."):
                    st.session_state.sentiment = analyze_sentiment(text)
            if st.session_state.get("sentiment"):
                st.info(st.session_state.sentiment)

        # --- Q&A SECTION ---
        st.divider()
        st.markdown("### ❓ 3. Ask the Meeting Assistant")
        st.markdown("Ask specific questions about the meeting, and the AI will answer with source citations.")
        
        question = st.text_input("Example: 'What did Alice say about the budget timeline?'")

        if st.button("Search Transcript", type="primary") and question:
            with st.spinner("Searching transcripts..."):
                answer, docs = ask_question(db, question)

                st.markdown("#### 🤖 AI Response:")
                st.write(answer)

                with st.expander("🔍 View Source Citations"):
                    for i, doc in enumerate(docs):
                        st.markdown(f"**Source Chunk {i+1}:**")
                        st.code(doc.page_content, language="text")

    except Exception as e:
        st.error(f"An unexpected error occurred: {str(e)}")
else:
    st.info("👈 Please upload a meeting transcript in the sidebar to begin.")
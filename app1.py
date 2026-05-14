import streamlit as st
import os
import pandas as pd
import plotly.express as px
from src.chunker import chunk_text, get_speaker_word_counts
from src.embeddings import get_embeddings
from src.vectordb import store_chunks
from src.qa import ask_question
from src.history import init_db, save_meeting, get_recent_meetings, get_meeting_text # NEW
from src.summarizer import (
    generate_summary, extract_action_items, extract_decisions, 
    analyze_sentiment, extract_workload_data, generate_sentiment_timeline, extract_topics # NEW
)

# --- INITIALIZE DATABASE ---
init_db()

# --- UI CONFIGURATION ---
# st.set_page_config(page_title="Meeting Notes GenAI", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    h1 { color: #1e3a8a; }
    .stButton>button { border-radius: 8px; width: 100%; font-weight: bold; }
    .stTextArea>div>div>textarea { border-radius: 8px; }
    </style>
""", unsafe_allow_html=True)

st.title("AI Meeting Notes Dashboard")
st.markdown("Upload a new transcript or select a past meeting from the sidebar.")

if not os.getenv("GROQ_API_KEY"):
    st.error("GROQ_API_KEY is not set. Please add it to your `.env` file.")
    st.stop()

# --- SIDEBAR: UPLOAD & HISTORY ---
st.sidebar.header("1. Upload Transcript")
uploaded_file = st.sidebar.file_uploader("Upload .txt file", type=["txt"])

st.sidebar.divider()
st.sidebar.header(" 2. Meeting History")
st.sidebar.markdown("Load a previously uploaded meeting:")

# Load history from SQLite
history = get_recent_meetings()
selected_history_id = None

for meeting in history:
    # meeting[0] = id, meeting[1] = filename, meeting[2] = date
    if st.sidebar.button(f"{meeting[1]} \n\n({meeting[2]})", key=f"hist_{meeting[0]}"):
        selected_history_id = meeting[0]

# --- DETERMINE ACTIVE TEXT ---
text = None
current_filename = None

if uploaded_file:
    text = uploaded_file.read().decode("utf-8")
    current_filename = uploaded_file.name
    save_meeting(current_filename, text) # Save to DB instantly
elif selected_history_id:
    text, current_filename = get_meeting_text(selected_history_id)

# --- MAIN APP LOGIC ---
if text and current_filename:
    try:
        # File wipe logic (Triggers if file changes via upload OR history click)
        if "current_file" not in st.session_state or st.session_state.current_file != current_filename:
            st.session_state.current_file = current_filename
            keys_to_clear = ["db", "summary", "topics", "decisions", "actions", "sentiment", "workload", "timeline"]
            for key in keys_to_clear:
                if key in st.session_state:
                    del st.session_state[key]

        st.subheader(f"Currently Viewing: {current_filename}")
        
        with st.expander("View Raw Transcript", expanded=False):
            st.text_area("Transcript Content", text, height=250)

        # Process Vector DB for Q&A (Rebuilds instantly in memory)
        if "db" not in st.session_state:
            with st.spinner("Processing document and generating vector embeddings..."):
                chunks = chunk_text(text)
                embeddings = get_embeddings()
                st.session_state.db = store_chunks(chunks, embeddings)
            st.toast("Data processed and ready!")

        db = st.session_state.db

        # --- ANALYSIS TABS ---
        st.markdown("### Meeting Insights & Visuals")
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["Summaries", "Decisions", " Action Items", " Sentiment", "Analytics Dashboard"])
        
        with tab1:
            colA, colB = st.columns(2)
            with colA:
                st.markdown("#### Executive Summary")
                if st.button("Generate Summary"):
                    with st.spinner("Analyzing text..."):
                        st.session_state.summary = generate_summary(text)
                if st.session_state.get("summary"):
                    st.info(st.session_state.summary)
            
            with colB:
                # NEW TOPIC SUMMARY UI
                st.markdown("#### Thematic Topics")
                if st.button("Extract Topics"):
                    with st.spinner("Categorizing themes..."):
                        st.session_state.topics = extract_topics(text)
                if st.session_state.get("topics"):
                    st.success(st.session_state.topics)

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

        # --- THE VISUALIZATIONS ---
        with tab5:
            st.markdown("####Advanced Meeting Analytics")
            
            st.markdown("##### 🗣️ Share of Voice (Talk Time)")
            speaker_counts = get_speaker_word_counts(text)
            if speaker_counts:
                df_voice = pd.DataFrame(list(speaker_counts.items()), columns=["Speaker", "Word Count"])
                fig_voice = px.pie(df_voice, values="Word Count", names="Speaker", hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
                st.plotly_chart(fig_voice, use_container_width=True)
            else:
                st.info("Could not detect distinct speakers for Share of Voice.")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("##### Action Item Workload")
                if st.button("Generate Workload Chart"):
                    with st.spinner("Calculating workload..."):
                        st.session_state.workload = extract_workload_data(text)
                if st.session_state.get("workload"):
                    df_work = pd.DataFrame(st.session_state.workload)
                    if not df_work.empty:
                        fig_work = px.bar(df_work, x="tasks", y="owner", orientation='h', title="Tasks per Team Member", color="owner")
                        st.plotly_chart(fig_work, use_container_width=True)
                    else:
                        st.write("No distinct action items found.")

            with col2:
                st.markdown("##### Sentiment Timeline")
                if st.button("Generate Timeline Chart"):
                    with st.spinner("Mapping meeting mood..."):
                        st.session_state.timeline = generate_sentiment_timeline(text)
                if st.session_state.get("timeline"):
                    df_time = pd.DataFrame(st.session_state.timeline)
                    fig_time = px.line(df_time, x="Phase", y="Score", title="Mood Shift (-1 to +1)", markers=True)
                    fig_time.update_yaxes(range=[-1.1, 1.1])
                    st.plotly_chart(fig_time, use_container_width=True)

        # --- Q&A SECTION ---
        st.divider()
        st.markdown("### 3. Ask the Meeting Assistant")
        question = st.text_input("Example: 'What did Alice say about the budget timeline?'")

        if st.button("Search Transcript", type="primary") and question:
            with st.spinner("Searching transcripts..."):
                answer, docs, confidence = ask_question(db, question)
                st.markdown("####  AI Response:")
                st.write(answer)
                
                st.markdown(f"**Context Confidence Level:** {confidence}%")
                if confidence > 75:
                    st.progress(confidence, text="High Confidence")
                elif confidence > 40:
                    st.progress(confidence, text="Medium Confidence")
                else:
                    st.progress(confidence, text="Low Confidence")

                with st.expander("View Source Citations"):
                    for i, doc in enumerate(docs):
                        st.markdown(f"**Source Chunk {i+1}:**")
                        st.code(doc.page_content, language="text")

    except Exception as e:
        st.error(f"An unexpected error occurred: {str(e)}")
else:
    st.info(" Please upload a meeting transcript or select one from your history in the sidebar to begin.")
from src.llm import get_llm
from langchain_text_splitters import RecursiveCharacterTextSplitter
import json

def safe_process_large_text(text, task_prompt):
    llm = get_llm()
    try:
        splitter = RecursiveCharacterTextSplitter(chunk_size=4000, chunk_overlap=200)
        chunks = splitter.split_text(text)
        
        responses = []
        for chunk in chunks:
            prompt = f"{task_prompt}\n\nTEXT:\n{chunk}"
            responses.append(llm.invoke(prompt).content)
            
        if len(responses) > 1:
            combined_text = "\n".join(responses)
            final_prompt = f"Synthesize and deduplicate these notes into a final concise summary based on the original task: {task_prompt}\n\nNOTES:\n{combined_text}"
            return llm.invoke(final_prompt).content
            
        return responses[0]
    except Exception as e:
        return f"⚠️ Error processing text: {str(e)}"

def generate_summary(text):
    return safe_process_large_text(text, "Generate an Executive Summary (3-5 points), Key Decisions, and Action Items.")

def extract_decisions(text):
    return safe_process_large_text(text, "Extract ONLY the key decisions made. Return as bullet points.")

def extract_action_items(text):
    return safe_process_large_text(text, "Extract action items. Include Owner and Task. Return as bullet points.")

def analyze_sentiment(text):
    return safe_process_large_text(text, "Analyze sentiment: Provide overall tone, conflicts, and team mood.")



def extract_workload_data(text):
    """Forces the LLM to return JSON for the Workload Bar Chart."""
    llm = get_llm()
    prompt = """Analyze the meeting transcript and count how many action items each person has.
    Return ONLY a strict JSON list of objects format: [{"owner": "Name", "tasks": 2}]
    Do not include markdown, backticks, or explanations.
    TEXT:
    """ + text[:3000] 

    try:
        response = llm.invoke(prompt).content
        cleaned = response.replace('```json', '').replace('```', '').strip()
        return json.loads(cleaned)
    except Exception:
        return []

def generate_sentiment_timeline(text):
    """Scores the beginning, middle, and end of the meeting."""
    llm = get_llm()
    length = len(text)
    
    # Split meeting into 3 chronological parts
    parts = [
        ("Beginning", text[:length//3]),
        ("Middle", text[length//3: 2*(length//3)]),
        ("End", text[2*(length//3):])
    ]

    timeline = []
    for phase, part in parts:
        prompt = f"Rate the overall sentiment of this meeting segment from -1.0 (very negative/tense) to 1.0 (very positive/excited). Return ONLY a single decimal number. TEXT: {part[:1000]}"
        try:
            score = float(llm.invoke(prompt).content.strip())
            timeline.append({"Phase": phase, "Score": score})
        except Exception:
            timeline.append({"Phase": phase, "Score": 0.0})
    return timeline


def extract_topics(text):
    """Categorizes the meeting into specific themes or agenda items."""
    prompt = """
    Categorize this meeting into 3-5 core themes or topics (e.g., 'Budget', 'Engineering Blockers', 'Marketing Updates'). 
    Under each topic, provide 2-3 bullet points of what was discussed. 
    Format clearly with Markdown headers (###) for each topic.
    """
    return safe_process_large_text(text, prompt)
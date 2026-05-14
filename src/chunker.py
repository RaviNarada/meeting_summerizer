import re
from collections import defaultdict

def chunk_text(text):
    lines = text.split("\n")
    chunks = []
    current_chunk = []
    current_speaker = None

    for line in lines:
        line = line.strip()
        if not line: continue

        match = re.match(r"\[?([A-Za-z .]+)\]?:\s*(.*)", line)

        if match:
            speaker = match.group(1)
            content = match.group(2)
            if current_speaker and speaker != current_speaker:
                chunks.append(" ".join(current_chunk))
                current_chunk = []
            current_speaker = speaker
            current_chunk.append(f"{speaker}: {content}")
        else:
            current_chunk.append(line)

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks

def get_speaker_word_counts(text):
    """Calculates how many words each speaker said in the meeting."""
    lines = text.split("\n")
    speaker_counts = defaultdict(int)

    for line in lines:
        line = line.strip()
        if not line: continue
        
        # Match speaker pattern: [Name:] or Name:
        match = re.match(r"\[?([A-Za-z .]+)\]?:\s*(.*)", line)
        
        if match:
            speaker = match.group(1).strip()
            content = match.group(2)
            words = len(content.split())
            speaker_counts[speaker] += words
            
    return dict(speaker_counts)
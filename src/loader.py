def load_meeting_text(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    lines = text.split("\n")
    cleaned = []

    for line in lines:
        line = line.strip()
        if "http://" in line or "https://" in line: continue
        if ".gif" in line or ".jpg" in line or ".png" in line: continue
        if len(line) < 5: continue
        cleaned.append(line)

    return "\n".join(cleaned)
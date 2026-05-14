import os

CHUNK_SIZE = 100
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
DB_DIR = "chroma_db"
DATA_PATH = os.path.join("data", "meeting.txt")
import os
from langchain_community.vectorstores import Chroma
from config import DB_DIR

def store_chunks(chunks, embeddings):
    # 1. If the database already exists, connect to it and clear the data
    if os.path.exists(DB_DIR):
        old_db = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
        old_db.delete_collection() # Safely deletes the data, not the locked folder

    # 2. Create the new database with the new chunks
    db = Chroma.from_texts(
        texts=chunks, 
        embedding=embeddings, 
        persist_directory=DB_DIR
    )
    return db
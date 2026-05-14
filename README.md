# Meeting Summarizer

A lightweight tool to ingest meeting transcripts, build a local vector store, and generate concise summaries using an LLM.

## Features
- Ingest transcripts and documents
- Vector search with Chroma
- LLM-based summarization (GROQ / ChatGroq)
- Simple CLI and scriptable components

## Requirements
- Python 3.10+
- Windows (tested)
- Environment variables:
  - GROQ_API_KEY — Groq API key used by src/llm.py

## Quick Start
1. Create and activate a venv (PowerShell):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```
2. Set env vars (PowerShell):
   ```powershell
   $env:GROQ_API_KEY="your_key_here"
   ```
3. Run ingestion or summarization scripts from the project root:
   ```powershell
   python -m src.main
   ```

## Chroma DB file-lock troubleshooting
If you see a WinError 32 about chroma_db/*.bin being used by another process:
- Close Python/VS Code, then delete `chroma_db` in the project root (it will be recreated).
- Or ensure you properly close Chroma client in code:
   ```python
   # Example cleanup
   from chromadb import Client
   client = Client(...)
   try:
       # use client
       ...
   finally:
       client.shutdown()  # or client.close()
   ```

## Contributing
- Open issues or PRs
- Include tests for new features

## License
Specify license (e.g., MIT) here.

#gsk_EvXA9deznmE0F4VmngriWGdyb3FYvj1vwThm2qnMu6d4Xd8WN1
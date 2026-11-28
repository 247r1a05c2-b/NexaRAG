# NexaRAG — Semantic RAG Knowledge Platform

NexaRAG is a document-grounded AI knowledge platform with a Streamlit workspace for ingestion and Q&A, plus a FastAPI incident-commander API.

## Portfolio capabilities

- PDF, DOCX, PPTX, TXT and image ingestion.
- OCR fallback for scanned PDF pages and image uploads.
- Text chunking with overlap and source/page metadata.
- Sentence Transformer embeddings using all-MiniLM-L6-v2.
- Persistent Chroma vector storage and cosine-similarity retrieval.
- Hybrid ranking combining semantic similarity, lexical overlap and retrieval rank.
- Gemini-powered grounded answers and document tasks.
- Source/page references surfaced alongside retrieved passages.
- Knowledge integrity scanning, quarantine and safe repair workflow.
- Separate FastAPI incident commander with event correlation, timeline, hypotheses and human-reviewed proposals.
- SQLite persistence for incident records in the API service.

## Architecture

~~~text
PDF / DOCX / PPTX / TXT / Images
              |
        Text extraction + OCR
              |
       Chunking + metadata
              |
   Sentence Transformer embeddings
              |
       Chroma vector database
              |
     Semantic + lexical retrieval
              |
       Grounded Gemini response
              |
      Answer + source references

FastAPI Incident Commander
              |
     Event ingestion + correlation
              |
     Hypotheses + safe proposals
              |
       Human approval workflow
              |
        SQLite incident store
~~~

## Run the Streamlit RAG workspace

Python 3.11 is recommended.

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
~~~

Copy .env.example to .env. Configure a strong APP_ACCESS_PASSWORD (at least 12 characters) and your Gemini key. Then run:

~~~powershell
streamlit run app.py
~~~

The app refuses access until a password is configured. This protects uploaded documents and the local knowledge base from an accidentally public deployment.

## Run the FastAPI incident commander

In a second terminal, from the repository root:

~~~powershell
uvicorn backend.main:app --reload --port 8000
~~~

- API health: http://localhost:8000/api/health
- Interactive API docs: http://localhost:8000/docs

When NEXARAG_API_KEY is configured, every /api/* route except health requires the X-API-Key header. Production mode requires a 32-character API key and explicit CORS origins.

## Environment variables

| Variable | Purpose |
|---|---|
| GEMINI_API_KEY | Server-side Gemini API key |
| GEMINI_MODEL | Defaults to gemini-2.5-flash |
| APP_ACCESS_PASSWORD | Streamlit workspace password (12+ characters) |
| NEXARAG_CHROMA_PATH | Chroma data directory; mount persistent storage in cloud |
| NEXARAG_COLLECTION_NAME | Chroma collection name |
| NEXARAG_INCIDENT_DB_PATH | SQLite incident database path |
| NEXARAG_ENV | Set to production to enforce API security configuration |
| NEXARAG_API_KEY | API key required by FastAPI in production |
| NEXARAG_CORS_ORIGINS | Comma-separated allowed API origins |

Never commit .env, credentials, user documents or vector-store data. On Streamlit Cloud or other ephemeral hosting, configure a persistent volume or managed storage for Chroma; the default local directory alone is not durable across all hosting platforms.

## Tests

~~~powershell
python -m compileall backend src tests
PYTHONPATH=. pytest -q
~~~

GitHub Actions runs Python compilation and the offline test suite. Gemini API calls and cloud deployment need separate credentials and runtime verification.

## API examples

### Grounded query

POST /api/query

~~~json
{
  "question": "What caused the error?",
  "context": "Paste the relevant evidence here"
}
~~~

### Incident endpoints

- GET /api/health
- GET /api/incidents
- POST /api/incidents
- GET /api/incidents/{id}
- POST /api/incidents/{id}/events
- POST /api/incidents/{id}/analyze
- POST /api/incidents/{id}/proposals/{index}/approve

## Important limitations

- The Streamlit workspace uses the semantic Chroma retrieval pipeline. The separate incident Q&A endpoint uses its own context-grounding path; it is not yet a unified API over the same Chroma collection.
- Gemini usage requires a valid API key, quota and network access.
- OCR requires the Tesseract binary to be installed on the host, in addition to the Python package.
- SQLite is suitable for a single-instance demonstration. Use PostgreSQL for concurrent multi-instance production deployments.
- Healthcare, legal and finance modes are document assistants, not professional advice.

## License

MIT

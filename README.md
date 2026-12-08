# Smart Campus AI — Streamlit Frontend

Python Streamlit frontend for **Agentic AI-Based Smart Campus Digital Assistant using Multi-Agent Large Language Models, Retrieval-Augmented Generation (RAG), and Multimodal Artificial Intelligence**, designed for deployment on **Streamlit Community Cloud** and communicating strictly over authenticated REST APIs with the FastAPI backend.

## Directory Structure

```text
streamlit_app/
├── app.py                        # Main entrypoint & role-based router
├── requirements.txt              # Lightweight Streamlit Cloud dependencies
├── .gitignore                    # Excludes secrets.toml, .env, caches
├── .streamlit/
│   ├── config.toml               # Theme and server configuration
│   └── secrets.toml.example      # Template for API_BASE_URL configuration
├── services/                     # Typed REST API client & domain services
├── components/                   # Reusable UI components & Plotly charts
├── utils/                        # Session state, validation, error handling
├── views/                        # Role-based pages & functional modules
└── tests/                        # Unit & API integration tests
```

## Local Development

1. Ensure MySQL (`127.0.0.1:3306`), Ollama (`127.0.0.1:11434`, model `qwen2.5:3b`), and FastAPI backend (`http://127.0.0.1:8000`) are running.
2. Create `streamlit_app/.streamlit/secrets.toml` (gitignored) or set `API_BASE_URL=http://127.0.0.1:8000`:
   ```toml
   API_BASE_URL = "http://127.0.0.1:8000"
   APP_TITLE = "Smart Campus AI"
   REQUEST_TIMEOUT = 60
   ```
3. Run from `C:\SmartCampusAI`:
   ```powershell
   START_STREAMLIT.bat
   ```
   Or manually:
   ```powershell
   cd C:\SmartCampusAI\streamlit_app
   ..\backend\.venv\Scripts\streamlit.exe run app.py --server.port 8501
   ```

## Deploying to Streamlit Community Cloud

1. Expose your local FastAPI backend over HTTPS (e.g., via Cloudflare Tunnel `start_tunnel.bat`).
2. Push this repository to GitHub (verify `.streamlit/secrets.toml` is **not** committed).
3. In [Streamlit Community Cloud](https://share.streamlit.io/), create a new app:
   - **Main file path**: `streamlit_app/app.py`
   - **Python version**: `3.12`
4. In **App Settings -> Secrets**, add:
   ```toml
   API_BASE_URL = "https://your-backend-tunnel-domain.example.com"
   APP_TITLE = "Smart Campus AI"
   REQUEST_TIMEOUT = 60
   ```

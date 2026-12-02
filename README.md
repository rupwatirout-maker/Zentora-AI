# Zentora AI

Full-stack cognitive workspace combining a FastAPI backend, local and cloud language model routing, retrieval-augmented generation (RAG), deterministic mathematical evaluation, and a React 19 interface with WebGL2 shaders and voice dictation.

Designed and maintained by **ROOP**.

## System Workflow

Every user action follows a strict authenticated pipeline from the browser to storage and inference:

```mermaid
flowchart LR
    UI["React 19 + Vite UI"] -->|HTTPS + Bearer JWT| API["FastAPI Router Layer"]
    API -->|Token & Owner Check| Auth["Core Security & Dependencies"]
    Auth -->|User Record| DB["SQLite / SQLAlchemy"]
    API -->|/api/upload| Doc["DocumentProcessor + ChromaDB"]
    API -->|/api/chat| Orch["AgentManager & Orchestrator"]
    Orch -->|Tools / SymPy| Tools["Calculator & Datetime Tools"]
    Orch -->|Document Query| Doc
    Orch -->|Generation| LLM["Ollama / Gemini / OpenAI / Groq / Claude"]
```

### Request Lifecycle

1. **Authentication & Session Bootstrap:** Users register at `POST /api/auth/signup` (creating an isolated `User`, `Profile`, and `Settings` row in one transaction) and authenticate at `POST /api/auth/login` to receive a signed HS256 JWT (`access_token`).
2. **Per-User Access Enforcement:** Protected endpoints validate the bearer token via `get_current_user` and verify resource ownership (`verify_resource_owner`) before reading or mutating chats, history, uploaded files, profiles, or settings.
3. **Document Ingestion (RAG):** Files uploaded from the workspace (`POST /api/upload/?user_id=...`) are stored with UUID filenames, parsed into text (`PyMuPDF` for `.pdf`, `python-docx` for `.docx`, UTF-8 read for `.txt`), chunked, and indexed into ChromaDB scoped by `user_id`.
4. **Query Routing & Response:** Chat messages (`POST /api/chat/`) pass through tool checks, deterministic math evaluation (`SymPy`), optional ChromaDB document context retrieval, and the configured model provider (`Ollama` by default, or cloud APIs), then persist to the `chats` table and refresh the recent conversation sidebar.
5. **Voice Input:** Browser speech recognition (`SpeechRecognition` / `webkitSpeechRecognition`) converts spoken input directly into the chat composer without leaving the workspace.

## Project Structure

```text
Zentora-AI/
├── BACKEND/
│   ├── app/
│   │   ├── admin/                  # Admin dashboard and user management endpoints
│   │   ├── ai/
│   │   │   ├── agents/             # Request orchestration and prompt assembly
│   │   │   ├── math/               # Deterministic SymPy expression solver
│   │   │   ├── memory/             # Recent conversation context loader
│   │   │   ├── orchestrator/       # Route classification (math, document, general)
│   │   │   ├── providers/          # Ollama, Gemini, OpenAI, Groq, Claude adapters
│   │   │   ├── rag/                # Document parsing, chunking, embeddings, ChromaDB
│   │   │   └── tools/              # Calculator and date/time utilities
│   │   ├── api/                    # REST routers (auth, chat, history, profile, settings, upload, admin)
│   │   ├── core/                   # Environment validation, bcrypt/JWT helpers, owner checks
│   │   ├── database/               # SQLAlchemy engine, session lifecycle, schema setup
│   │   ├── models/                 # ORM models (User, Profile, Settings, Chat, History, UploadedFile)
│   │   ├── repositories/           # Database query layer
│   │   ├── schemas/                # Pydantic v2 request/response validation schemas
│   │   ├── services/               # Domain business logic
│   │   └── main.py                 # FastAPI app, startup config checks, CORS middleware
│   ├── tests/                      # Automated unit and API isolation tests
│   ├── .env.example                # Backend environment template
│   └── requirements.txt            # Pinned Python dependencies
├── FRONTEND/
│   ├── src/
│   │   ├── components/
│   │   │   ├── backgrounds/        # Custom WebGL2 GLSL neural fiber shader canvas
│   │   │   └── chat/               # Sidebar with live search, ChatWindow, ChatInput (mic + upload)
│   │   ├── context/                # AuthContext and ChatContext state management
│   │   ├── hooks/                  # useAuth, useChat, useTheme
│   │   ├── pages/                  # Landing, Login, Signup, Chat, History, Settings
│   │   └── services/               # Axios API client, JWT interceptors, chat/upload services
│   ├── .env.example                # Frontend environment template
│   └── package.json                # React 19 + Vite 8 configuration
├── docs/                           # Architecture, PRD, security, and test documentation
├── screenshots/                    # Interface reference captures
└── .gitignore                      # Blocks .env files, local DBs, uploads, caches, and builds
```

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| Frontend Core | React 19, Vite 8, React Router 7, Tailwind CSS 4 |
| Motion & Graphics | Framer Motion, Custom WebGL2 GLSL 300 es Shaders, Three.js |
| UI & Networking | Lucide React, Axios (Bearer JWT interceptors), Web Speech API |
| Backend API | Python 3.13, FastAPI, Uvicorn, Pydantic v2 (`pydantic-settings`) |
| Persistence & Vector DB | SQLAlchemy 2.0, SQLite, ChromaDB, Sentence-Transformers |
| Security | `bcrypt` (12 rounds), `python-jose` (HS256 JWT), strict startup config validation |
| Inference & Computation | Ollama (`phi3`), Gemini, OpenAI, Groq, Claude, SymPy, PyMuPDF, `python-docx` |

## Security Controls

- **Startup Environment Validation:** `Settings.validate_runtime_config()` refuses to start if `JWT_SECRET_KEY` is shorter than 32 characters, uses placeholder values, sets `JWT_ALGORITHM` away from `HS256`, or configures wildcard (`*`) CORS origins.
- **Credential Hygiene:** Passwords are validated (8–72 UTF-8 bytes), hashed with per-password random salts via `bcrypt`, and never returned in API responses (`UserResponse`).
- **Per-User Data Isolation:** Every user-scoped route (`/api/chat`, `/api/history`, `/api/profile`, `/api/settings`, `/api/upload`) requires a valid JWT (`get_current_user`) and verifies ownership (`verify_resource_owner`), blocking cross-account reads and deletions with HTTP `403`.
- **Repository Hygiene:** `.gitignore` excludes `.env`, `*.db`, `uploads/`, `chroma_db/`, `vector_db/`, `venv/`, `node_modules/`, and build artifacts.

## Local Setup

### Prerequisites

- Python 3.11–3.13
- Node.js 18+
- Ollama running locally on port `11434` (with `phi3` pulled) if using `AI_PROVIDER=ollama`

### 1. Environment Configuration

Copy the environment templates and set a strong `JWT_SECRET_KEY` (32+ random characters) in `BACKEND/.env`:

```powershell
Copy-Item "BACKEND\.env.example" "BACKEND\.env"
Copy-Item "FRONTEND\.env.example" "FRONTEND\.env"
```

### 2. Backend Setup and Launch

From the project root (`Zentora-AI`):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r BACKEND\requirements.txt
Set-Location BACKEND
..\venv\Scripts\uvicorn.exe app.main:app --reload
```

- API base URL: `http://127.0.0.1:8000`
- Health check: `http://127.0.0.1:8000/health`
- Interactive OpenAPI docs: `http://127.0.0.1:8000/docs`

### 3. Frontend Setup and Launch

In a second terminal:

```powershell
Set-Location FRONTEND
npm install
npm run dev
```

- Web app URL: `http://localhost:5173`
- Production bundle command: `npm run build` (outputs to `FRONTEND/dist/`)

## Running Tests

Run the authentication, startup configuration validation, and per-user data isolation tests from `BACKEND`:

```powershell
Set-Location BACKEND
..\venv\Scripts\python.exe -m unittest tests\test_auth.py -v
```

## API Reference

| Method | Endpoint | Purpose | Auth |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Service health status | No |
| `POST` | `/api/auth/signup` | Register user, profile, and default settings | No |
| `POST` | `/api/auth/login` | Authenticate credentials and issue JWT | No |
| `GET` | `/api/auth/me` | Return authenticated user profile | Bearer |
| `POST` | `/api/auth/change-password` | Verify current password and update hash | Bearer |
| `POST` | `/api/chat/` | Submit chat message and persist reply | Bearer (Owner) |
| `GET` | `/api/chat/history/{user_id}` | List user conversation records | Bearer (Owner) |
| `DELETE` | `/api/chat/{chat_id}` | Delete an owned conversation record | Bearer (Owner) |
| `GET` | `/api/history/{user_id}` | Retrieve conversation history | Bearer (Owner) |
| `DELETE` | `/api/history/{chat_id}` | Delete single history record | Bearer (Owner) |
| `DELETE` | `/api/history/user/{user_id}` | Clear all user chat history | Bearer (Owner) |
| `POST` | `/api/upload/?user_id={id}` | Upload and index `.pdf`, `.docx`, or `.txt` | Bearer (Owner) |
| `GET` | `/api/upload/{user_id}` | List uploaded files for user | Bearer (Owner) |
| `DELETE` | `/api/upload/{file_id}` | Delete file, metadata, and vectors | Bearer (Owner) |
| `GET` | `/api/profile/{user_id}` | Read user profile | Bearer (Owner) |
| `PUT` | `/api/profile/{user_id}` | Update user profile | Bearer (Owner) |
| `GET` | `/api/settings/{user_id}` | Read user workspace preferences | Bearer (Owner) |
| `PUT` | `/api/settings/{user_id}` | Update workspace preferences | Bearer (Owner) |
| `GET` | `/admin/dashboard` | System-wide aggregate metrics | Admin |
| `GET` | `/admin/users` | List users without password hashes | Admin |

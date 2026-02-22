# AI Collab Server

The **AI Collab Server** is a centralized collaboration and storage platform designed to resolve and synchronize local-first semantic Directed Acyclic Graphs (DAGs), such as those produced by the [llm-git (lgit)](https://github.com/kallolchakraborty/llm-git) ecosystem.

It provides a RESTful API to manage semantic commits (including tracking intent, prompts, and the invoking AI models) and a Context Addressed Storage (CAS) mechanism for artifact blobs.

---

## 🏗️ System Design & Architecture

The server acts as a centralized remote repository for `llm-git`, extending the local-first Directed Acyclic Graph (DAG) into a synchronized multi-user environment.

### Core Paradigms
1. **Semantic Separation**: Like Git, metadata (commits) and objects (blobs) are stored entirely separately.
2. **Immutability (CAS)**: Files uploaded to the `storage/objects` dir are keyed exactly by their SHA-256 byte payload. Identical files from different clients naturally resolve to the exact same hash, automatically deduplicating network storage.
3. **Topological Mapping**: Commits define causal history by mapping node-to-node parent IDs while embedding standard AI contextual metadata (`prompt`, `intent`, `model`).

### Component Interaction Flow

```mermaid
graph TD;
    Client[llm-git UI / CLI] -->|POST Blob /api/v1/objects/upload| API_Upload[Objects Endpoint]
    API_Upload --> CAS[StorageService: cryptographic hashing]
    CAS --> StorageFS[(Local File System /objects/..)]
    
    Client -->|POST Commit /api/v1/commits| API_Commit[Commits Endpoint]
    API_Commit --> DB[(SQLAlchemy / SQLite)]
    
    DB -.-> |Points to| StorageFS
```

The server design strictly follows **Clean Architecture**, organized in the `app` directory according to Google's Python Style Guide:
- **`app/core/`**: Pydantic v2 models representing the domain concepts (Commits, Snapshots, Repository) and dynamic environment configurations.
- **`app/infrastructure/`**: Database mapping (SQLAlchemy) and persistence logic. Stores the topological DAG constraints.
- **`app/services/`**: Low-level generic capabilities like the cryptographic Content-Addressed Storage (CAS) logic (`storage.py`).
- **`app/api/`**: FastAPI routing handling request lifecycle and schema validation.

---

## 🚀 Quickstart Guide

### 1. Prerequisites
- Python 3.10+
- `pip` or preferred package manager

### 2. Installation
Clone the repository (if applicable) and navigate to the `AI Collab Server` directory.

Establish a virtual environment and install the dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configuration (Optional)
The server dynamically adapts based on environment variables or a `.env` file via `pydantic-settings`. Create a `.env` file in the root directory to override defaults:
```env
APP_NAME="AI Collab Server"
HOST="0.0.0.0"
PORT=8002
STORAGE_BASE_DIR="storage"
DATABASE_URL="sqlite:///./storage/metadata/collab.db"
```

### 4. Running the Server
To execute the server locally using the dynamic configuration:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8002
```

---

## 📖 How to Use the API

Once the server is running, the interactive Swagger documentation is immediately available at:
👉 **[http://localhost:8002/docs](http://localhost:8002/docs)**

### Standard Workflow

#### 1. Upload Artifacts (Blobs)
Before creating a commit, you must upload the raw file contents (artifacts) referenced in that commit. The server hashes the content and stores it immutably.
- **Endpoint:** `POST /api/v1/objects/upload`
- **Payload:** Multipart Form Data (`file`)
- **Returns:** The generated SHA-256 hash.

#### 2. Create a Semantic Commit
Once files are uploaded, you can link them into the DAG by creating a Commit node. This connects the semantic metadata (what the AI was asked to do) with the physical file hashes.
- **Endpoint:** `POST /api/v1/commits`
- **Payload Example (JSON):**
  ```json
  {
    "message": "Implement user authentication subsystem",
    "snapshot": {
      "src/auth.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    },
    "parent_ids": ["prev-commit-id-8char"],
    "intent": "Secure the API routes using JWT tokens.",
    "prompt": "Create a FastAPI authentication wrapper using standard JWT claims.",
    "model": "gpt-4-turbo"
  }
  ```

#### 3. Retrieve Network Topology (Commits)
Fetch the synchronized history of the repository from the central server.
- **Endpoint:** `GET /api/v1/commits`
- **Returns:** An array of all `Commit` objects, allowing the client to reconstruct the DAG visually or logically.

#### 4. Download Artifacts
Whenever a client checks out a specific commit, it can retrieve the raw file blobs from the server using the hashes documented in the commit's `snapshot`.
- **Endpoint:** `GET /api/v1/objects/{sha256_hash}`
- **Returns:** The raw binary stream (octet-stream) of the file.

---

## 🛠️ Codebase Structure

```text
├── main.py                     # ASGI application factory and global routing
├── requirements.txt            # Python dependencies (FastAPI, SQLAlchemy, etc.)
├── app/
│   ├── api/
│   │   └── routes.py           # Endpoint definitions (/commits, /objects)
│   ├── core/
│   │   ├── config.py           # Environment var injection (BaseSettings)
│   │   └── models.py           # Pydantic v2 schemas for request validation
│   ├── infrastructure/
│   │   └── database.py         # SQLAlchemy configuration and SQLite engine mapping
│   └── services/
│       └── storage.py          # Pure hash-based CAS (Content-Addressed Storage) logic
└── storage/                    # Autogenerated persistence folder
    ├── metadata/               # SQLite database location (collab.db)
    └── objects/                # Raw blob topology (e.g., /e3/b0c442...)
```

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).

---

## 👨‍💻 Author

**Kallol Chakraborty**
- GitHub: [@kallolchakraborty](https://github.com/kallolchakraborty)
- Role: Primary Developer & Architect

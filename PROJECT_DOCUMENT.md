# DocuMind

**Project type:** Full-stack AI document analysis and retrieval application  
**Repository:** `itsharshitpal/DocuMind`
**Primary runtime:** Python 3.12, FastAPI, Uvicorn  
**Deployment target:** Docker on AWS ECS with AWS Fargate  
**Document version:** 1.0

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Problem Statement](#2-problem-statement)
3. [Uses and Target Users](#3-uses-and-target-users)
4. [Main Features](#4-main-features)
5. [System Architecture](#5-system-architecture)
6. [Technology Stack](#6-technology-stack)
7. [Project Structure](#7-project-structure)
8. [Data and Storage Design](#8-data-and-storage-design)
9. [Agentic RAG Workflow](#9-agentic-rag-workflow)
10. [Document Analysis and Comparison](#10-document-analysis-and-comparison)
11. [Authentication and Security](#11-authentication-and-security)
12. [API Reference Overview](#12-api-reference-overview)
13. [Run Locally](#13-run-locally)
14. [Configuration](#14-configuration)
15. [Docker](#15-docker)
16. [AWS Deployment](#16-aws-deployment)
17. [CI/CD Pipeline](#17-cicd-pipeline)
18. [Testing and Quality Checks](#18-testing-and-quality-checks)
19. [Observability](#19-observability)
20. [Evaluation](#20-evaluation)
21. [Limitations and Production Improvements](#21-limitations-and-production-improvements)
22. [Troubleshooting](#22-troubleshooting)

---

## 1. Executive Summary

**DocuMind** is a web application that lets users upload, organize, search, chat with, analyze, and compare enterprise documents. It supports PDF, DOCX, and TXT documents and combines traditional document parsing with dense vector retrieval, lexical search, reranking, and hosted or local language models.

DocuMind provides:

- Session-based, user-isolated document knowledge bases
- General chat and grounded document chat
- Streaming responses with page-level citations
- Document summaries and structured analysis
- PDF and non-PDF document comparison
- Human review and revision workflows
- Saved reports that can be downloaded as PDF or DOCX
- Account authentication and usage limits
- AWS deployment automation with GitHub Actions

The application is implemented as a FastAPI ASGI service with a vanilla HTML/CSS/JavaScript frontend. AI workflows use LangChain and LangGraph, while document indexes use ChromaDB and SQLite FTS5.

## 2. Problem Statement

Organizations store important information in long and distributed documents such as annual reports, policies, contracts, insurance documents, and technical manuals. Finding answers manually is slow, and keyword search often misses relevant context or returns answers without reliable source references.

DocuMind addresses these problems by:

1. Ingesting documents and preserving page boundaries.
2. Creating semantic and keyword search indexes.
3. Using hybrid retrieval and reranking to select relevant passages.
4. Generating answers only from retrieved evidence.
5. Returning source filenames, page numbers, and excerpts.
6. Providing user-specific knowledge bases, history, reports, and review decisions.

## 3. Uses and Target Users

### Typical uses

| Use case | Example |
| --- | --- |
| Annual report analysis | Ask for revenue, profit, solvency ratio, or year-over-year changes. |
| Policy discovery | Find eligibility, exclusions, renewal rules, or claim conditions. |
| Contract review | Compare document revisions and identify added or removed clauses. |
| Due diligence | Search and summarize a collection of enterprise documents. |
| Research assistance | Ask follow-up questions across multiple uploaded documents. |
| Knowledge-base operations | Create named collections and retain chat and source references. |

### Intended users

- Business analysts
- Compliance and risk teams
- Insurance and financial-services staff
- Legal and operations teams
- Researchers and knowledge workers
- Developers evaluating RAG systems

## 4. Main Features

### Document Chat

- Upload PDF, DOCX, or TXT files.
- Use files from a server-side predefined dataset.
- Create named, user-specific knowledge bases.
- Switch between knowledge bases and conversations.
- Receive streamed responses using Server-Sent Events.
- Use General Chat or Document Chat.
- Receive grounded answers with citations.
- Preview source pages and highlighted evidence.
- Continue follow-up conversations after refresh.

### Document Analysis

- Generate a document title and summary.
- Extract keywords and document metadata.
- Identify languages and page counts.
- Supply custom analysis instructions.
- Save account-level instruction defaults.
- Run large jobs in the background.
- Save generated reports automatically.

### Document Comparison

- Align PDF pages and detect:
  - Added content
  - Removed content
  - Modified content
  - Unchanged content
- Compare non-PDF or section-based documents.
- Produce an overall comparison summary.
- Support custom instructions and revision feedback.

### Reports and Human Review

- Save analysis and comparison results per account.
- Filter, search, and paginate saved reports.
- View review status and revision history.
- Approve results or request changes.
- Regenerate a revision from reviewer feedback.
- Export reports to PDF or DOCX.

### Account and Platform Features

- Signup and login
- Password validation and password changes
- Secure HTTP-only browser sessions
- Theme preferences
- Per-user usage quotas
- Request IDs and structured logs
- Optional LangSmith tracing

## 5. System Architecture

```mermaid
flowchart LR
    Browser["Browser UI<br/>HTML, CSS, JavaScript"] --> ASGI["FastAPI and Uvicorn"]

    ASGI --> Auth["Authentication and authorization"]
    ASGI --> API["REST API and streaming endpoints"]
    ASGI --> Portal["PortalService orchestration"]

    Portal --> Chat["General and document chat"]
    Portal --> Analysis["Document analysis"]
    Portal --> Compare["Document comparison"]
    Portal --> Jobs["Background job queue"]

    Chat --> RAG["Rewrite, hybrid retrieval, rerank"]
    RAG --> Dense[("ChromaDB<br/>Dense vector index")]
    RAG --> Lexical[("SQLite FTS5<br/>BM25 lexical index")]

    Portal --> Provider["Groq, OpenAI, or Google Gemini"]
    Portal --> Embed["Hugging Face or Google embeddings"]
    Portal --> Storage[("SQLite and filesystem storage")]

    Auth --> Storage
    Jobs --> Storage
```

### Deployment Architecture

```mermaid
flowchart LR
    Developer["Developer"] --> Git["GitHub repository"]
    Git --> Actions["GitHub Actions"]

    Actions --> Tests["Flake8, pytest, Bandit, pip-audit"]
    Actions --> Build["Docker build"]
    Tests --> Deploy["AWS deployment job"]
    Build --> Deploy

    Deploy -->|OIDC| IAM["AWS IAM deployment role"]
    Deploy --> ECR[("Amazon ECR")]
    ECR --> ECS["Amazon ECS service"]
    ECS --> Fargate["AWS Fargate task"]

    Fargate --> Secrets["AWS Secrets Manager"]
    Fargate --> Logs["Amazon CloudWatch Logs"]
    Fargate --> Groq["Groq API"]
    Fargate --> HuggingFace["Hugging Face API"]
```

### Request Flow

```mermaid
sequenceDiagram
    participant U as Browser
    participant F as FastAPI
    participant P as PortalService
    participant I as IndexService
    participant R as Model Provider

    U->>F: POST document or chat request
    F->>F: Validate user, session, input, and quotas
    F->>P: Dispatch workflow
    alt Upload or index
        P->>P: Parse PDF/DOCX/TXT
        P->>I: Chunk and embed documents
        I-->>P: Indexed document manifest
    else Chat
        P->>I: Hybrid retrieval and reranking
        I-->>P: Ranked evidence chunks
        P->>R: Generate grounded answer
        R-->>P: Validated response
    else Analysis or comparison
        P->>R: Generate structured result
        R-->>P: Validated Pydantic result
    end
    P-->>F: Result and optional review ID
    F-->>U: JSON or Server-Sent Events
```

## 6. Technology Stack

| Area | Technology |
| --- | --- |
| Language | Python 3.12 |
| API framework | FastAPI and Starlette |
| ASGI server | Uvicorn |
| Frontend | HTML5, CSS, vanilla JavaScript |
| Data validation | Pydantic |
| AI orchestration | LangChain and LangGraph |
| Optional tracing | LangSmith |
| Language providers | Groq, OpenAI, Google Gemini |
| Embeddings | Hugging Face Inference or Google embeddings |
| Local reranking | FastEmbed cross-encoder |
| Optional reranking | Cohere Rerank |
| Dense retrieval | ChromaDB |
| Lexical retrieval | SQLite FTS5 and BM25 |
| Accounts and limits | SQLite |
| PDF parsing | PyMuPDF |
| DOCX/TXT parsing | python-docx, docx2txt, standard text parsing |
| Report export | ReportLab and python-docx |
| Streaming | Server-Sent Events |
| Logging | structlog |
| Packaging | Docker |
| CI/CD | GitHub Actions |
| Cloud deployment | Amazon ECR, ECS, Fargate, IAM, Secrets Manager, CloudWatch |
| Testing | pytest, Flake8, Bandit, pip-audit |

## 7. Project Structure

```text
.
├── app/
│   ├── ai_module/                 # Parsing, chat, analysis, comparison, retrieval
│   ├── api/                       # REST and authentication routes
│   ├── config/                    # Environment-backed typed settings
│   ├── services/                  # Storage, sessions, reviews, reports, jobs
│   ├── ui/                        # HTML, CSS, and JavaScript frontend
│   ├── utils/                     # Logging, tracing, and provider helpers
│   └── main.py                    # Application factory and page routes
├── data_downloading_script/       # Standalone Streamlit document downloader
├── deploy/
│   └── task-definition.json       # ECS Fargate task definition
├── documents/                     # Server-side document dataset
├── tests/                         # pytest test suite
├── .github/workflows/             # CI and deployment workflows
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── PROJECT_DOCUMENT.md
```

Key source responsibilities:

- `app/main.py`: FastAPI application, lifespan, middleware, health, UI, docs, and API setup
- `app/services/document_workflows.py`: High-level portal orchestration
- `app/api/routes.py`: Document, chat, reports, review, and job endpoints
- `app/api/auth_routes.py`: Local account and browser-session endpoints
- `app/ai_module/document_chat_graph.py`: Document-chat routing and RAG graph
- `app/ai_module/retrieval.py`: Chroma, FTS5, and session index coordination
- `app/ai_module/document_ingestion.py`: Upload validation and document parsing
- `app/services/session_storage.py`: Knowledge-base manifests and user-owned documents
- `app/services/accounts.py`: Passwords and login-session storage

## 8. Data and Storage Design

The local application uses persistent files and SQLite rather than a separate database server.

```mermaid
erDiagram
    ACCOUNT ||--o{ LOGIN_SESSION : creates
    ACCOUNT ||--o{ KNOWLEDGE_BASE : owns
    KNOWLEDGE_BASE ||--o{ DOCUMENT : contains
    DOCUMENT ||--o{ CHUNK : produces
    ACCOUNT ||--o{ CONVERSATION : owns
    CONVERSATION ||--o{ MESSAGE : contains
    ACCOUNT ||--o{ REPORT : owns
    REPORT ||--o{ REVIEW : has

    ACCOUNT {
        text id PK
        text username
        blob password_hash
        text theme
    }
    LOGIN_SESSION {
        blob token_hash PK
        text account_id FK
        integer expires_at
    }
    KNOWLEDGE_BASE {
        text session_id PK
        text owner
        text name
    }
    DOCUMENT {
        text sha256 PK
        text filename
    }
    CHUNK {
        text source_id PK
        integer page
        text text
    }
    CONVERSATION {
        text conversation_id PK
        text owner
    }
    REPORT {
        text review_id PK
        text owner
        text type
    }
```

### Storage locations

| Store | Default location | Purpose |
| --- | --- | --- |
| Accounts and login sessions | `output/storage/accounts.sqlite3` | Local authentication |
| Request limits | `output/storage/request_limits.sqlite3` | Minute/day quotas |
| Knowledge bases | `output/storage/sessions/` | Manifests, parsed documents, indexes, history |
| Reports and reviews | `output/storage/result_reviews/` | Generated reports and reviewer decisions |
| Instruction defaults | `output/storage/instruction_defaults/` | Account custom defaults |
| Application logs | `logs/documind_*.jsonl` | Structured runtime logs |
| Docker persistent volume | `/app/output` | Container storage |

The `STORAGE_DIR`, `OUTPUT_DIR`, and `DATASET_DIR` settings can override these paths.

## 9. Agentic RAG Workflow

```mermaid
flowchart TD
    Start["User message"] --> Intent{"Classify intent"}
    Intent -->|General chat| General["Generate non-retrieval reply"]
    Intent -->|Document chat| History["Read recent document-chat history"]
    History --> Rewrite["Rewrite follow-up with conversation context"]
    Rewrite --> Dense["Dense retrieval in Chroma"]
    Rewrite --> Lexical["BM25 retrieval in SQLite FTS5"]
    Dense --> Fuse["Reciprocal Rank Fusion"]
    Lexical --> Fuse
    Fuse --> Rerank["Cross-encoder reranking"]
    Rerank --> Evidence{"Relevant evidence found?"}
    Evidence -->|No| NoEvidence["Return no-evidence response"]
    Evidence -->|Yes| Answer["Generate answer from evidence only"]
    Answer --> Validate{"Citations refer to source context?"}
    Validate -->|No| NoEvidence
    Validate -->|Yes| Citation["Resolve filenames, pages, and excerpts"]
    General --> Save["Save conversation history"]
    NoEvidence --> Save
    Citation --> Save
    Save --> Stream["Stream JSON/SSE events"]
```

Document chunks retain source IDs, filenames, and page numbers. The answer model receives the user question, selected conversation history, and retrieved passages. It may cite only source IDs included in that request context.

Retrieval settings include:

- Dense candidate count
- Lexical candidate count
- Minimum semantic similarity
- RRF rank fusion
- Local or Cohere reranking
- Final context size
- Cached retrieval results

If no evidence is found or the answer has invalid citations, DocuMind returns a safe no-evidence response instead of inventing an answer.

## 10. Document Analysis and Comparison

```mermaid
flowchart LR
    Upload["Upload document"] --> Validate["Type, size, pages, and character limits"]
    Validate --> Parse["Extract text and page boundaries"]
    Parse --> Analysis["Generate title, summary, keywords, and metadata"]
    Parse --> Compare["Align text and identify changes"]
    Analysis --> Result["Validate and structure result"]
    Compare --> Result
    Result --> Cache["Check or update TTL cache"]
    Result --> Review["Create pending human review"]
    Review --> Decision{"Reviewer decision"}
    Decision -->|Approve| Saved["Save approved report"]
    Decision -->|Request changes| Revision["Regenerate using review notes"]
    Revision --> Review
    Saved --> Export["Download PDF or DOCX"]
```

For PDF comparisons, the application aligns pages and identifies changed content. For documents or sections that do not fit page-based alignment, it uses text-section comparison logic.

Review decisions are linked to previous revisions. The latest reviewer note takes priority when generating a revision.

## 11. Authentication and Security

DocuMind supports three authentication modes:

| Mode | Use |
| --- | --- |
| `sqlite` | Browser login with local SQLite accounts and HTTP-only cookies |
| `jwt` | Bearer JWT authentication for deployed/API use |
| `local` | Local development convenience mode |

Production configuration requires `AUTH_MODE=jwt` and a JWT secret of at least 32 characters.

Security controls include:

- Scrypt password hashing
- Random password salts
- Hashed browser-session tokens
- HTTP-only, Strict-SameSite cookies
- 8-hour browser sessions
- Session and account ownership checks
- Cross-origin mutation protection
- Filename and path validation
- Upload size, page, and extracted-character limits
- Per-user request quotas
- Per-IP authentication quotas
- Pydantic request and response validation
- Sanitized external log and error details
- Masked prompt and model-output traces

JWT deployments should validate issuer, audience, subject, expiration, and signature. API secrets must be supplied through environment variables or AWS Secrets Manager, never committed to Git.

## 12. API Reference Overview

The interactive API is available at `/api-reference` when running the application. `/api/health` provides a basic health response.

| Group | Main endpoints |
| --- | --- |
| Health | `GET /api/health` |
| Authentication | `POST /api/auth/signup`, `POST /api/auth/login`, `POST /api/auth/logout` |
| Account | `GET /api/auth/account`, `PUT /api/auth/account/theme`, `PUT /api/auth/account/password` |
| Dataset | `GET /api/dataset/files`, `POST /api/dataset/knowledge-bases` |
| Knowledge bases | `GET /api/sessions`, `POST /api/sessions`, `DELETE /api/sessions/{id}` |
| Documents | `POST /api/sessions/{id}/documents`, `DELETE /api/sessions/{id}/documents/{hash}` |
| Jobs | `GET /api/jobs/{job_id}` |
| Chat | `POST /api/sessions/{id}/chat`, `POST /api/sessions/{id}/chat/stream` |
| Conversations | `GET`, `PUT`, and `DELETE /api/conversations/{id}` |
| Analysis | `POST /api/analyze` |
| Comparison | `POST /api/compare` |
| Instructions | `GET /api/instructions`, `PUT /api/instructions/{workflow}` |
| Reviews | `GET /api/reviews/{id}`, `PUT /api/reviews/{id}` |
| Reports | `GET /api/reports`, `GET /api/reports/{id}`, `GET /api/reports/{id}/download` |

Long-running operations can return `202 Accepted` with a job ID and `Location` header.

## 13. Run Locally

### Prerequisites

- Python 3.12
- `uv`
- Git
- An API key for at least one chat provider
- A Hugging Face token if using hosted Hugging Face embeddings
- Docker, optional, for container execution

### macOS

```sh
brew install uv
git clone https://github.com/itsharshitpal/DocuMind.git
cd DocuMind

uv python install 3.12
uv venv env --python 3.12
source env/bin/activate

uv pip install -r requirements.txt

cp .env.example .env
```

Start the app:

```sh
uvicorn app.main:app --host 127.0.0.1 --port 8080 --reload
```

Open:

- App: `http://127.0.0.1:8080`
- Health: `http://127.0.0.1:8080/api/health`
- Documentation: `http://127.0.0.1:8080/docs`
- API reference: `http://127.0.0.1:8080/api-reference`

### Standalone Document Downloader

The Streamlit downloader is separate from FastAPI.

```sh
streamlit run data_downloading_script/streamlit_app.py
```

Open `http://localhost:8501`. Downloaded files are saved under `data_downloading_script/downloads/`.

## 14. Configuration

Start with `.env.example` and fill only the providers and services you use.

### Provider configuration

| Variable | Purpose |
| --- | --- |
| `LLM_PROVIDER` | Analysis and comparison provider: `groq`, `openai`, or `google` |
| `CHAT_LLM_PROVIDER` | Optional chat-only provider override |
| `GROQ_API_KEY` | Groq credentials |
| `OPENAI_API_KEY` | OpenAI credentials |
| `GOOGLE_API_KEY` | Google Gemini credentials |
| `GROQ_CHAT_MODEL` | Groq model ID |
| `OPENAI_CHAT_MODEL` | OpenAI model ID |
| `GOOGLE_CHAT_MODEL` | Gemini model ID |
| `EMBEDDING_PROVIDER` | `huggingface` or `google` |
| `HF_TOKEN` | Hugging Face credentials |
| `COHERE_API_KEY` | Optional Cohere reranker credentials |

Example OpenAI setup:

```dotenv
LLM_PROVIDER=openai
CHAT_LLM_PROVIDER=openai
OPENAI_API_KEY=your-key
OPENAI_CHAT_MODEL=gpt-4.1-mini
EMBEDDING_PROVIDER=huggingface
HF_TOKEN=your-hugging-face-token
```

Example Groq setup:

```dotenv
LLM_PROVIDER=groq
CHAT_LLM_PROVIDER=groq
GROQ_API_KEY=your-key
GROQ_CHAT_MODEL=qwen/qwen3.8-27b
EMBEDDING_PROVIDER=huggingface
HF_TOKEN=your-hugging-face-token
```

Important application settings include `APP_ENV`, `AUTH_MODE`, `JWT_SECRET`, `STORAGE_DIR`, `DATASET_DIR`, `OUTPUT_DIR`, `CORS_ORIGINS`, upload limits, request quotas, retrieval limits, reranker settings, and model timeout/retry values.

Do not place real secrets in committed `.env.example` or source files.

## 15. Docker

Build and run:

```sh
docker build -t documind .
docker volume create documind-data
docker run --rm -p 8080:8080 --env-file .env \
  --mount source=documind-data,target=/app/output \
  documind
```

The container:

- Runs as a non-root `documind` user
- Exposes port `8080`
- Uses `/app/output` for persistent application data
- Checks `GET /api/health`
- Runs Uvicorn with `app.main:app`

Docker validation in CI builds the image on every push and pull request.

## 16. AWS Deployment

DocuMind is configured to deploy to **AWS ECS using AWS Fargate** in region **`eu-north-1`**.

### AWS resources

| Resource | Repository configuration |
| --- | --- |
| Region | `eu-north-1` |
| ECS cluster | Configured through GitHub Actions variable `ECS_CLUSTER` |
| ECS service | Configured through GitHub Actions variable `ECS_SERVICE` |
| ECR repository | Configured through GitHub Actions variable `ECR_REPOSITORY` |
| Container image | `<account>.dkr.ecr.eu-north-1.amazonaws.com/documind-app:<git-sha>` |
| Task definition | `deploy/task-definition.json` |
| CPU and memory | 1 vCPU and 4 GB |
| Container port | `8080` |
| Task execution role | `DocuMind-task-execution-role-v1` |
| Secrets | AWS Secrets Manager for `GROQ_API_KEY` and `HF_TOKEN` |
| Logs | CloudWatch log group `/ecs/DocuMind-v1` |
| Authentication | GitHub Actions OIDC role `AWS_ROLE_ARN` |

The ECS service is a demo-style Fargate deployment with one task and no load balancer. It is not assigned a stable domain name by the repository. The task public IP can change after redeployments.

To discover a running deployment:

1. Open AWS Console → ECS.
2. Open the configured cluster and service.
3. Open `Tasks`.
4. Select the running task.
5. Copy its **Public IP** from Networking.

Use these endpoints with `http://TASK_PUBLIC_IP:8080`:

- `/`
- `/workspace`
- `/docs`
- `/api-reference`
- `/api/health`

The security group must permit inbound TCP port `8080` from the intended public IP range. HTTP access, a changing task IP, and ephemeral task storage are demo limitations rather than production-ready guarantees.

### Required GitHub Actions variables

| Variable | Purpose |
| --- | --- |
| `AWS_ROLE_ARN` | IAM role assumed through OIDC |
| `ECR_REPOSITORY` | ECR repository name |
| `ECS_CLUSTER` | ECS cluster name |
| `ECS_SERVICE` | ECS service name |

GitHub Actions does not store AWS access keys. The AWS deployment role must grant the required ECR, ECS, IAM, and monitoring actions.

## 17. CI/CD Pipeline

The CI/CD workflow:

1. Runs on push, pull request, and manual dispatch.
2. Sets up Python 3.12.
3. Resolves runtime and development dependencies.
4. Runs Flake8.
5. Runs pytest.
6. Audits dependencies with pip-audit.
7. Scans Python with Bandit.
8. Builds the Docker image.
9. If the commit is on `main` and the checks pass, deploys to ECS.

```mermaid
flowchart LR
    Push["Push or pull request"] --> Checkout["Checkout source"]
    Checkout --> Parallel["Parallel CI jobs"]
    Parallel --> Lint["Flake8 and pytest"]
    Parallel --> Security["pip-audit and Bandit"]
    Parallel --> Docker["Docker build"]
    Lint --> Gate{"Main push and all pass?"}
    Security --> Gate
    Docker --> Gate
    Gate -->|No| Stop["Stop"]
    Gate -->|Yes| OIDC["AWS OIDC login"]
    OIDC --> ECR["Build and push ECR image"]
    ECR --> ECS["Update ECS task definition and service"]
    ECS --> Monitor["Fail-fast rollout monitoring"]
```

The deployment workflow can publish to ECR even if the ECS service does not exist. In that case, it reports the image URI and skips service rollout; the operator must create the initial ECS service using the published image.

For subsequent deployments, the workflow:

- Publishes a Git SHA-tagged image and `latest`
- Renders a new ECS task definition
- Updates the ECS service
- Monitors task failures and ECS rollout state
- Fails quickly on unhealthy or stopped tasks
- Collects ECS diagnostics on failure

## 18. Testing and Quality Checks

Run the test suite locally:

```sh
python -m flake8 --select E9,F app data_downloading_script tests
python -m pytest -q tests
```

The test suite includes coverage for:

- API security and authentication
- File ingestion and recovery
- Document chat routing
- Analysis and comparison graphs
- Provider configuration
- Documentation rendering
- Report exports
- Request logging

Dependency audit:

```sh
uv pip compile requirements.txt --no-emit-package orjson -o requirements.resolved.txt
python -m pip_audit --no-deps --disable-pip -r requirements.resolved.txt
python -m bandit -r app data_downloading_script -ll
```

The project also uses temporary dependency advisories for known Chroma-related server advisories. DocuMind uses the embedded ChromaDB client, not an exposed Chroma server.

## 19. Observability

DocuMind provides:

- Structured JSONL application logs
- Request IDs
- Operation start/completion/failure events
- Retrieval cache hit/miss events
- Provider and reranker failure events
- ECS container logs
- A basic health endpoint
- Optional LangSmith traces

Enable LangSmith with:

```dotenv
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your-key
LANGSMITH_PROJECT=DocuMind
LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com
```

For ECS deployments, CloudWatch is the primary infrastructure log target. LangSmith can provide nested LLM workflow traces.

Production observability should add:

- Prometheus or OpenTelemetry metrics
- CloudWatch dashboards and alarms
- Distributed tracing
- External uptime monitoring
- RAG retrieval quality dashboards
- Model cost and latency dashboards

## 20. Evaluation

Run the offline chat evaluation:

```sh
python -m app.ai_module.evals
```

The evaluator creates a synthetic document, retrieves evidence, and checks:

- Answer facts
- Citation pages
- Missing-evidence behavior
- General-chat routing
- Follow-up routing
- Unrelated-question handling

### Evaluation dimensions

| Area | Metrics |
| --- | --- |
| Document parsing | Extraction accuracy, page mapping, table handling |
| Retrieval | Recall@K, MRR, context precision, context recall |
| Answer quality | Faithfulness, factual correctness, relevance |
| Citations | Citation accuracy and page accuracy |
| Summarization | Coverage, coherence, faithfulness |
| Comparison | Change precision, recall, false positives |
| Security | Prompt injection resistance and unauthorized retrieval |
| Performance | Latency, tokens, and cost per request |

Useful evaluation methods include deterministic assertions, reference-based tests, reference-free grounding checks, LLM-as-a-judge evaluation, and human expert review.

## 21. Limitations and Production Improvements

Current design limitations:

- The ECS demo has no public load balancer or HTTPS termination.
- Task public IP addresses can change after redeployment.
- ECS task storage is ephemeral unless external persistent storage is added.
- One process owns the background-job queue.
- In-memory caches are process-local.
- ChromaDB and SQLite remain local to each task.
- The deployed demo does not support automatic horizontal scaling.
- The standalone downloader is independent and is not an AWS ETL pipeline.
- MCP integration is not implemented.
- An external LLM gateway is not implemented.

Recommended production improvements:

1. Use an Application Load Balancer with HTTPS.
2. Move accounts and application state to managed databases or durable storage.
3. Use EFS or an equivalent shared persistent volume when needed.
4. Store Chroma indexes in durable/object storage or migrate to a managed vector database.
5. Replace the in-process job queue with SQS and ECS workers.
6. Replace process-local caches with Redis or ElastiCache.
7. Add autoscaling, health alarms, and CloudWatch dashboards.
8. Add private networking and least-privilege IAM policies.
9. Add secret rotation and backup procedures.
10. Add a managed prompt registry and versioned evaluation datasets.
11. Add rate limiting at the load-balancer or API gateway level.
12. Implement audit logging for document access and report decisions.

## 22. Troubleshooting

### `.env` provider settings are ignored

- Verify the file is named `.env` in the project root.
- Restart the application after changing environment variables.
- Use a provider key matching `LLM_PROVIDER`.
- Set `HF_TOKEN` when using hosted Hugging Face embeddings.

### The application cannot start

- Confirm Python 3.12 is active.
- Confirm dependencies were installed in the virtual environment.
- Confirm `GROQ_API_KEY`, `OPENAI_API_KEY`, or `GOOGLE_API_KEY` is configured for the selected provider.
- Confirm `APP_ENV=production` also uses `AUTH_MODE=jwt` and a 32-character JWT secret.

### Hugging Face embeddings fail

- Check `HF_TOKEN`.
- Confirm the token has permission to use Hugging Face Inference Providers.
- Check Hugging Face quotas and upstream availability.
- The app may support an automatic local embedding fallback when hosted credits are unavailable.

### Docker reports a missing `orjson` package

DocuMind intentionally omits upstream `orjson` and installs the patched `meteorjson[orjson]` compatibility package. Use the resolved requirements command in the Dockerfile and do not add `orjson` separately.

### ECS task is unhealthy

- Check `/api/health`.
- Verify the task started with enough memory.
- Check CloudWatch logs in `/ecs/DocuMind-v1`.
- Verify model and embedding secrets exist in Secrets Manager.
- Verify outbound access to provider APIs, ECR, and Secrets Manager.
- Confirm the security group permits outbound traffic.

### ECS deployment does not roll out

- Confirm `ECS_CLUSTER`, `ECS_SERVICE`, `ECR_REPOSITORY`, and `AWS_ROLE_ARN` GitHub Actions variables.
- Confirm the GitHub deployment role can describe and update ECS resources.
- Confirm the ECS service and task definition exist.
- Confirm the task execution role can read secrets and write CloudWatch logs.

### Data is lost after ECS redeployment

This is expected for the demo's task-local storage. Persist application state outside the task or add durable storage before production use.

---

## Related Documentation

- [Interview Preparation Guide](INTERVIEW_PREPARATION.md)
- [Environment Template](.env.example)

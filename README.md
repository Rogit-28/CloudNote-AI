# CloudNote AI

A self-hosted, open-source collaborative knowledge base with an integrated AI layer. Think Notion meets local-first AI — real-time multi-user editing, databases, infinite canvas, and intelligent features like semantic search, task extraction, and knowledge graph inference, all running on your own infrastructure.

## Why?

Tools like Notion and AFFiNE are great, but they come with tradeoffs: paywalled AI, cloud-only processing, proprietary formats, and vendor lock-in. CloudNote AI is an attempt to build the same caliber of tool without those constraints:

- **Self-hosted** — your data stays on your machines
- **BYOK AI** — bring your own API keys (OpenAI, Anthropic, Gemini, OpenRouter), no subscriptions
- **Real-time collaboration** — CRDT-based sync, multiple users editing simultaneously
- **Open source** — AGPL-3.0, no proprietary components

## Architecture

The system is split into three services and two data stores:

```
┌───────────────────────────────────────────────────────┐
│                      Frontend                         │
│                SvelteKit 2 · :3000                    │
└──────────────────────┬────────────────────────────────┘
                       │
          ┌────────────┴────────────┐
          │                         │
          ▼                         ▼
┌─────────────────────┐   ┌─────────────────────────┐
│    Rust Server       │   │      AI Sidecar          │
│    Axum 0.8 · :3001  │   │  FastAPI / Python · :3002│
└──────────┬──────────┘   └────────────┬────────────┘
           │                           │
           ▼                           ▼
┌─────────────────────┐   ┌─────────────────────────┐
│   PostgreSQL 16      │   │        Qdrant            │
│       :5432          │   │        :6333             │
└─────────────────────┘   └─────────────────────────┘
```

| Service | Role | Stack |
|---------|------|-------|
| **Frontend** | Editor UI, collaboration, canvas, database views | SvelteKit 2, Svelte 5, TypeScript, Yjs |
| **Server** | Auth, CRUD, WebSocket relay, CRDT persistence | Rust, Axum, SQLx, yrs, jsonwebtoken |
| **AI Sidecar** | Embeddings, search, chat, agents | Python 3.11+, FastAPI, sentence-transformers, Qdrant |

## Features

### Editor
- Block-based editing (paragraphs, headings, lists, code, images, dividers)
- Slash command menu (`/heading`, `/code`, `/image`, etc.)
- Markdown shortcuts (auto-formatting for `#`, `-`, `**`, `_`)
- Drag-and-drop block reordering
- Wiki-style `[[page linking]]`
- Real-time collaborative editing via Yjs CRDTs
- Presence awareness (see who else is editing)
- Offline queue with sync-on-reconnect

### Databases
- Table, Kanban, Calendar, Gallery, and List views
- Custom property schema per database
- Row-level CRUD with typed properties

### Canvas
- Infinite canvas workspace with HTML5 Canvas rendering
- Shape tools (rectangles, ellipses, text nodes)
- Auto-routing connectors between shapes
- Yjs-synced canvas state

### AI (BYOK)
- **Semantic search** — vector similarity search over your workspace via Qdrant
- **RAG chat** — AI responses grounded in your actual content
- **Research agent** — multi-step retrieval for complex questions
- **Task extraction** — pattern-based + LLM-enhanced task detection from notes
- **Knowledge graph** — entity extraction, relationship inference, and interactive visualization
- **SSE streaming** — real-time streamed responses
- **Provider support** — OpenAI, Anthropic, Google Gemini, OpenRouter

## Getting Started

### Prerequisites

- Docker & Docker Compose
- For local dev: Rust 1.82+, Python 3.11+, Node.js 20+

### Docker Compose (quickest)

```bash
git clone https://github.com/Rogit-28/CloudNote-AI.git
cd CloudNote-AI

cp .env.example .env
# Edit .env — add your LLM API keys if you want AI features

docker compose up -d
# Open http://localhost:3000
```

### Local Development

```bash
# Start infrastructure only
make dev
# This starts PostgreSQL, Qdrant, and MinIO

# In separate terminals:

# 1. Server
cd server && cargo run

# 2. AI Sidecar
cd ai-sidecar
pip install -e ".[dev]"
python -m cloudnote_ai.main

# 3. Frontend
cd web
npm install
npm run dev
```

### Makefile Targets

```bash
make dev           # Start infra (Postgres, Qdrant, MinIO)
make build         # Build all services
make test          # Run all tests
make lint          # Lint all services
make docker-up     # Start everything via Docker
make docker-down   # Stop everything
make db-migrate    # Run database migrations
make db-reset      # Reset and re-migrate database
```

## Configuration

All config is via environment variables. See [`.env.example`](.env.example) for the full list.

Key variables:

```bash
DATABASE_URL=postgresql://cloudnote:cloudnote_dev@localhost:5432/cloudnote
JWT_SECRET=dev-jwt-secret-change-in-production
AI_SIDECAR_URL=http://localhost:3002
CLOUDNOTE_QDRANT_URL=http://localhost:6333

# LLM providers (set whichever you use)
CLOUDNOTE_OPENAI_API_KEY=sk-...
CLOUDNOTE_ANTHROPIC_API_KEY=sk-ant-...
CLOUDNOTE_GOOGLE_API_KEY=AIza...
CLOUDNOTE_OPENROUTER_API_KEY=sk-or-...

# Defaults
CLOUDNOTE_DEFAULT_LLM_PROVIDER=openai
CLOUDNOTE_DEFAULT_LLM_MODEL=gpt-4o-mini
```

## API Reference

### Server — `:3001`

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/api/v1` | API info |
| `GET/POST` | `/api/v1/workspaces` | Workspace CRUD |
| `GET/POST` | `/api/v1/documents` | Document CRUD |
| `POST` | `/api/v1/ai/chat/completions` | Chat (proxied to sidecar) |
| `GET` | `/api/v1/ai/providers` | List configured LLM providers |

### AI Sidecar — `:3002`

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/api/v1/embeddings` | Generate embeddings |
| `POST` | `/api/v1/search` | Semantic search |
| `POST` | `/api/v1/chat/completions` | Chat completion (SSE) |
| `POST` | `/api/v1/index` | Index page blocks |
| `POST` | `/api/v1/agents/research` | Research agent |
| `POST` | `/api/v1/agents/tasks` | Task extraction |
| `POST` | `/api/v1/agents/graph/build` | Build knowledge graph |
| `POST` | `/api/v1/agents/graph/query` | Query knowledge graph |
| `GET` | `/api/v1/providers` | List LLM providers |
| `GET` | `/api/v1/usage` | Usage statistics |

## Project Structure

```
CloudNote-AI/
├── server/                  # Rust API server
│   ├── src/
│   │   ├── auth/            # JWT, OAuth2, middleware
│   │   ├── db/              # Models, queries, migrations
│   │   ├── handlers/        # Route handlers
│   │   └── ws/              # WebSocket + CRDT sync
│   ├── migrations/          # SQL migrations
│   └── tests/               # Integration tests
├── ai-sidecar/              # Python AI service
│   ├── src/cloudnote_ai/
│   │   ├── agents/          # Research, tasks, entities, graph
│   │   ├── llm/             # Provider abstraction (OpenAI, Anthropic, etc.)
│   │   ├── routes/          # FastAPI endpoints
│   │   └── services/        # Embeddings, indexing, RAG, search
│   └── tests/
├── web/                     # SvelteKit frontend
│   └── src/
│       ├── lib/components/  # Editor, canvas, database views, AI panel
│       └── routes/          # Pages (editor, canvas, graph, settings)
├── docker-compose.yml
├── Makefile
└── .env.example
```

## Testing

```bash
# All tests
make test

# Individual services
cd server && cargo test
cd ai-sidecar && pytest tests/ -v
cd web && npx svelte-check --threshold warning

# Linting
make lint
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | SvelteKit 2, Svelte 5, TypeScript, Vite 6 |
| Real-time | Yjs, y-websocket, yrs (Rust port) |
| Server | Rust, Axum 0.8, SQLx, tokio |
| AI | Python 3.11+, FastAPI, sentence-transformers |
| Database | PostgreSQL 16 |
| Vector DB | Qdrant |
| Object Storage | MinIO (S3-compatible) |
| Auth | JWT + OAuth2 (Google, GitHub) |
| LLM | OpenAI, Anthropic, Google Gemini, OpenRouter |

## License

[AGPL-3.0-or-later](LICENSE)

# CloudNote AI

**Open-source collaborative knowledge base with AI capabilities.**

CloudNote AI is a self-hosted, Notion-like workspace that combines real-time collaboration with AI-powered features including semantic search, research agents, task extraction, and knowledge graph visualization.

## Architecture

```
                    ┌─────────────┐
                    │   Frontend   │
                    │  (SvelteKit) │
                    │  Port 3000   │
                    └──────┬───────┘
                           │
              ┌────────────┼────────────┐
              │                         │
     ┌────────▼────────┐    ┌──────────▼──────────┐
     │   Rust Server    │    │   AI Sidecar         │
     │   (Axum)         │    │   (FastAPI/Python)    │
     │   Port 3001      │    │   Port 3002           │
     └────────┬─────────┘    └──────────┬────────────┘
              │                         │
     ┌────────▼────────┐    ┌──────────▼──────────┐
     │   PostgreSQL     │    │   Qdrant             │
     │   Port 5432      │    │   Port 6333           │
     └─────────────────┘    └──────────────────────┘
```

## Features

### Core
- **Block-based editor** — Paragraphs, headings, lists, code blocks, images, dividers
- **Real-time collaboration** — WebSocket-based CRDT sync via Yjs
- **Workspaces & pages** — Hierarchical organization with wiki-style linking
- **Slash commands** — Quick block insertion (`/heading`, `/code`, `/image`)
- **Drag and drop** — Reorder blocks visually
- **Markdown shortcuts** — Auto-formatting for headings, lists, bold, italic

### Databases
- **Table view** — Spreadsheet-like data management
- **Kanban board** — Card-based workflow visualization
- **Calendar view** — Date-based data visualization
- **Gallery view** — Visual grid of entries
- **List view** — Compact data display

### Canvas
- **Infinite canvas** — Freeform visual workspace
- **Shape tools** — Rectangles, ellipses, text nodes
- **Connectors** — Auto-routing lines between nodes
- **Toolbar** — Drawing and selection tools

### AI (BYOK)
- **Semantic search** — Find content by meaning, not just keywords
- **RAG chat** — AI assistant grounded in your workspace content
- **Research agent** — Multi-step retrieval for complex questions
- **Task extraction** — Pattern + LLM-based task detection
- **Knowledge graph** — Entity extraction and visualization
- **Streaming responses** — Real-time SSE for chat completions
- **BYOK providers** — OpenAI, Anthropic, Google Gemini, OpenRouter

## Quick Start

### Prerequisites
- Docker & Docker Compose
- (Optional) Rust 1.82+, Python 3.11+, Node.js 20+

### Using Docker Compose

```bash
# Clone the repository
git clone https://github.com/yourusername/cloudnote-ai.git
cd cloudnote-ai

# Copy environment file
cp .env.example .env
# Edit .env to add your LLM API keys

# Start all services
docker compose up -d

# Open in browser
open http://localhost:3000
```

### Local Development

```bash
# Start infrastructure
docker compose up -d postgres qdrant minio

# Server (Rust)
cd server
cargo run

# AI Sidecar (Python)
cd ai-sidecar
pip install -e ".[dev]"
python -m cloudnote_ai.main

# Frontend (SvelteKit)
cd web
npm install
npm run dev
```

## API Endpoints

### Server (Port 3001)
| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/api/v1` | API info |
| GET/POST | `/api/v1/workspaces` | Workspace CRUD |
| GET/POST | `/api/v1/documents` | Document CRUD |
| POST | `/api/v1/ai/chat/completions` | Chat (proxy to sidecar) |
| GET | `/api/v1/ai/providers` | List LLM providers |

### AI Sidecar (Port 3002)
| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/api/v1/embeddings` | Generate embeddings |
| POST | `/api/v1/search` | Semantic search |
| POST | `/api/v1/chat/completions` | Chat completion (+ SSE streaming) |
| POST | `/api/v1/index` | Index page blocks |
| POST | `/api/v1/agents/research` | Research agent |
| POST | `/api/v1/agents/tasks` | Task extraction |
| POST | `/api/v1/agents/graph/build` | Build knowledge graph |
| POST | `/api/v1/agents/graph/query` | Query knowledge graph |
| GET | `/api/v1/providers` | List LLM providers |
| GET | `/api/v1/usage` | Usage statistics |

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | SvelteKit 2, Svelte 5, TypeScript |
| Editor | Custom block editor with Yjs CRDT |
| Server | Rust, Axum 0.8, SQLx, tokio |
| AI Sidecar | Python 3.11+, FastAPI, sentence-transformers |
| Database | PostgreSQL 16 |
| Vector DB | Qdrant |
| Object Storage | MinIO (S3-compatible) |
| LLM Providers | OpenAI, Anthropic, Google Gemini, OpenRouter |

## Configuration

All configuration is via environment variables. See `.env.example` for the full list.

### LLM Provider Keys
```bash
CLOUDNOTE_OPENAI_API_KEY=sk-...
CLOUDNOTE_ANTHROPIC_API_KEY=sk-ant-...
CLOUDNOTE_GOOGLE_API_KEY=AIza...
CLOUDNOTE_OPENROUTER_API_KEY=sk-or-...
```

## Testing

```bash
# Rust tests
cd server && cargo test

# Python tests
cd ai-sidecar && pytest

# Frontend
cd web && npm test
```

## License

AGPL-3.0-or-later — See [LICENSE](LICENSE) for details.

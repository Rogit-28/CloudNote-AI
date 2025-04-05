# CloudNote AI - Product Requirements Document

## Document Control

| Version | Date | Author |
|---------|------|--------|
| 2.0 | 2025-12-26 | - |

---

## 1. Executive Summary

CloudNote AI is an open-source, self-hosted collaborative knowledge base with an integrated AI context layer. It combines real-time multi-user collaboration, a block-based editor, infinite canvas, and Notion-style databases with local-first AI capabilities including semantic search, task extraction, and knowledge graph inference.

**Core Differentiators**:
- **Truly FOSS**: MIT/Apache licensed, no proprietary components
- **Self-hosted**: Users own their data, run on their infrastructure
- **AI-native**: Local LLM support + BYOK cloud providers, not an afterthought
- **Real-time collaboration**: Google Docs/Figma-style multi-user editing via CRDTs

---

## 2. Problem Statement

### Current Market Gaps

| Problem | Existing Solutions | Gap |
|---------|-------------------|-----|
| Notion/AFFiNE AI is paywalled | $10+/month subscriptions | No FOSS alternative with equivalent AI |
| Privacy concerns | Cloud-only AI processing | No local inference option |
| Vendor lock-in | Proprietary formats, no self-host | Data portability, sovereignty |
| No semantic layer | Basic keyword search | AI-inferred relationships missing |

### Target Users

| Segment | Pain Point | Value Proposition |
|---------|-----------|-------------------|
| Privacy-conscious teams | Cannot use cloud AI for sensitive data | Fully local inference, self-hosted |
| Open-source advocates | Want Notion-like UX without proprietary lock-in | Full FOSS stack |
| Researchers/academics | Need semantic connections across notes | AI knowledge graph |
| Small teams | Can't afford per-seat SaaS pricing | Self-host, no recurring costs |
| Power users (BYOK) | Want best models for specific tasks | Per-feature provider routing |

---

## 3. Technical Architecture

### 3.1 System Overview

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│                              CloudNote AI                                         │
├──────────────────────────────────────────────────────────────────────────────────┤
│                                                                                   │
│   ┌─────────────────────────────────────────────────────────────────────────┐    │
│   │                        Browser Client                                    │    │
│   │  ┌────────────────┐  ┌────────────────┐  ┌────────────────────────────┐ │    │
│   │  │   Svelte UI    │  │  Yjs (CRDT)    │  │   Canvas Engine            │ │    │
│   │  │  - Editor      │  │  - Sync state  │  │  - WebGL/Canvas2D          │ │    │
│   │  │  - Databases   │  │  - Offline     │  │  - Pan/zoom/draw           │ │    │
│   │  │  - AI Panel    │  │  - Merge       │  │  - Spatial blocks          │ │    │
│   │  └────────────────┘  └────────────────┘  └────────────────────────────┘ │    │
│   └───────────────────────────────┬─────────────────────────────────────────┘    │
│                                   │                                               │
│                    WebSocket (y-websocket protocol)                               │
│                                   │                                               │
│   ┌───────────────────────────────▼─────────────────────────────────────────┐    │
│   │                      Core Server (Rust)                                  │    │
│   │  ┌────────────────┐  ┌────────────────┐  ┌────────────────────────────┐ │    │
│   │  │  Axum          │  │  yrs           │  │   Auth                     │ │    │
│   │  │  - HTTP API    │  │  - CRDT engine │  │  - OAuth (Google/GitHub)   │ │    │
│   │  │  - WebSocket   │  │  - Doc sync    │  │  - Sessions                │ │    │
│   │  │  - Routing     │  │  - Persistence │  │  - Workspace permissions   │ │    │
│   │  └────────────────┘  └────────────────┘  └────────────────────────────┘ │    │
│   │  ┌────────────────┐  ┌────────────────┐  ┌────────────────────────────┐ │    │
│   │  │  SQLx          │  │  S3 Client     │  │   AI Gateway               │ │    │
│   │  │  - Postgres    │  │  - Blob store  │  │  - Route to AI sidecar     │ │    │
│   │  │  - Migrations  │  │  - Attachments │  │  - Stream responses        │ │    │
│   │  └────────────────┘  └────────────────┘  └────────────────────────────┘ │    │
│   └───────────────────────────────┬─────────────────────────────────────────┘    │
│                                   │                                               │
│                            HTTP (internal)                                        │
│                                   │                                               │
│   ┌───────────────────────────────▼─────────────────────────────────────────┐    │
│   │                      AI Sidecar (Python)                                 │    │
│   │  ┌────────────────┐  ┌────────────────┐  ┌────────────────────────────┐ │    │
│   │  │  FastAPI       │  │  LLM Runtime   │  │   Embeddings               │ │    │
│   │  │  - REST API    │  │  - llama.cpp   │  │  - sentence-transformers   │ │    │
│   │  │  - SSE stream  │  │  - BYOK route  │  │  - all-MiniLM-L6-v2        │ │    │
│   │  └────────────────┘  └────────────────┘  └────────────────────────────┘ │    │
│   │  ┌────────────────┐  ┌────────────────┐  ┌────────────────────────────┐ │    │
│   │  │  Qdrant        │  │  Agents        │  │   Provider Abstraction     │ │    │
│   │  │  - Vectors     │  │  - Research    │  │  - Local (llama.cpp)       │ │    │
│   │  │  - Payloads    │  │  - Tasks       │  │  - OpenAI / Anthropic      │ │    │
│   │  │  - Search      │  │  - Graph       │  │  - Google / OpenRouter     │ │    │
│   │  └────────────────┘  └────────────────┘  └────────────────────────────┘ │    │
│   └─────────────────────────────────────────────────────────────────────────┘    │
│                                                                                   │
├──────────────────────────────────────────────────────────────────────────────────┤
│                              Data Stores                                          │
│   ┌────────────────┐  ┌────────────────┐  ┌────────────────────────────────┐     │
│   │  PostgreSQL    │  │  Qdrant        │  │   S3 / Minio                   │     │
│   │  - Users       │  │  - Embeddings  │  │  - Attachments                 │     │
│   │  - Workspaces  │  │  - Entities    │  │  - Images                      │     │
│   │  - Metadata    │  │  - Similarity  │  │  - Exports                     │     │
│   └────────────────┘  └────────────────┘  └────────────────────────────────┘     │
└──────────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Technology Stack

| Layer | Technology | Rationale |
|-------|------------|-----------|
| **Frontend** | Svelte + TypeScript | Fast, minimal bundle, great DX |
| **Client CRDT** | Yjs | Battle-tested, large ecosystem, y-websocket protocol |
| **Canvas** | WebGL + Canvas2D | Performance for infinite canvas with many objects |
| **Core Server** | Rust + Axum | Performance, safety, excellent async (tokio) |
| **Server CRDT** | yrs | Rust port of Yjs, wire-compatible |
| **Database** | PostgreSQL + SQLx | Reliable, async Rust driver |
| **Vector Store** | Qdrant | Rust-native, embedded mode available |
| **Blob Storage** | S3-compatible (Minio) | Standard API, self-hostable |
| **AI Runtime** | Python + FastAPI | Best ML ecosystem (llama-cpp-python, transformers) |
| **Local LLM** | llama.cpp | Optimized for consumer hardware |
| **Embeddings** | sentence-transformers | CPU-friendly, consistent quality |

### 3.3 Component Specifications

#### 3.3.1 Core Server (Rust)

**Responsibilities**:
- WebSocket connection management for real-time sync
- Yjs document persistence and loading
- REST API for metadata, auth, workspace management
- OAuth flow handling
- Proxy/gateway to AI sidecar

**Key Crates**:
```toml
[dependencies]
axum = "0.7"
tokio = { version = "1", features = ["full"] }
yrs = "0.18"                    # Yjs Rust port
sqlx = { version = "0.7", features = ["postgres", "runtime-tokio"] }
aws-sdk-s3 = "1.0"
serde = { version = "1", features = ["derive"] }
serde_json = "1"
jsonwebtoken = "9"
oauth2 = "4"
tower = "0.4"
tower-http = { version = "0.5", features = ["cors", "trace"] }
tracing = "0.1"
```

**API Endpoints**:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/ws/sync/{doc_id}` | WS | Yjs document sync |
| `/api/auth/oauth/{provider}` | GET | OAuth redirect |
| `/api/auth/callback/{provider}` | GET | OAuth callback |
| `/api/auth/me` | GET | Current user |
| `/api/workspaces` | GET/POST | List/create workspaces |
| `/api/workspaces/{id}` | GET/PUT/DELETE | Workspace CRUD |
| `/api/workspaces/{id}/pages` | GET/POST | Pages in workspace |
| `/api/pages/{id}` | GET/PUT/DELETE | Page metadata |
| `/api/ai/*` | * | Proxy to AI sidecar |

#### 3.3.2 Real-time Sync (CRDT)

**Protocol**: y-websocket compatible

**Flow**:
```
Client A                    Server                      Client B
   │                          │                            │
   ├─── WS Connect ──────────►│                            │
   │                          │◄─── WS Connect ────────────┤
   │                          │                            │
   ├─── Sync Step 1 ─────────►│                            │
   │◄── Sync Step 1 ──────────┤                            │
   │                          ├─── Sync Step 1 ───────────►│
   │                          │◄── Sync Step 1 ────────────┤
   │                          │                            │
   │  [Edit: insert "hello"]  │                            │
   ├─── Update ──────────────►│                            │
   │                          ├─── Broadcast ─────────────►│
   │                          │                            │
   │                          │    [Edit: insert "world"]  │
   │                          │◄── Update ─────────────────┤
   │◄── Broadcast ────────────┤                            │
   │                          │                            │
```

**Persistence Strategy**:
- Store Yjs document state as binary blob in Postgres
- Periodic snapshots (every N updates or T seconds)
- Incremental updates stored in append-only log
- Compaction on document close or scheduled

**Schema**:
```sql
CREATE TABLE yjs_documents (
    id UUID PRIMARY KEY,
    workspace_id UUID NOT NULL REFERENCES workspaces(id),
    state_vector BYTEA,          -- Yjs state vector for sync
    snapshot BYTEA,              -- Full document snapshot
    snapshot_version BIGINT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE yjs_updates (
    id BIGSERIAL PRIMARY KEY,
    document_id UUID NOT NULL REFERENCES yjs_documents(id),
    update_data BYTEA NOT NULL,  -- Incremental Yjs update
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_yjs_updates_doc ON yjs_updates(document_id, id);
```

#### 3.3.3 Block-Based Editor

**Block Types**:

| Type | Description | Properties |
|------|-------------|------------|
| `paragraph` | Rich text | `content: Delta` |
| `heading` | H1-H6 | `content: Delta, level: 1-6` |
| `list` | Bulleted/numbered/todo | `content: Delta, listType, checked?` |
| `code` | Code block | `content: string, language` |
| `quote` | Blockquote | `content: Delta` |
| `divider` | Horizontal rule | - |
| `image` | Image embed | `url, caption, width` |
| `embed` | External embed | `url, type` |
| `database` | Notion-style DB | `schema, views[]` |
| `database_row` | Row reference | `databaseId, rowId` |
| `canvas_embed` | Canvas in doc | `canvasId` |

**Yjs Document Structure**:
```typescript
// Simplified Yjs schema
interface YjsDocument {
  blocks: Y.Map<Block>;          // Block ID → Block data
  blockOrder: Y.Array<string>;   // Ordered block IDs (for pages)
  meta: Y.Map<any>;              // Title, icon, cover, etc.
}

interface Block {
  id: string;
  type: BlockType;
  parentId: string | null;
  children: Y.Array<string>;     // Child block IDs
  content: Y.Text | Y.Map<any>;  // Type-specific content
  properties: Y.Map<any>;        // Type-specific properties
}
```

#### 3.3.4 Infinite Canvas

**Data Model**:
```typescript
interface CanvasDocument {
  objects: Y.Map<CanvasObject>;   // Object ID → Object data
  viewport: Y.Map<any>;           // Shared viewport state (optional)
}

interface CanvasObject {
  id: string;
  type: 'block' | 'shape' | 'connector' | 'frame' | 'sticky' | 'freehand';
  position: { x: number; y: number };
  size: { width: number; height: number };
  rotation: number;
  zIndex: number;
  data: BlockData | ShapeData | ConnectorData | FreehandData;
}

interface ShapeData {
  shapeType: 'rectangle' | 'ellipse' | 'triangle' | 'diamond';
  fill: string;
  stroke: string;
  strokeWidth: number;
}

interface ConnectorData {
  fromId: string;
  toId: string;
  fromAnchor: AnchorPoint;
  toAnchor: AnchorPoint;
  pathType: 'straight' | 'elbow' | 'curve';
  label?: string;
}

interface FreehandData {
  points: Array<{ x: number; y: number; pressure: number }>;
  stroke: string;
  strokeWidth: number;
}
```

**Rendering Pipeline**:
```
┌─────────────────────────────────────────────────────────────┐
│                    Canvas Rendering                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│   Yjs State                                                  │
│       │                                                      │
│       ▼                                                      │
│   ┌─────────────────┐                                       │
│   │ Object Index    │  Spatial index (R-tree) for culling   │
│   └────────┬────────┘                                       │
│            │                                                 │
│            ▼                                                 │
│   ┌─────────────────┐                                       │
│   │ Viewport Cull   │  Only render visible objects          │
│   └────────┬────────┘                                       │
│            │                                                 │
│            ▼                                                 │
│   ┌─────────────────┐  ┌─────────────────┐                  │
│   │ WebGL Layer     │  │ DOM Layer       │                  │
│   │ - Shapes        │  │ - Block editors │                  │
│   │ - Connectors    │  │ - Rich text     │                  │
│   │ - Freehand      │  │ - Inputs        │                  │
│   └─────────────────┘  └─────────────────┘                  │
│            │                    │                            │
│            └────────┬───────────┘                            │
│                     ▼                                        │
│            ┌─────────────────┐                              │
│            │ Composite View  │                              │
│            └─────────────────┘                              │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

**Features**:
- Pan: Click-drag or two-finger scroll
- Zoom: Scroll wheel or pinch, 10%-400% range
- Selection: Click, shift-click, drag-select
- Multi-select operations: Move, resize, delete, group
- Frames: Group objects visually (like Figma frames)
- Minimap: Overview navigation

#### 3.3.5 Notion-Style Databases

**Schema**:
```typescript
interface Database {
  id: string;
  name: string;
  schema: DatabaseSchema;
  views: DatabaseView[];
}

interface DatabaseSchema {
  properties: Record<string, PropertyDefinition>;
}

interface PropertyDefinition {
  id: string;
  name: string;
  type: PropertyType;
  config: PropertyConfig;  // Type-specific config
}

type PropertyType = 
  | 'title'
  | 'text'
  | 'number'
  | 'select'
  | 'multi_select'
  | 'date'
  | 'person'
  | 'checkbox'
  | 'url'
  | 'email'
  | 'phone'
  | 'formula'
  | 'relation'
  | 'rollup';

interface DatabaseView {
  id: string;
  name: string;
  type: 'table' | 'kanban' | 'calendar' | 'gallery' | 'list';
  filter: FilterGroup;
  sort: SortRule[];
  groupBy?: string;          // Property ID
  visibleProperties: string[];
  propertyWidths?: Record<string, number>;  // For table view
}

interface DatabaseRow {
  id: string;
  databaseId: string;
  properties: Record<string, PropertyValue>;
  content: string;  // Yjs document ID for row's page content
}
```

**Views**:

| View | Description | Key Features |
|------|-------------|--------------|
| Table | Spreadsheet-like | Resize columns, inline edit, sort/filter |
| Kanban | Card columns | Drag between columns, collapse, WIP limits |
| Calendar | Date-based | Month/week/day, drag to reschedule |
| Gallery | Visual cards | Card covers, preview |
| List | Simple list | Compact, quick scan |

#### 3.3.6 AI Sidecar (Python)

**Responsibilities**:
- LLM inference (local + BYOK)
- Embedding generation
- Vector storage and search (Qdrant)
- Agent orchestration

**API Endpoints**:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/api/v1/embed` | POST | Generate embeddings |
| `/api/v1/index` | POST | Index content to Qdrant |
| `/api/v1/search` | POST | Semantic search |
| `/api/v1/chat` | POST | Chat completion |
| `/api/v1/chat/stream` | POST | Streaming chat (SSE) |
| `/api/v1/agents/research` | POST | Research agent |
| `/api/v1/agents/tasks` | POST | Task extraction agent |
| `/api/v1/agents/graph` | POST | Knowledge graph agent |
| `/api/v1/providers` | GET | List configured providers |
| `/api/v1/usage` | GET | Usage statistics |

**Project Structure**:
```
ai-sidecar/
├── pyproject.toml
├── src/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app
│   ├── config.py               # Configuration
│   ├── providers/
│   │   ├── __init__.py
│   │   ├── base.py             # Abstract provider
│   │   ├── local.py            # llama.cpp provider
│   │   ├── openai.py           # OpenAI provider
│   │   ├── anthropic.py        # Anthropic provider
│   │   ├── google.py           # Google provider
│   │   └── openrouter.py       # OpenRouter provider
│   ├── embeddings/
│   │   ├── __init__.py
│   │   └── encoder.py          # sentence-transformers
│   ├── vectorstore/
│   │   ├── __init__.py
│   │   └── qdrant.py           # Qdrant client
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── research.py         # Research agent
│   │   ├── tasks.py            # Task extraction agent
│   │   └── graph.py            # Knowledge graph agent
│   └── utils/
│       ├── __init__.py
│       ├── tokenizer.py        # Token counting
│       └── pricing.py          # Cost estimation
```

---

## 4. Feature Specifications

### 4.1 Real-Time Collaboration

**Capabilities**:
- Multi-cursor presence (see other users' cursors)
- Live typing indicators
- Conflict-free concurrent editing
- Offline support with automatic sync on reconnect
- User presence list (who's viewing this page)

**Presence Data**:
```typescript
interface UserPresence {
  userId: string;
  name: string;
  avatar: string;
  color: string;           // Assigned cursor color
  cursor?: {
    blockId: string;
    offset: number;
  };
  selection?: {
    anchor: { blockId: string; offset: number };
    focus: { blockId: string; offset: number };
  };
  lastSeen: number;        // Timestamp
}
```

**Awareness Protocol**:
- Uses Yjs awareness API
- Broadcasts cursor/selection on change (debounced)
- Expires presence after 30s of inactivity
- Color assigned per-user per-workspace (consistent)

### 4.2 Research Agent

**Purpose**: Semantic search and synthesis across workspace knowledge.

**Capabilities**:
- Natural language queries against all indexed content
- Multi-document synthesis
- Source citations with links to originating blocks
- Conversation context for follow-ups

**Interface**:
- Sidebar panel (persistent chat)
- Slash command `/research <query>`
- Keyboard shortcut: `Ctrl/Cmd + Shift + R`

**Flow**:
```
User Query
    │
    ▼
┌─────────────────┐
│ Embed Query     │ (sentence-transformers, CPU)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Qdrant Search   │ (top-k=10, workspace filter)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Fetch Blocks    │ (full content from Yjs docs)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Build Prompt    │ (system + context + query)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ LLM Generate    │ (stream response)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Render w/ Cites │ (clickable source links)
└─────────────────┘
```

**Prompt Template**:
```
You are a research assistant with access to the user's knowledge base.

SOURCES:
---
[1] Page: "{title}" | Block: {block_id}
{content}
---
[2] Page: "{title}" | Block: {block_id}
{content}
---
... (up to 10 sources)

QUERY: {user_query}

Instructions:
- Answer based ONLY on the provided sources
- Cite sources using [1], [2], etc.
- If the answer is not in the sources, say "I couldn't find information about this in your notes."
- Be concise and direct
```

### 4.3 Task Extraction Agent

**Purpose**: Identify and aggregate action items across workspace.

**Capabilities**:
- Extract explicit tasks (checkboxes, TODO, FIXME, action verbs)
- Infer implicit tasks ("we should", "need to", "must")
- Extract deadlines (relative and absolute dates)
- Categorize by priority
- Deduplicate across pages

**Interface**:
- Slash command `/tasks` (current page) or `/tasks all` (workspace)
- Dedicated Tasks panel in sidebar
- Keyboard shortcut: `Ctrl/Cmd + Shift + T`

**Output Format**:
```typescript
interface ExtractedTask {
  id: string;
  content: string;
  priority: 'high' | 'medium' | 'low' | 'inferred';
  deadline?: string;
  source: {
    pageId: string;
    pageTitle: string;
    blockId: string;
  };
  isExplicit: boolean;  // true if from checkbox/TODO, false if inferred
}
```

**Two-Pass Approach**:
1. **Pattern Matching** (fast, local):
   - Regex for `- [ ]`, `TODO:`, `FIXME:`, `ACTION:`
   - Returns explicit tasks immediately

2. **LLM Inference** (slower, more thorough):
   - Analyzes text for implicit tasks
   - Extracts deadlines with NLP
   - Assigns priority based on context

### 4.4 Knowledge Graph Agent

**Purpose**: Discover and visualize semantic relationships beyond explicit links.

**Capabilities**:
1. **Entity Extraction**: People, organizations, concepts, technologies
2. **Relationship Inference**: Semantic similarity, co-occurrence
3. **Gap Detection**: Topics referenced but not documented
4. **Visual Graph**: Interactive node-edge visualization

**Interface**:
- Graph view toggle in workspace
- Slash command `/graph <topic>` (focused subgraph)
- "Related pages" suggestions in sidebar

**Entity Extraction** (on index):
```typescript
interface ExtractedEntity {
  text: string;
  type: 'person' | 'organization' | 'concept' | 'technology' | 'date' | 'location';
  confidence: number;
  sourceBlockId: string;
}
```

**Edge Types**:

| Type | Source | Weight Calculation |
|------|--------|-------------------|
| `explicit_link` | User-created `[[links]]` | 1.0 (always shown) |
| `semantic_similar` | Embedding cosine similarity | similarity score (threshold > 0.75) |
| `entity_cooccur` | Shared extracted entities | count / max_count |
| `temporal` | Date proximity | 1 / days_apart (capped) |

**Graph Data Structure**:
```typescript
interface KnowledgeGraph {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

interface GraphNode {
  id: string;
  type: 'page' | 'entity';
  label: string;
  metadata: {
    pageId?: string;
    entityType?: string;
    blockCount?: number;
  };
}

interface GraphEdge {
  id: string;
  source: string;
  target: string;
  type: 'explicit_link' | 'semantic_similar' | 'entity_cooccur' | 'temporal';
  weight: number;
  aiInferred: boolean;
}
```

### 4.5 BYOK (Bring Your Own Key)

**Supported Providers**:

| Provider | Models | Auth |
|----------|--------|------|
| Local (llama.cpp) | Mistral 7B, Llama 3 8B, Phi-3, Qwen 2.5 | None |
| OpenAI | GPT-4o, GPT-4o-mini, GPT-4-turbo | API Key |
| Anthropic | Claude 3.5 Sonnet, Claude 3 Opus/Haiku | API Key |
| Google | Gemini 1.5 Pro, Gemini 1.5 Flash | API Key |
| OpenRouter | 100+ models | API Key |

**Per-Feature Provider Assignment**:
```yaml
ai:
  features:
    research:
      provider: "anthropic"
      model: "claude-3-5-sonnet-20241022"
    tasks:
      provider: "local"
      model: "mistral-7b"
    graph:
      provider: "local"
      model: "mistral-7b"
```

**Cost Tracking**:
- Pre-query cost estimation
- Usage log per provider/model/feature
- Monthly budget limits with alerts
- Dashboard showing spend breakdown

### 4.6 Local LLM Support

**Hardware Tiers**:

| Tier | VRAM | RAM | Model | Performance |
|------|------|-----|-------|-------------|
| 1 | < 6GB | 8GB+ | Phi-3 Mini 3.8B Q4 | ~15 tok/s |
| 2 | 6-8GB | 16GB+ | Mistral 7B Q4_K_M | ~20 tok/s |
| 3 | 8-12GB | 24GB+ | Llama 3 8B Q5_K_M | ~25 tok/s |
| 4 | 12GB+ | 32GB+ | Llama 3 8B Q8_0 | ~30 tok/s |

**Auto-Detection**:
- Probe VRAM/RAM on startup
- Select appropriate tier
- Download model if missing
- Fallback chain if load fails

---

## 5. Data Models

### 5.1 PostgreSQL Schema

```sql
-- Users
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255),
    avatar_url TEXT,
    oauth_provider VARCHAR(50),
    oauth_id VARCHAR(255),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE UNIQUE INDEX idx_users_oauth ON users(oauth_provider, oauth_id);

-- Workspaces
CREATE TABLE workspaces (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    icon VARCHAR(50),
    owner_id UUID NOT NULL REFERENCES users(id),
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Workspace Members
CREATE TABLE workspace_members (
    workspace_id UUID REFERENCES workspaces(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    role VARCHAR(50) NOT NULL DEFAULT 'member',  -- owner, admin, member, viewer
    joined_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (workspace_id, user_id)
);

-- Pages
CREATE TABLE pages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    parent_id UUID REFERENCES pages(id) ON DELETE CASCADE,
    title VARCHAR(500),
    icon VARCHAR(50),
    cover_url TEXT,
    is_canvas BOOLEAN DEFAULT FALSE,
    yjs_document_id UUID REFERENCES yjs_documents(id),
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    deleted_at TIMESTAMPTZ  -- Soft delete
);

CREATE INDEX idx_pages_workspace ON pages(workspace_id) WHERE deleted_at IS NULL;
CREATE INDEX idx_pages_parent ON pages(parent_id) WHERE deleted_at IS NULL;

-- Databases (Notion-style)
CREATE TABLE databases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    page_id UUID UNIQUE REFERENCES pages(id) ON DELETE CASCADE,
    schema JSONB NOT NULL DEFAULT '{"properties": {}}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Database Views
CREATE TABLE database_views (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    database_id UUID NOT NULL REFERENCES databases(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    type VARCHAR(50) NOT NULL,  -- table, kanban, calendar, gallery, list
    config JSONB NOT NULL DEFAULT '{}',  -- filter, sort, groupBy, etc.
    position INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Database Rows
CREATE TABLE database_rows (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    database_id UUID NOT NULL REFERENCES databases(id) ON DELETE CASCADE,
    properties JSONB NOT NULL DEFAULT '{}',
    content_page_id UUID REFERENCES pages(id),  -- Row can have a page
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_database_rows_db ON database_rows(database_id);

-- Yjs Documents (see 3.3.2)
CREATE TABLE yjs_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id UUID NOT NULL REFERENCES workspaces(id),
    state_vector BYTEA,
    snapshot BYTEA,
    snapshot_version BIGINT DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE yjs_updates (
    id BIGSERIAL PRIMARY KEY,
    document_id UUID NOT NULL REFERENCES yjs_documents(id) ON DELETE CASCADE,
    update_data BYTEA NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_yjs_updates_doc ON yjs_updates(document_id, id);

-- AI Usage Tracking
CREATE TABLE ai_usage (
    id BIGSERIAL PRIMARY KEY,
    workspace_id UUID NOT NULL REFERENCES workspaces(id),
    user_id UUID NOT NULL REFERENCES users(id),
    provider VARCHAR(50) NOT NULL,
    model VARCHAR(100) NOT NULL,
    feature VARCHAR(50) NOT NULL,  -- research, tasks, graph
    input_tokens INTEGER NOT NULL,
    output_tokens INTEGER NOT NULL,
    cost_usd DECIMAL(10, 6),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_ai_usage_workspace_date ON ai_usage(workspace_id, created_at);
```

### 5.2 Qdrant Collections

```python
# Block embeddings collection
BLOCKS_COLLECTION = {
    "name": "blocks",
    "vectors": {
        "size": 384,  # all-MiniLM-L6-v2
        "distance": "Cosine"
    },
    "payload_schema": {
        "workspace_id": "keyword",
        "page_id": "keyword",
        "block_id": "keyword",
        "page_title": "text",
        "block_type": "keyword",
        "content": "text",
        "entities": "keyword[]",
        "created_at": "datetime",
        "updated_at": "datetime",
    }
}

# Entity index for knowledge graph
ENTITIES_COLLECTION = {
    "name": "entities",
    "vectors": {
        "size": 384,
        "distance": "Cosine"
    },
    "payload_schema": {
        "workspace_id": "keyword",
        "text": "keyword",
        "type": "keyword",  # person, org, concept, tech
        "source_blocks": "keyword[]",
        "source_pages": "keyword[]",
        "frequency": "integer",
    }
}
```

---

## 6. User Interface

### 6.1 Application Layout

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  ┌──────┐  CloudNote AI                          [Search]  [?]  [Avatar ▼] │
│  │ Logo │  Workspace Name ▼                                                 │
├──┴──────┴───────────────────────────────────────────────────────────────────┤
│ ┌─────────────────┐ ┌─────────────────────────────────────┐ ┌─────────────┐ │
│ │                 │ │                                     │ │             │ │
│ │   SIDEBAR       │ │          MAIN CONTENT               │ │  AI PANEL   │ │
│ │                 │ │                                     │ │  (toggle)   │ │
│ │  [+ New Page]   │ │  Page Title                         │ │             │ │
│ │                 │ │  ─────────────────────────          │ │  Research   │ │
│ │  ▼ Workspace    │ │                                     │ │  ─────────  │ │
│ │    ▼ Section    │ │  Block content here...              │ │             │ │
│ │      Page 1     │ │                                     │ │  [Ask AI]   │ │
│ │      Page 2     │ │  /slash commands                    │ │             │ │
│ │      Page 3     │ │                                     │ │  Recent:    │ │
│ │    ▶ Section 2  │ │  + Add block                        │ │  - Query 1  │ │
│ │                 │ │                                     │ │  - Query 2  │ │
│ │  ─────────────  │ │                                     │ │             │ │
│ │                 │ │                                     │ │  ─────────  │ │
│ │  [Settings]     │ │                                     │ │  Tasks (3)  │ │
│ │  [Trash]        │ │                                     │ │  Graph      │ │
│ │                 │ │                                     │ │             │ │
│ └─────────────────┘ └─────────────────────────────────────┘ └─────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 6.2 Canvas View

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  Canvas: Project Planning                    [50%] [-][+]  [Share]  [•••]  │
├─────────────────────────────────────────────────────────────────────────────┤
│ ┌─────────┐                                                                 │
│ │ Toolbar │  [Select] [Hand] [Text] [Sticky] [Shape ▼] [Draw] [Connect]    │
│ └─────────┘                                                                 │
│ ┌───────────────────────────────────────────────────────────────────────┐  │
│ │                                                                       │  │
│ │    ┌─────────────┐         ┌─────────────────────────────┐           │  │
│ │    │  Sticky     │         │      Frame: Sprint 1        │           │  │
│ │    │  Note       │────────►│  ┌─────────┐  ┌─────────┐   │           │  │
│ │    │             │         │  │ Task 1  │  │ Task 2  │   │           │  │
│ │    └─────────────┘         │  └─────────┘  └─────────┘   │           │  │
│ │                            │                              │           │  │
│ │         ┌──────────────────┴──────────────────┐          │           │  │
│ │         │                                     │          │           │  │
│ │         │      Embedded Page Block            │          │           │  │
│ │         │      - Rich text content            │          │           │  │
│ │         │      - Full editing                 │          │           │  │
│ │         │                                     │          │           │  │
│ │         └─────────────────────────────────────┘          │           │  │
│ │                                                           │           │  │
│ │    [User A cursor]                      [User B cursor]  │           │  │
│ │                                                                       │  │
│ └───────────────────────────────────────────────────────────────────────┘  │
│                                                           ┌─────────────┐  │
│                                                           │  Minimap    │  │
│                                                           └─────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 6.3 Database Views

**Table View**:
```
┌─────────────────────────────────────────────────────────────────────────────┐
│  Tasks Database                                    [+ New] [Filter] [Sort]  │
├─────────────────────────────────────────────────────────────────────────────┤
│  [Table] [Kanban] [Calendar]                                                │
├──────────────────┬────────────┬────────────┬──────────┬────────────────────┤
│  Name            │ Status     │ Priority   │ Due Date │ Assignee           │
├──────────────────┼────────────┼────────────┼──────────┼────────────────────┤
│  Build MVP       │ In Progress│ High       │ Jan 15   │ @alice             │
│  Write docs      │ Todo       │ Medium     │ Jan 20   │ @bob               │
│  Deploy v1       │ Todo       │ High       │ Jan 25   │ @alice             │
├──────────────────┴────────────┴────────────┴──────────┴────────────────────┤
│  + New row                                                                  │
└─────────────────────────────────────────────────────────────────────────────┘
```

**Kanban View**:
```
┌─────────────────────────────────────────────────────────────────────────────┐
│  Tasks Database                                    [+ New] [Filter] [Sort]  │
├─────────────────────────────────────────────────────────────────────────────┤
│  [Table] [Kanban] [Calendar]                    Group by: Status            │
├────────────────────┬────────────────────┬────────────────────┬──────────────┤
│  Todo (2)          │  In Progress (1)   │  Done (0)          │  + Add group │
├────────────────────┼────────────────────┼────────────────────┤              │
│  ┌──────────────┐  │  ┌──────────────┐  │                    │              │
│  │ Write docs   │  │  │ Build MVP    │  │                    │              │
│  │ Medium • Jan │  │  │ High • Jan 15│  │                    │              │
│  │ @bob         │  │  │ @alice       │  │                    │              │
│  └──────────────┘  │  └──────────────┘  │                    │              │
│  ┌──────────────┐  │                    │                    │              │
│  │ Deploy v1    │  │                    │                    │              │
│  │ High • Jan 25│  │                    │                    │              │
│  │ @alice       │  │                    │                    │              │
│  └──────────────┘  │                    │                    │              │
│  + New             │  + New             │  + New             │              │
└────────────────────┴────────────────────┴────────────────────┴──────────────┘
```

---

## 7. Development Phases

### Phase 1: Foundation
**Goal**: Basic infrastructure and single-user editing

| Task | Deliverable |
|------|-------------|
| Project setup | Monorepo structure, build tooling, CI |
| Rust server scaffold | Axum server, health endpoint, config |
| PostgreSQL setup | Schema migrations, SQLx integration |
| Svelte app scaffold | Routing, layout components, auth flow |
| OAuth integration | Google + GitHub login |
| Basic Yjs integration | Single-user doc editing, persistence |
| Block editor MVP | Paragraph, heading, list blocks |

**Exit Criteria**: Single user can log in, create pages, edit with basic blocks, data persists.

---

### Phase 2: Real-Time Collaboration
**Goal**: Multi-user sync with presence

| Task | Deliverable |
|------|-------------|
| WebSocket server | Axum WebSocket handling, connection management |
| yrs integration | Server-side CRDT, sync protocol |
| y-websocket compatibility | Protocol implementation matching y-websocket |
| Presence system | Cursor positions, user awareness |
| Conflict resolution | Verify CRDT merges work correctly |
| Offline support | Queue updates, sync on reconnect |

**Exit Criteria**: Two users can edit the same page simultaneously, see each other's cursors, edits merge correctly.

---

### Phase 3: Advanced Editor
**Goal**: Full block types and rich editing

| Task | Deliverable |
|------|-------------|
| All block types | Code, quote, divider, image, embed |
| Nested blocks | Indentation, toggle lists |
| Slash commands | `/` menu with block type selection |
| Drag and drop | Reorder blocks |
| Block actions | Delete, duplicate, turn into |
| Markdown shortcuts | `#`, `-`, `1.`, `>`, ``` |
| Link blocks | `[[page]]` references, backlinks |

**Exit Criteria**: Full rich-text editing experience comparable to Notion.

---

### Phase 4: Databases
**Goal**: Notion-style databases with views

| Task | Deliverable |
|------|-------------|
| Database schema | Property types, schema storage |
| Table view | Columns, inline editing, resize |
| Row pages | Each row can have content |
| Filtering | Property-based filters |
| Sorting | Multi-column sort |
| Kanban view | Drag between columns |
| Calendar view | Date property visualization |

**Exit Criteria**: User can create databases, switch views, filter/sort, drag cards in kanban.

---

### Phase 5: Infinite Canvas
**Goal**: Whiteboard with spatial layout

| Task | Deliverable |
|------|-------------|
| Canvas data model | Spatial Yjs structure |
| Canvas renderer | WebGL/Canvas2D, viewport |
| Pan and zoom | Smooth navigation |
| Object placement | Drag to position blocks |
| Shapes | Rectangle, ellipse, triangle |
| Connectors | Lines between objects |
| Freehand drawing | Pen tool with pressure |
| Sticky notes | Quick text objects |
| Frames | Grouping containers |
| Selection | Multi-select, transform |

**Exit Criteria**: Full FigJam-like canvas with real-time collaboration.

---

### Phase 6: AI Foundation
**Goal**: AI sidecar with embedding and search

| Task | Deliverable |
|------|-------------|
| AI sidecar setup | FastAPI scaffold, Docker config |
| Embedding pipeline | sentence-transformers integration |
| Qdrant integration | Collection setup, CRUD |
| Block indexing | Index on save (debounced) |
| Semantic search | Query endpoint with results |
| Rust ↔ Python bridge | HTTP client in Rust server |

**Exit Criteria**: Content is indexed, semantic search returns relevant blocks.

---

### Phase 7: Research Agent
**Goal**: RAG-powered Q&A

| Task | Deliverable |
|------|-------------|
| LLM provider abstraction | Base class, local provider |
| llama.cpp integration | Model loading, inference |
| RAG pipeline | Search → context → generate |
| Streaming responses | SSE from Python to browser |
| AI panel UI | Chat interface in sidebar |
| Citation rendering | Clickable source links |
| Slash command | `/research` integration |

**Exit Criteria**: User can ask questions, get answers with citations from their notes.

---

### Phase 8: Task Extraction Agent
**Goal**: Automated task discovery

| Task | Deliverable |
|------|-------------|
| Pattern matching | Regex for explicit tasks |
| LLM extraction | Implicit task inference |
| Deadline parsing | Date extraction |
| Priority inference | Context-based prioritization |
| Tasks panel UI | Aggregated view |
| Slash command | `/tasks` integration |

**Exit Criteria**: User can extract tasks from pages, see aggregated task list.

---

### Phase 9: Knowledge Graph
**Goal**: Semantic relationship visualization

| Task | Deliverable |
|------|-------------|
| Entity extraction | LLM-based NER |
| Entity storage | Qdrant entities collection |
| Similarity edges | Compute on index |
| Co-occurrence edges | Shared entity detection |
| Graph visualization | Interactive node-edge view |
| Graph filtering | Edge type toggles |
| Slash command | `/graph` integration |

**Exit Criteria**: User can view knowledge graph with AI-inferred connections.

---

### Phase 10: BYOK & Polish
**Goal**: Cloud providers and production readiness

| Task | Deliverable |
|------|-------------|
| OpenAI provider | API integration |
| Anthropic provider | API integration |
| Google provider | API integration |
| OpenRouter provider | API integration |
| Provider settings UI | API key management |
| Per-feature routing | Feature → provider config |
| Cost tracking | Usage logging, estimates |
| Budget limits | Alerts, enforcement |
| Hardware detection | Auto-tier selection |
| Model download UI | Progress, verification |
| Settings UI | All configuration |
| Error handling | Graceful degradation |
| Performance optimization | Profiling, improvements |

**Exit Criteria**: Production-ready MVP with full BYOK support.

---

## 8. Deployment

### 8.1 Self-Hosted Requirements

**Minimum**:
- 2 CPU cores
- 4 GB RAM (8 GB with local LLM)
- 20 GB storage
- PostgreSQL 14+
- (Optional) S3-compatible storage

**Recommended** (with local LLM):
- 4+ CPU cores
- 16 GB RAM
- 6+ GB VRAM GPU
- 50 GB storage
- PostgreSQL 14+
- S3-compatible storage (Minio)

### 8.2 Docker Compose (Nice-to-Have)

```yaml
version: '3.8'

services:
  server:
    build: ./server
    ports:
      - "8080:8080"
    environment:
      - DATABASE_URL=postgres://cloudnote:password@postgres:5432/cloudnote
      - AI_SIDECAR_URL=http://ai-sidecar:8000
      - S3_ENDPOINT=http://minio:9000
    depends_on:
      - postgres
      - ai-sidecar
      - minio

  ai-sidecar:
    build: ./ai-sidecar
    ports:
      - "8000:8000"
    environment:
      - QDRANT_URL=http://qdrant:6333
    volumes:
      - ./models:/app/models
    depends_on:
      - qdrant

  postgres:
    image: postgres:16
    environment:
      - POSTGRES_USER=cloudnote
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=cloudnote
    volumes:
      - postgres_data:/var/lib/postgresql/data

  qdrant:
    image: qdrant/qdrant:latest
    volumes:
      - qdrant_data:/qdrant/storage

  minio:
    image: minio/minio:latest
    command: server /data --console-address ":9001"
    environment:
      - MINIO_ROOT_USER=cloudnote
      - MINIO_ROOT_PASSWORD=password
    volumes:
      - minio_data:/data

volumes:
  postgres_data:
  qdrant_data:
  minio_data:
```

---

## 9. Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Sync latency (p95) | < 100ms | Instrumentation |
| Time to first AI response | < 3s (local), < 2s (cloud) | Instrumentation |
| Canvas render (1000 objects) | 60 FPS | Benchmark |
| Indexing throughput | > 50 blocks/second | Benchmark |
| Retrieval relevance | > 80% user satisfaction | Testing |
| Task extraction precision | > 90% | Validation set |
| Memory usage (server) | < 500 MB base | Profiling |
| Memory usage (with LLM) | < 8 GB | Profiling |
| Cold start time | < 5s | Benchmark |

---

## 10. Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| yrs/Yjs incompatibility | High | Test sync protocol thoroughly; pin versions |
| Canvas performance | Medium | Virtualization, WebGL, spatial indexing |
| LLM memory usage | Medium | Tier system, model offloading, quantization |
| OAuth token management | Low | Use established libraries, refresh handling |
| Qdrant scaling | Low | Start embedded, migrate to server if needed |

---

## 11. Out of Scope (MVP)

- Mobile applications
- End-to-end encryption
- Version history / time travel
- Comments / annotations
- Templates marketplace
- Public page sharing
- API for third-party integrations
- Knowledge-to-code agent (Phase 2)
- Import from Notion/other tools (Phase 2)

---

## 12. Appendix

### A. Comparison with Original PRD

| Feature | Original (AFFiNE fork) | New (Ground-up) |
|---------|----------------------|-----------------|
| Base | Fork of AFFiNE | New codebase |
| License | Mixed (EE issues) | MIT/Apache |
| Backend | AFFiNE + Python sidecar | Rust + Python sidecar |
| Frontend | AFFiNE's React | Svelte |
| CRDT | AFFiNE's Yjs usage | Yjs (client) + yrs (server) |
| Canvas | Modify AFFiNE's | Build new |
| Database views | Modify AFFiNE's | Build new |
| AI features | Same scope | Same scope (minus K2C for MVP) |
| Redistribution | Restricted | Fully FOSS |

### B. Technology Alternatives Considered

| Component | Chosen | Alternatives | Why Chosen |
|-----------|--------|--------------|------------|
| Server language | Rust | Go, Node | Performance, yrs compatibility |
| Frontend | Svelte | React, Vue | Lighter, faster, less boilerplate |
| CRDT | Yjs/yrs | Automerge | More mature, better docs |
| Vector DB | Qdrant | Milvus, Weaviate, pgvector | Rust-native, embedded mode |
| LLM runtime | llama.cpp | vLLM, Ollama | Best consumer hardware support |

### C. Glossary

| Term | Definition |
|------|------------|
| Block | Atomic unit of content (paragraph, heading, etc.) |
| BYOK | Bring Your Own Key - user-provided API keys |
| CRDT | Conflict-free Replicated Data Type |
| RAG | Retrieval-Augmented Generation |
| yrs | Rust port of Yjs CRDT library |
| Yjs | JavaScript CRDT library for real-time collaboration |
| SSE | Server-Sent Events for streaming |

---

## 13. References

- [Yjs Documentation](https://docs.yjs.dev/)
- [yrs (Rust Yjs)](https://github.com/y-crdt/y-crdt)
- [Axum Web Framework](https://github.com/tokio-rs/axum)
- [Qdrant Vector Database](https://qdrant.tech/documentation/)
- [llama.cpp](https://github.com/ggerganov/llama.cpp)
- [sentence-transformers](https://www.sbert.net/)

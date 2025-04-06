-- CloudNote AI — Initial Database Schema
-- Provides core tables for users, workspaces, pages, Yjs documents, databases, and AI usage.

-- =============================================================================
-- Users & Authentication
-- =============================================================================

CREATE TABLE users (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email         VARCHAR(255) UNIQUE NOT NULL,
    name          VARCHAR(255),
    avatar_url    TEXT,
    oauth_provider VARCHAR(50),
    oauth_id      VARCHAR(255),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE UNIQUE INDEX idx_users_oauth ON users(oauth_provider, oauth_id);

-- =============================================================================
-- Workspaces
-- =============================================================================

CREATE TABLE workspaces (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name       VARCHAR(255) NOT NULL,
    icon       VARCHAR(50),
    owner_id   UUID NOT NULL REFERENCES users(id),
    settings   JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE workspace_members (
    workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    user_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role         VARCHAR(50) NOT NULL DEFAULT 'member',
    joined_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (workspace_id, user_id)
);

-- =============================================================================
-- Yjs Documents (must be created before pages to satisfy FK)
-- =============================================================================

CREATE TABLE yjs_documents (
    id               UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id     UUID NOT NULL REFERENCES workspaces(id),
    state_vector     BYTEA,
    snapshot         BYTEA,
    snapshot_version BIGINT NOT NULL DEFAULT 0,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE yjs_updates (
    id          BIGSERIAL PRIMARY KEY,
    document_id UUID NOT NULL REFERENCES yjs_documents(id) ON DELETE CASCADE,
    update_data BYTEA NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_yjs_updates_doc ON yjs_updates(document_id, id);

-- =============================================================================
-- Pages
-- =============================================================================

CREATE TABLE pages (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    workspace_id    UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
    parent_id       UUID REFERENCES pages(id) ON DELETE CASCADE,
    title           VARCHAR(500),
    icon            VARCHAR(50),
    cover_url       TEXT,
    is_canvas       BOOLEAN NOT NULL DEFAULT FALSE,
    yjs_document_id UUID REFERENCES yjs_documents(id),
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ
);

CREATE INDEX idx_pages_workspace ON pages(workspace_id) WHERE deleted_at IS NULL;
CREATE INDEX idx_pages_parent ON pages(parent_id) WHERE deleted_at IS NULL;

-- =============================================================================
-- Databases (Notion-style)
-- =============================================================================

CREATE TABLE databases (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    page_id    UUID UNIQUE REFERENCES pages(id) ON DELETE CASCADE,
    schema     JSONB NOT NULL DEFAULT '{"properties": {}}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE database_views (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    database_id UUID NOT NULL REFERENCES databases(id) ON DELETE CASCADE,
    name        VARCHAR(255) NOT NULL,
    type        VARCHAR(50) NOT NULL,
    config      JSONB NOT NULL DEFAULT '{}',
    position    INTEGER NOT NULL DEFAULT 0,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE database_rows (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    database_id     UUID NOT NULL REFERENCES databases(id) ON DELETE CASCADE,
    properties      JSONB NOT NULL DEFAULT '{}',
    content_page_id UUID REFERENCES pages(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_database_rows_db ON database_rows(database_id);

-- =============================================================================
-- AI Usage Tracking
-- =============================================================================

CREATE TABLE ai_usage (
    id           BIGSERIAL PRIMARY KEY,
    workspace_id UUID NOT NULL REFERENCES workspaces(id),
    user_id      UUID NOT NULL REFERENCES users(id),
    provider     VARCHAR(50) NOT NULL,
    model        VARCHAR(100) NOT NULL,
    feature      VARCHAR(50) NOT NULL,
    input_tokens  INTEGER NOT NULL,
    output_tokens INTEGER NOT NULL,
    cost_usd     DECIMAL(10, 6),
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_ai_usage_workspace_date ON ai_usage(workspace_id, created_at);

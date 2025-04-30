-- CloudNote AI -- Canvas tables

CREATE TABLE canvases (
    id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    page_id    UUID NOT NULL REFERENCES pages(id) ON DELETE CASCADE,
    title      VARCHAR(500) NOT NULL DEFAULT 'Untitled Canvas',
    objects    JSONB NOT NULL DEFAULT '[]',
    viewport   JSONB NOT NULL DEFAULT '{"x":0,"y":0,"zoom":1}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_canvases_page_id ON canvases(page_id);

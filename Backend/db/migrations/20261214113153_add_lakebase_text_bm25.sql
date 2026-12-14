
-- migrate:up

CREATE EXTENSION IF NOT EXISTS lakebase_text;

ALTER TABLE document_chunks
ADD COLUMN IF NOT EXISTS chunk_text_tsv tsvector
GENERATED ALWAYS AS (
    to_tsvector('english', chunk_text)
) STORED;

CREATE INDEX IF NOT EXISTS document_chunks_bm25_idx
ON document_chunks
USING lakebase_bm25 (chunk_text_tsv);


-- migrate:down

DROP INDEX IF EXISTS document_chunks_bm25_idx;

ALTER TABLE document_chunks
DROP COLUMN IF EXISTS chunk_text_tsv;

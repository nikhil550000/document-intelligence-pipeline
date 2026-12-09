-- The service run answers uploads. It stays open while its queue is empty, until
-- it is closed, and one is open at a time, so every upload goes into the same one.
ALTER TABLE runs
    ADD COLUMN service boolean NOT NULL DEFAULT false,
    ADD COLUMN closed_at timestamptz,
    ADD CONSTRAINT runs_closed_check CHECK (service OR closed_at IS NULL);
CREATE UNIQUE INDEX runs_one_open_service ON runs (service)
    WHERE service AND closed_at IS NULL;

-- An upload's job names the parser that reads its PDF in the worker. CUAD's jobs
-- name none: their text is read before the run.
ALTER TABLE jobs ADD COLUMN parser text CHECK (parser IN ('pdfium', 'docling'));

-- The share of an upload's pages on which PDFium finds text, which chose its
-- parser. Kept, so the threshold between the parsers can be set from real uploads.
ALTER TABLE documents
    ADD COLUMN text_page_share real CHECK (text_page_share BETWEEN 0 AND 1);

-- A job's audit row names the client, and the model, prompt and schema that
-- answer it, so they are known also after the document is deleted.
ALTER TABLE audit_events
    ADD COLUMN model text,
    ADD COLUMN prompt_version text,
    ADD COLUMN schema_version text;

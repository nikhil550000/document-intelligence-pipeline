-- When a second copy is still queued it has no parsed text or output rows.
-- Keep the hashes needed to clean up after the last copy of the PDF goes away.
CREATE TABLE shared_objects (
    pdf_sha256 text NOT NULL,
    object_sha256 text NOT NULL,
    request_sha256 text,
    UNIQUE NULLS NOT DISTINCT (pdf_sha256, object_sha256, request_sha256)
);

CREATE INDEX client_first_upload ON audit_events (client_id, document_id, happened_at)
    WHERE event = 'queued' AND client_id IS NOT NULL;

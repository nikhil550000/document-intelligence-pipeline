-- A client owns the documents it uploads and is held to its own limits.
CREATE TABLE clients (
    id uuid PRIMARY KEY DEFAULT uuidv7(),
    name text NOT NULL UNIQUE CHECK (name <> ''),
    requests_per_minute integer NOT NULL CHECK (requests_per_minute > 0),
    uploads_per_day integer NOT NULL CHECK (uploads_per_day > 0),
    created_at timestamptz NOT NULL DEFAULT now()
);

-- A key is its id and a random secret. Only the secret's hash is kept, so a copy
-- of this table lets no one in; the key itself is shown once, when it is made.
CREATE TABLE api_keys (
    id text PRIMARY KEY CHECK (id ~ '^[0-9a-f]{8}$'),
    client_id uuid NOT NULL REFERENCES clients (id),
    secret_sha256 text NOT NULL CHECK (secret_sha256 ~ '^[0-9a-f]{64}$'),
    created_at timestamptz NOT NULL DEFAULT now(),
    revoked_at timestamptz CHECK (revoked_at >= created_at)
);

-- CUAD's documents belong to no client. Two clients may each have the same file,
-- which is stored once under its hash; the hash comes first, as files are looked
-- up by it.
ALTER TABLE documents
    ADD COLUMN client_id uuid REFERENCES clients (id),
    DROP CONSTRAINT documents_sha256_key,
    ADD CONSTRAINT documents_sha256_client_id_key
        UNIQUE NULLS NOT DISTINCT (sha256, client_id);

-- Clients and their keys have audit rows too, which name no job.
ALTER TABLE audit_events
    ALTER COLUMN job_id DROP NOT NULL,
    ALTER COLUMN run_id DROP NOT NULL,
    ALTER COLUMN document_id DROP NOT NULL,
    ALTER COLUMN attempt DROP NOT NULL,
    ADD COLUMN client_id uuid,
    ADD COLUMN key_id text,
    DROP CONSTRAINT audit_events_event_check,
    ADD CONSTRAINT audit_events_event_check CHECK (event IN (
        'queued', 'started', 'queued_again', 'succeeded', 'failed',
        'client_added', 'key_created', 'key_revoked'
    )),
    ADD CONSTRAINT audit_events_job_check CHECK (
        (event IN ('queued', 'started', 'queued_again', 'succeeded', 'failed'))
        = (job_id IS NOT NULL AND run_id IS NOT NULL
           AND document_id IS NOT NULL AND attempt IS NOT NULL)
    ),
    ADD CONSTRAINT audit_events_key_check CHECK (
        (event IN ('key_created', 'key_revoked')) = (key_id IS NOT NULL)
    ),
    ADD CONSTRAINT audit_events_client_check CHECK (
        event NOT IN ('client_added', 'key_created', 'key_revoked')
        OR client_id IS NOT NULL
    );

-- A reviewer's answer for one field of a record. The model's answer stays in the
-- record; a value sent equal to it confirms the field. Several rows for one
-- field are kept, and the newest is the one shown.
CREATE TABLE corrections (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    extraction_id bigint NOT NULL REFERENCES extractions (id) ON DELETE CASCADE,
    field_name text NOT NULL,
    model_value jsonb NOT NULL,
    corrected_value jsonb NOT NULL,
    client_id uuid NOT NULL REFERENCES clients (id),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX corrections_extraction_id ON corrections (extraction_id);

-- Set when every flagged field of a record sent to review has been corrected or
-- confirmed. The status the pipeline gave is kept as it was.
ALTER TABLE extractions ADD COLUMN reviewed_at timestamptz;

-- A correction and a deletion have audit rows too. They name the field, never
-- a value, which can be text from the contract.
ALTER TABLE audit_events
    ADD COLUMN field_name text,
    DROP CONSTRAINT audit_events_event_check,
    ADD CONSTRAINT audit_events_event_check CHECK (event IN (
        'queued', 'started', 'queued_again', 'succeeded', 'failed',
        'client_added', 'key_created', 'key_revoked', 'corrected', 'deleted'
    )),
    ADD CONSTRAINT audit_events_document_check CHECK (
        event NOT IN ('corrected', 'deleted')
        OR (document_id IS NOT NULL AND client_id IS NOT NULL)
    ),
    ADD CONSTRAINT audit_events_field_check CHECK (
        (event = 'corrected') = (field_name IS NOT NULL)
    );

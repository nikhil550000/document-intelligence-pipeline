-- One row for each answer the model gave for a contract: the first, and the repair
-- it is asked for when the first has an error. The extraction keeps what came of
-- them: the final record and status, and what they took together.
CREATE TABLE model_outputs (
    extraction_id bigint NOT NULL REFERENCES extractions (id) ON DELETE CASCADE,
    kind text NOT NULL CHECK (kind IN ('first', 'repair')),
    request_sha256 text NOT NULL CHECK (request_sha256 ~ '^[0-9a-f]{64}$'),
    response_sha256 text NOT NULL CHECK (response_sha256 ~ '^[0-9a-f]{64}$'),
    from_cache boolean NOT NULL,
    input_tokens integer NOT NULL CHECK (input_tokens >= 0),
    cached_input_tokens integer NOT NULL
        CHECK (cached_input_tokens >= 0 AND cached_input_tokens <= input_tokens),
    output_tokens integer NOT NULL CHECK (output_tokens >= 0),
    cost_usd numeric(12, 6) NOT NULL CHECK (cost_usd >= 0),
    seconds double precision NOT NULL CHECK (seconds >= 0),
    -- Null when the answer did not load into a record.
    record jsonb,
    -- Whether the checks found no error in it.
    passed boolean NOT NULL,
    PRIMARY KEY (extraction_id, kind)
);

-- Every contract answered so far was answered once.
INSERT INTO model_outputs (extraction_id, kind, request_sha256, response_sha256,
    from_cache, input_tokens, cached_input_tokens, output_tokens, cost_usd, seconds,
    record, passed)
SELECT id, 'first', request_sha256, response_sha256, from_cache, input_tokens,
    cached_input_tokens, output_tokens, cost_usd, extract_seconds, record,
    status = 'valid'
FROM extractions
WHERE response_sha256 IS NOT NULL;

-- A problem belongs to the output it was found in.
ALTER TABLE validation_issues
    ADD COLUMN output_kind text NOT NULL DEFAULT 'first',
    DROP CONSTRAINT validation_issues_pkey,
    DROP CONSTRAINT validation_issues_extraction_id_fkey,
    ADD PRIMARY KEY (extraction_id, output_kind, position),
    ADD FOREIGN KEY (extraction_id, output_kind)
        REFERENCES model_outputs (extraction_id, kind) ON DELETE CASCADE;
ALTER TABLE validation_issues ALTER COLUMN output_kind DROP DEFAULT;

-- A contract too long for one request is answered in parts, whose records are
-- merged into the extraction's. Every contract answered so far was sent whole.
ALTER TABLE extractions ADD COLUMN parts integer CHECK (parts >= 1);
UPDATE extractions SET parts = 1 WHERE status <> 'failed';
-- A failed contract has no record, so no parts it was made from.
ALTER TABLE extractions
    ADD CONSTRAINT extractions_parts_failed_check
        CHECK ((status = 'failed') = (parts IS NULL));

-- Each output answers one part, counted from 1, and so does each problem in it.
ALTER TABLE validation_issues
    DROP CONSTRAINT validation_issues_extraction_id_output_kind_fkey,
    DROP CONSTRAINT validation_issues_pkey,
    ADD COLUMN part integer NOT NULL DEFAULT 1;
ALTER TABLE model_outputs
    ADD COLUMN part integer NOT NULL DEFAULT 1 CHECK (part >= 1),
    DROP CONSTRAINT model_outputs_pkey,
    ADD PRIMARY KEY (extraction_id, part, kind);
ALTER TABLE validation_issues
    ADD PRIMARY KEY (extraction_id, part, output_kind, position),
    ADD FOREIGN KEY (extraction_id, part, output_kind)
        REFERENCES model_outputs (extraction_id, part, kind) ON DELETE CASCADE;
ALTER TABLE model_outputs ALTER COLUMN part DROP DEFAULT;
ALTER TABLE validation_issues ALTER COLUMN part DROP DEFAULT;

-- What the checks found in a record merged from parts, which is no one output's.
CREATE TABLE merged_record_issues (
    extraction_id bigint NOT NULL REFERENCES extractions (id) ON DELETE CASCADE,
    -- The order the checks found them in, which also keys the row.
    position integer NOT NULL CHECK (position >= 0),
    layer text NOT NULL,
    rule text NOT NULL,
    -- Null when the problem is a part as a whole, such as one with no record.
    field_name text,
    message text NOT NULL,
    severity text NOT NULL CHECK (severity IN ('error', 'warning')),
    PRIMARY KEY (extraction_id, position)
);

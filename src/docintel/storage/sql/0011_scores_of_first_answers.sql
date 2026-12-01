-- A contract is scored on the model's first answer as well as on the one it ended
-- with, so that what its repair changed can be measured.
ALTER TABLE scores
    ADD COLUMN output text NOT NULL DEFAULT 'final'
        CHECK (output IN ('first', 'final')),
    DROP CONSTRAINT scores_pkey,
    ADD PRIMARY KEY (extraction_id, output, field_name);
ALTER TABLE scores ALTER COLUMN output DROP DEFAULT;

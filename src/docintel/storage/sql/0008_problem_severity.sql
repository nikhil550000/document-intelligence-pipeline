-- An error sends a record to review; a warning is only noted. Every problem stored
-- before this is of the structure check, which finds only errors.
ALTER TABLE validation_issues
    ADD COLUMN severity text NOT NULL DEFAULT 'error'
        CHECK (severity IN ('error', 'warning'));
ALTER TABLE validation_issues ALTER COLUMN severity DROP DEFAULT;

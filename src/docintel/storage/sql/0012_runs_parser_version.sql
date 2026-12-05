-- A run reads the text of one version of its parser, named when it is queued, so
-- a worker without that parser installed still finds the right text.
ALTER TABLE runs ADD COLUMN parser_version text;
-- Runs before this read the only version of their parser that was stored. A run
-- whose parser has no stored text read none.
UPDATE runs SET parser_version = coalesce(
    (
        SELECT DISTINCT parser_version FROM parsed_texts
        WHERE parser = runs.config ->> 'parser'
    ),
    'not recorded'
);
ALTER TABLE runs ALTER COLUMN parser_version SET NOT NULL;

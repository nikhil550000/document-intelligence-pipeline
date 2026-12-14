-- Each field of each document's newest answer, with the field's newest correction
-- in place of the model's value. Filters, totals and exports all read this, so a
-- correction moves them together. A view stores nothing, so a deletion leaves no
-- copy behind. The scorer reads the model's values in field_values, never this.
CREATE VIEW current_values AS
SELECT
    client_id,
    document_id,
    extraction_id,
    field_name,
    value,
    corrected,
    CASE WHEN jsonb_typeof(value) = 'string' THEN value #>> '{}' END AS text_value,
    CASE WHEN value #>> '{}' ~ '^\d{4}-\d{2}-\d{2}$'
        THEN (value #>> '{}')::date END AS date_value
FROM (
    SELECT
        documents.client_id,
        documents.id AS document_id,
        extractions.id AS extraction_id,
        answer.key AS field_name,
        -- A field holds its answer under one of three keys, by its kind.
        coalesce(
            newest_correction.corrected_value,
            answer.value -> 'present',
            answer.value -> 'names',
            answer.value -> 'value'
        ) AS value,
        newest_correction.corrected_value IS NOT NULL AS corrected
    FROM documents
    JOIN LATERAL (
        SELECT run_id FROM jobs WHERE jobs.document_id = documents.id
        ORDER BY jobs.id DESC LIMIT 1
    ) AS newest_job ON true
    JOIN extractions ON extractions.run_id = newest_job.run_id
        AND extractions.document_id = documents.id
    CROSS JOIN LATERAL jsonb_each(extractions.record) AS answer
    LEFT JOIN LATERAL (
        SELECT corrected_value FROM corrections
        WHERE corrections.extraction_id = extractions.id
            AND corrections.field_name = answer.key
        ORDER BY corrections.id DESC LIMIT 1
    ) AS newest_correction ON true
    WHERE extractions.record IS NOT NULL
) AS answers;

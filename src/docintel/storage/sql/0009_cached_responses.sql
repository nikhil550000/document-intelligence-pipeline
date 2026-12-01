-- The answer to a request sent before, found by the hash of the request. Written as
-- soon as the answer is received, so it is paid for once, also when its run is
-- stopped or its worker dies before the contract is stored.
CREATE TABLE cached_responses (
    request_sha256 text PRIMARY KEY CHECK (request_sha256 ~ '^[0-9a-f]{64}$'),
    -- The response, as the provider sent it, is in object storage under this hash.
    response_sha256 text NOT NULL CHECK (response_sha256 ~ '^[0-9a-f]{64}$'),
    received_at timestamptz NOT NULL DEFAULT now()
);

INSERT INTO cached_responses (request_sha256, response_sha256, received_at)
SELECT DISTINCT ON (request_sha256) request_sha256, response_sha256, created_at
FROM extractions
WHERE response_sha256 IS NOT NULL
ORDER BY request_sha256, id;

-- Answers were looked for among the extractions until now.
DROP INDEX extractions_request_sha256;

# Document Intelligence Pipeline

Upload a contract, check its terms against the source PDF and correct the answers. The pipeline extracts 41 fields from English commercial contracts. Search across contracts, inspect the records behind a portfolio total or export the current values to CSV.

[Check the benchmark](#check-the-result-locally) · [Run the API](#serve-the-api) · [Open the review UI](#review-a-contract-in-a-browser) · [Import a folder](#import-a-folder)

**83.1% micro F1 on 410 CUAD contracts** with PDFium and DeepSeek V4.1 Flash. The model calls cost $2.66 at list price. [Full results](reports/pdfium-deepseek-flash-test-01a24ea7-ab36-7218-81a1-bd8eba48f513/report.md) · [Error analysis](reports/pdfium-deepseek-flash-test-01a24ea7-ab36-7218-81a1-bd8eba48f513/error_analysis.md)

## Check the result locally

With Python 3.13 and [uv](https://docs.astral.sh/uv/), run this from a fresh checkout. Once dependencies are installed, the summary reads the committed files offline. It needs no Docker, dataset download or API key.

```sh
git clone https://github.com/nikhil550000/document-intelligence-pipeline.git
cd document-intelligence-pipeline
uv sync --frozen
uv run --no-sync docintel summary 01a24ea7-ab36-7218-81a1-bd8eba48f513
```

The command recomputes scores from the saved counts. It does not run extraction again.

| What was counted | Result |
|---|---:|
| Answers matching CUAD | 5,066 |
| Extra answers / missed answers | 1,309 / 748 |
| Precision / recall | 79.5% / 87.1% |
| F1 across answers / mean F1 across fields | 83.1% / 76.8% |
| Median time per contract, 0 fully cached | 6.0 s |
| Model cost per 1,000 contracts at the same rate | $6.49 |

**What passing checks means.** 403 of 410 records passed after at most one repair. Of those, 391 differed from CUAD on at least one scored answer. A quote can exist on the right page while the model misses another clause. An annotation or matching rule can also be wrong.

**A practical example.** CUAD marked 205 of the 410 contracts with uncapped liability, change of control or a non-compete. The model found 188 of those contracts and included 72 others. All 17 misses passed automated checks. A negative search result still needs human judgment.

To reproduce that search from the same saved files, run `uv run --no-sync docintel shortlist 01a24ea7-ab36-7218-81a1-bd8eba48f513 --name clause-check`. This writes a report and a CSV to `reports/clause-check/`.

For example, the Gulf South Medical Supply affiliate agreement gave this [governing law](src/docintel/domain/record.py) answer. The scorer accepts it for CUAD's “Delaware”. The same record passed validation but disagreed on parties and effective date.

```json
{
  "governing_law": {
    "value": "State of Delaware",
    "evidence": [{
      "page": 3,
      "text": "This\nAffiliate Agreement shall be governed by the laws of the State of Delaware."
    }]
  }
}
```

## How it works

```mermaid
flowchart TD
    UI[Browser or folder import] --> API[FastAPI]
    API -->|client limits| R[Redis]
    API -->|queue job| DB[(PostgreSQL)]
    API -->|PDF| S[(SeaweedFS)]
    DB -->|claim job| W[Worker]
    S --> W
    W --> P[PDFium for text or Docling OCR for scans]
    P --> M[Hosted model]
    M --> V[Validate answers and locate quotes]
    V -->|record and flags| DB
    V -->|text and model responses| S
    DB --> C[Latest answers and reviewer corrections]
    C --> API
    API -->|PDF, fields, totals and CSV| UI
```

The service runs locally. Extraction sends contract content to the configured model provider. Use documents you have permission to process. The offline benchmark uses only the saved results.

## What the benchmark measures

The [CUAD dataset](https://www.atticusprojectai.org/cuad/) has 510 contracts. Four overlapping documents were [excluded](src/docintel/evaluation/contracts.py). We used 96 development contracts to compare parsers and models, then ran the chosen configuration on 410 test contracts on December 7, 2026. Preparing reference answers involved labels across the dataset, including manual normalization of some party names. Performance on other sources is unknown.

We score [field values](src/docintel/evaluation/scoring.py). A wrong date adds one extra and one miss. Each distinct party counts separately. An absent clause earns no points. Missing records count as empty answers. The test run skipped 222 of 16,810 field cases under [explicit rules](src/docintel/evaluation/gold.py).

Micro F1 is twice the matches divided by twice the matches plus extras and misses. Resampling whole contracts 1,000 times gives a 95% interval of 82.2–83.9%. Published CUAD passage scores measure a different task. Price restrictions scored just 17.0% F1. The error analysis leaves disputed labels in the score.

### What changed the design

| Experiment | Decision |
|---|---|
| [Models on development contracts](reports/e2-dev/comparison.md) | DeepSeek scored 84.0 F1 vs Kimi's 83.7. The difference was inconclusive. Estimated cost per 1,000 including parsing was $6.75 vs $84.53. |
| [PDFs with text](reports/e1-clean/comparison.md) | Read the text with PDFium. It scored 83.8 vs Docling's 83.6 at less than half the cost. |
| [50 simulated scans](reports/e1-scanned/comparison.md) | Page images cost less, but just 19 records passed checks vs 48 with Docling OCR. Direct image validation also used the original PDF's text. Real scans lack that reference. |
| [Splitting long inputs](reports/m8-split-dev/comparison.md) | In a later December 8 development experiment, 70 contracts split into 323 parts scored 83.2 vs 84.0 whole at 1.52 times the cost. Keep a contract whole when it fits. |
| [Three-clause search on 46 development contracts](reports/a1-shortlist-dev-rest/shortlist.md) | Keep the original prompt. The revision cut extra contracts from 12 to 10 but found 18 relevant contracts instead of 19. |

Comparisons include an estimate for machine time. Cached answers still count toward list price. Timing columns exclude fully cached records. For example, all 96 DeepSeek answers in the model comparison came from cache.

## Run five contracts

This path makes paid calls and sends public CUAD contract text to Fireworks. Use a checkout with no changes to tracked files. The run records its commit, and workers only take jobs with a matching code and price hash.

1. Install Docker with Compose. For a new setup, copy `.env.example` to `.env` and set the provider credentials there. Keep an existing `.env` and its keys private. Start the local database and object store, then load the five smoke PDFs.

```sh
docker compose up --detach --wait postgres objectstore
uv run docintel db migrate
uv run docintel data download
uv run docintel data store --contracts smoke
docker compose up --detach phoenix
```

2. Sign in to [Phoenix](http://localhost:6006) as `admin@localhost` with `PHOENIX_ADMIN_PASSWORD` from `.env`. Create a system key in settings. Set `DOCINTEL_PHOENIX_API_KEY` and `FIREWORKS_API_KEY` in `.env`.

3. Register prices, start one worker and run the smoke list.

```sh
uv run docintel phoenix prices
docker compose up --detach --build --scale worker=1 worker
uv run docintel run configs/pdfium-deepseek-flash.toml --contracts smoke --ceiling-usd 0.50
```

**The ceiling is per worker process.** Two workers each get the specified amount. Restarting a worker resets its in-memory spend. Use a provider-side limit if you need a hard spending cap. The CLI prints progress and a run ID. See `docker compose logs worker` for job events. Contract text is excluded from traces by default.

### Follow one contract

1. [Read](src/docintel/parsing/pdfium.py) the PDF page by page. SeaweedFS holds the PDF and text. Postgres holds document references and the job queue. A worker renews its claim so another can recover abandoned work.
2. [Extract](src/docintel/pipeline.py) a structured answer. Reuse an identical request if cached. For long text, [split at section boundaries](src/docintel/extraction/split.py), repeat the opening and [merge answers](src/docintel/extraction/merge.py). Conflicting single values keep the earliest answer and generate a warning.
3. [Validate](src/docintel/validation) the types, cross-field rules and quoted text. An error gets one repair attempt. Keep the outcomes as `valid`, `repaired`, `needs_review` or `failed`. Eight of 15 repairs cleared validation errors on test. None changed the field scores.
4. [Score](src/docintel/evaluation/metrics.py) against the reference answers. DuckDB reads the exported Parquet files. The same Python formulas produce the report, comparisons and intervals.

<details>
<summary>Other runs, scans and service workers</summary>

Use the run IDs printed by the CLI. Resume only after deciding on the new per-worker budget. Reporting again needs the local database and CUAD. Comparing saved runs needs only their exports.

```sh
uv run docintel resume <run-id> --ceiling-usd 1.00
uv run docintel report <run-id>
uv run docintel compare <run-id> <run-id> --name comparison
uv run docintel cascade <cheap-run-id> <strong-run-id> --name cascade
```

For OCR experiments, install the optional Docling group. The first conversion downloads models. Simulated scans use a seeded rotation, noise and blur.

```sh
uv run docintel data scan --contracts dev
uv run --group docling docintel data store --parser docling --contracts dev-scanned
```

The service worker can process queued jobs with a selected parser. Start and close a service run with `docintel service open <config> --ceiling-usd <amount>` and `docintel service close`. The separate scan worker image needs the RapidOCR files before building.

```sh
uv run --group docling docling-tools models download --output-dir data/docling-models rapidocr --rapidocr-backend-lang onnxruntime:en
```

</details>

## Serve the API

Complete the database, provider and worker setup in [Run five contracts](#run-five-contracts). You can skip the CUAD download, storage and smoke run for your own PDFs. Apply migrations before starting a new version. For scans, also prepare the OCR files above and start the scan worker.

```sh
uv run docintel db migrate
docker compose up --detach --wait --build redis api
uv run docintel client add firm-a
uv run docintel key create firm-a
uv run docintel service open configs/pdfium-deepseek-flash.toml --ceiling-usd 0.50
```

Save the key when it is printed. Open one service run for all clients. Each worker has its own spending limit. Run `uv run docintel service close` to stop accepting new jobs.

The API listens on http://localhost:8000, and its interactive documentation is at http://localhost:8000/docs. `key create` prints a key once, as `dip_<id>_<secret>`; only a hash of the secret is kept, and `docintel key revoke <id>` ends it. Every endpoint but `/healthz` and `/readyz` needs a key:

```
curl -H "Authorization: Bearer $KEY" -F "file=@contract.pdf" http://localhost:8000/v1/documents
curl -H "Authorization: Bearer $KEY" http://localhost:8000/v1/documents/<id>
```

The API accepts PDFs up to 25 MB and 300 pages. A new upload returns a document ID and queues work. Poll the document until its state is `succeeded` or `failed`. A repeated file for the same client reuses its record. With `?force=true`, it can run again once in a new service run.

| Request | What it does |
|---|---|
| `GET /v1/documents` | List newest first, 50 per page. Pass `next_after` as `after` to continue. Filter by party, governing law, clause, status, job state or initial expiration. |
| `GET /v1/documents/{id}` | Inspect the record, original model answers, flags, corrections, parser, model and prompt version. |
| `GET /v1/documents/{id}/pdf` | Open the original PDF. Another client's document returns 404. |
| `PATCH /v1/documents/{id}/fields/{field}` | Send a typed value. Sending the original value confirms it. The correction history preserves the model answer. |
| `POST /v1/documents/{id}/retry` | Retry a failed job. |
| `DELETE /v1/documents/{id}` | Remove a document and its derivatives. Running jobs return 409. Shared files remain until their last reference is gone. Audit events retain no contract text. |
| `GET /v1/analytics/clauses` | Count documents by job state, review status, clause and year of initial expiration. Pending and failed jobs have no clause answers. |
| `GET /v1/documents.csv` | Export all matching documents, current values and corrected field names. Spreadsheet formula prefixes are escaped. |

Search, totals and CSV use the same latest answers. Each export or set of totals reads one database snapshot. A correction made during the request appears on the next read.

Default limits are 60 requests per minute and 100 new uploads per rolling 24 hours. A 429 response includes `Retry-After`. Set limits with `client add --requests-per-minute` and `--uploads-per-day`. Redis counts requests. If Redis is unavailable, the minute limit pauses. PostgreSQL counts each document's first queue event, so deletion does not refund an upload and retries do not consume another one.

<details>
<summary>Example API session</summary>

A session against Compose, with a service run open, two clients' keys in `$KEY_A` and `$KEY_B`, and the first pages of two CUAD contracts and a scan-style copy of one:

```
$ curl -H "Authorization: Bearer $KEY_A" -F file=@cobranding-first-pages.pdf http://localhost:8000/v1/documents
{"id":"01a26f1e-dbcd-7131-a903-dbce14b5f9f2","file_name":"cobranding-first-pages.pdf","state":"queued","status":null,"record":null,"flagged":[],"corrected":[],...}

$ curl -H "Authorization: Bearer $KEY_A" http://localhost:8000/v1/documents
{"documents":[
  {"id":"01a26f1e-dc50-...","file_name":"cobranding-first-pages-scan.pdf","state":"succeeded","status":"valid",...},
  {"id":"01a26f1e-dbcd-...","file_name":"cobranding-first-pages.pdf","state":"succeeded","status":"valid",...},
  {"id":"01a26f1e-db25-...","file_name":"affiliate-first-pages.pdf","state":"succeeded","status":"valid",...}],
 "next_after":null}

$ curl -H "Authorization: Bearer $KEY_A" http://localhost:8000/v1/documents/01a26f1e-dbcd-7131-a903-dbce14b5f9f2
{"state":"succeeded","status":"valid","record":{"document_name":{"value":"CO-BRANDING AND ADVERTISING AGREEMENT",...},
 "parties":{"names":["I-ESCROW, INC.","2THEMART.COM, INC."],...},"governing_law":{"value":null,...},...},"flagged":[],"corrected":[]}

$ curl -X PATCH -H "Authorization: Bearer $KEY_A" -H "Content-Type: application/json" \
    -d '{"value": "New York"}' http://localhost:8000/v1/documents/01a26f1e-dbcd-7131-a903-dbce14b5f9f2/fields/governing_law
{"record":{...,"governing_law":{"value":"New York",...},...},"corrected":["governing_law"],...}

$ curl -X PATCH ... -d '{"value": "31/01/2024"}' .../fields/agreement_date
{"detail":"Not a value for agreement_date: Input should be a valid date in the format YYYY-MM-DD, invalid character in year."}   (422)

$ curl -H "Authorization: Bearer $KEY_B" http://localhost:8000/v1/documents/01a26f1e-dbcd-7131-a903-dbce14b5f9f2
{"detail":"No such document."}   (404, as for an id that does not exist)

$ curl -X DELETE -H "Authorization: Bearer $KEY_A" http://localhost:8000/v1/documents/01a26f1e-db25-74ba-8efd-ef525b8f8e72
(204)
```

The API accepted the three uploads in 0.07 to 0.29 seconds each. The two PDFs with text were read by PDFium and answered in about 5 seconds; the scan was read by Docling in `scan-worker`, in 60 seconds for three pages. DeepSeek V4.1 Flash answered all three for $0.0093 together. After the deletion no row of that document is left but its audit rows (`queued`, `started`, `succeeded`, `deleted`), and its PDF, text and response are gone from the object store.

</details>

## Import a folder

`docintel import <folder>` sends every PDF in a folder and its subfolders through the API, one at a time, as any client does. The client's key is read from `DOCINTEL_API_KEY`, never from an option, which would leave it in the shell's history. Each file is new (a job queued), reused (the same bytes were sent before), rejected (not a PDF, or too large) or unresolved (no answer, a limit, no service run open), and the totals count files apart from the documents and jobs they came to: two copies of one PDF are two files and one document. Sending the folder again is incremental through the server, which knows each client's files by their content: files already sent queue nothing, unresolved ones get their turn, and a file whose bytes changed becomes a new document beside the old one. A 429 of the per-minute limit is waited out; a refused key stops the import.

```
$ DOCINTEL_API_KEY=... docintel import contracts/
unresolved contracts/BANUESTRAFINANCIALCORP_09_08_2006-EX-10.16-AGENCY AGREEMENT.PDF  Uploads are not taken now: no service run is open.
rejected   contracts/notes.pdf  The file does not open as a PDF.
Files sent: 2 (0 new, 0 reused, 1 rejected, 1 unresolved)
Documents they came to: 0
Jobs queued: 0
Import the folder again to send the unresolved files.
```

## Review a contract in a browser

The browser client in `web/` (React and TypeScript, built with Vite) uses the same API. With the API running as above, in `web/`:

```sh
npm ci
npm run build
npm run preview
```

Open http://localhost:4173 and enter a client's key. The preview server forwards `/v1` to port 8000. For development, `npm run dev` provides live reload.

1. Drop PDFs into **Contracts**. Open a record and select a field to see the model's evidence. A quote can continue onto the next page. Check the source yourself if the text cannot be marked.
2. Confirm an answer or save a correction. The history shows what changed. The original quotes remain the model's evidence.
3. In **Portfolio**, select a count to open its matching contracts. Export that selection as CSV.
4. Use **Forget key** before switching clients. This clears the tab's session and discards unsent files. A job the server already accepted stays with the original client.

## Tests

```sh
uv run ruff check
uv run ruff format --check
uv run mypy
uv run pytest
```

Integration tests skip when the local services are unavailable. Run OCR tests with `uv run --group docling pytest -m docling`. The separate `pytest -m restart` test replaces service containers.

From `web/`, run `npm run lint`, `npm test` and `npm run test:browser`. The last command builds the client and uses local Chrome with simulated API responses. It needs no API key.

# Document Intelligence Pipeline

A pipeline that turns contract PDFs into validated, structured JSON records. It is built for English commercial contracts in general, and its accuracy is measured field by field against the CUAD dataset. The project is a work in progress.

## Results

On CUAD's held-out `test` set, 410 contracts that were not looked at while the system was built, read by PDFium and answered by DeepSeek V4.1 Flash on Fireworks:

| Measure | Result |
|---|---|
| Micro F1, all 41 fields | **83.1%** (95% interval 82.2 to 83.9) |
| Precision / recall | 79.5% / 87.1% |
| Macro F1, the mean of the 41 fields | 76.8% |
| F1 by field type | text 89.8, parties 89.8, governing law 89.3, durations 87.6, dates 85.6, clauses 78.6 |
| Records that passed every check, so no reviewer is needed | 98.3% |
| Cost | $6.49 per 1,000 contracts at list price ($2.66 for the 410) |
| Time | 6.0 s median per contract |

Intervals come from drawing the contracts again 1,000 times. The scores compare each extracted value with CUAD's answer for that field (a date with a date, a party name with a party name), so they are not comparable with published CUAD results, which score the passages found. Passing every check means the record has the right form and each answer's quote is found in the contract; it does not mean the answer is right.

What was compared on the `dev` set before the final run:

- **Models** ([comparison](reports/e2-dev/comparison.md)): DeepSeek V4.1 Flash 84.0 F1 at $6.75 per 1,000 contracts, Kimi K3 83.7 at $84.53, GLM 5.3 80.7 at $31.68. DeepSeek and Kimi are not clearly different, so the cheaper one was chosen.
- **Parsers** ([PDFs with text](reports/e1-clean/comparison.md), [scanned copies](reports/e1-scanned/comparison.md)): on PDFs with a text layer, PDFium 83.8 and Docling 83.6, PDFium at less than half the cost. On scanned-looking copies of the same 50 contracts, Docling 80.4 and pages sent as pictures 80.1, but the pictures left 31 of 50 contracts to a reviewer against Docling's 2. So the text layer is read by PDFium, and scans by Docling.
- **Long contracts** ([comparison](reports/m8-split-dev/comparison.md), [field by field](reports/m8-split-dev/agreement.md)): with the request window set small on purpose, 70 contracts answered in 323 parts and merged scored 83.2 against 84.0 answered whole, not clearly different, at 1.52 times the cost.

Where it is weak ([error analysis](reports/pdfium-deepseek-flash-test-01a24ea7-ab36-7218-81a1-bd8eba48f513/error_analysis.md)): price restrictions (17.0 F1) and volume restrictions (29.5) are the weakest fields. Of 50 false positives read by hand across the five weakest fields, 38 look like clauses CUAD left unmarked: the same kind it marks in other contracts. Precision on these fields is then understated, though that rests on one reader's judgement.

## Getting started

### Requirements

- Python 3.13 (installed on the machine, not only through uv)
- [uv](https://docs.astral.sh/uv/)
- Docker, with Docker Compose
- Node 26 with npm, for the browser client
- About 500 MB of free disk space for the dataset

### Set up

```
git clone https://github.com/<your-account>/document-intelligence-pipeline.git
cd document-intelligence-pipeline
uv sync
```

### Download the data

```
uv run docintel data download
```

This downloads the CUAD dataset (about 106 MB) from Zenodo into `data/`, checks its MD5 and unpacks it. Running it again does nothing if the data is already there and correct.

### Start the database and the object store

```
cp .env.example .env
docker compose up --detach --wait postgres objectstore
uv run docintel db migrate
```

This starts Postgres (on port 5433, so a Postgres already installed can keep 5432) and an S3-compatible object store, [SeaweedFS](https://github.com/seaweedfs/seaweedfs), on port 8333. Their data is kept in Docker volumes, so it survives the containers being stopped or replaced. `db migrate` applies the numbered SQL files in `src/docintel/storage/sql/` that the database has not run yet; running it again applies nothing.

### Store the contracts

```
uv run docintel data store
```

This reads each contract's PDF page by page with [PDFium](https://pdfium.googlesource.com/pdfium/) and keeps the PDF and its text in the object store, each under the SHA-256 of its content, with a row for each in Postgres. It lists the pages that give no text: blank pages, and pages that are only a picture, since PDFium reads the text in the PDF and does no OCR. Running it again stores nothing new.

To read the contracts of a list with [Docling](https://github.com/docling-project/docling) as well, which finds the layout of each page and reads by OCR the parts of a page that have no text:

```
uv sync --group docling
uv run docintel data store --parser docling --contracts dev
```

Docling, PyTorch and their models are a large install, so they are not part of the worker image: the text is read once on your machine and stored, and a run whose configuration names `parser = "docling"` reads it from there. On a CPU, Docling takes about two seconds a page; the first run also downloads its models.

CUAD's PDFs all carry their text, but many real contracts arrive as scans. To make a scanned-looking copy of each contract of a list:

```
uv run docintel data scan --contracts dev
```

Each page is drawn as a greyscale picture at 150 dpi, turned by up to 1.5 degrees, with grain and a little blur, and the copy keeps no text. The random choices come from a fixed seed and the PDF's hash, so the same copies come out every time. The copies are written to `data/scanned/` and stored as documents of their own, each naming the PDF it was made from, whose CUAD answers it has. The list `dev-scanned` then stands for these copies, in `data store` and in `run`.

### Start Phoenix, for the traces

```
docker compose up --detach phoenix
```

This starts [Arize Phoenix](https://github.com/Arize-ai/phoenix) at http://localhost:6006, which keeps its traces in a database and a role of its own on the same Postgres, so it has no access to the pipeline's tables. Signing in is required: the user is `admin@localhost`, with the password set as `PHOENIX_ADMIN_PASSWORD` in `.env`. In Phoenix's settings, make a system API key and put it in `.env` as `DOCINTEL_PHOENIX_API_KEY`; a worker does not start without one. Then:

```
uv run docintel phoenix prices
```

Phoenix works out the cost of a model's answer from its tokens and a price it holds for that model, and its own price table has none for the models used here. This gives it the prices in `configs/prices.toml`, so Phoenix costs each answer as the report does. Run it again whenever that file changes; it updates the prices it gave before. Phoenix's server is under the Elastic License 2.0, which allows running it yourself, as here, but not offering it to others as a hosted service.

Every attempt at a contract leaves one trace, found in Phoenix's `docintel` project. Its spans: `contract` (the run, the job, the attempt and the document, and how it ended), with `read text`, `extract`, `check structure`, `check consistency`, `check grounding` and `store` under it, and under `extract` one `model call` for each attempt at the provider. Each check has the problems it found, by field and rule. A record sent back to be repaired adds a `repair`, with an `extract` and the three checks of its own under it. `extract` holds the model, the tokens, the list price of the answer (`llm.cost.total`, the same as in the report, and the cost Phoenix shows) and what this run paid for it (`docintel.cost.paid_usd`, $0 for an answer from the cache). A contract worked on twice, as when its first worker dies, shows as two traces with the same `docintel.job_id`. Spans are sent in the background, and if Phoenix is away they are dropped while the contracts are processed as usual.

### Start the workers

Put a [Fireworks](https://fireworks.ai/) API key in `.env` as `FIREWORKS_API_KEY`, then:

```
docker compose up --detach --build worker
```

This builds the image and starts two workers. A worker takes the oldest waiting contract from the job queue, a table in Postgres, works on it, and takes the next; two workers never take the same contract. Each works on one contract at a time, so the number of workers is the number of contracts sent to the model at once. While it works, a worker renews its hold on the contract every 30 seconds. If it dies, the contract is taken by another worker about two minutes later. A contract is given up after three attempts, waiting 1 and then 5 minutes between them. `docker compose stop worker` lets each worker finish the contract it holds before it exits. `docker compose logs worker` shows a line for each contract a worker ends: one JSON object with the time, the level, the outcome, the run, job, attempt and document ids, and the id of the contract's trace in Phoenix. No line holds any text from a contract or an answer. `uv run docintel worker` runs one worker outside Docker.

Uploaded contracts are answered by the service run, opened with a configuration and a ceiling:

```
uv run docintel service open configs/pdfium-deepseek-flash.toml --ceiling-usd 1.00
docker compose up --detach --build worker scan-worker
```

One service run is open at a time. It stays open while no upload waits, until `uv run docintel service close`; the uploads it holds are still answered after that. An upload is read in the worker that takes it, and the reading counts in that worker's time limit: by PDFium when PDFium finds text on at least half its pages, and otherwise by Docling, in `scan-worker`, which takes only those uploads. A scan then never holds a worker that answers text contracts, and Docling's models are loaded in that one worker alone. When the ceiling is reached, uploads wait until `docintel resume` raises it. RapidOCR's models are published only on modelscope.cn, which does not always answer, so `scan-worker` is built from a copy in `data/docling-models`, fetched once with `uv run --group docling docling-tools models download --output-dir data/docling-models rapidocr --rapidocr-backend-lang onnxruntime:en`; the build checks each file against the hash RapidOCR pins for it.

### Serve the API

```
docker compose up --detach --wait --build redis api
uv run docintel client add firm-a
uv run docintel key create firm-a
```

The API listens on http://localhost:8000, and its interactive documentation is at http://localhost:8000/docs. `key create` prints a key once, as `dip_<id>_<secret>`; only a hash of the secret is kept, and `docintel key revoke <id>` ends it. Every endpoint but `/healthz` and `/readyz` needs a key:

```
curl -H "Authorization: Bearer $KEY" -F "file=@contract.pdf" http://localhost:8000/v1/documents
curl -H "Authorization: Bearer $KEY" http://localhost:8000/v1/documents/<id>
```

An upload is answered at once with the document's id and the state of its job (`queued`, `running`, `succeeded` or `failed`), and a worker answers it later. Asked for again, the document then has its record, the record's status, and the fields flagged for review with the problems found in them. The file must open as a PDF (else 415) of at most 25 MB and 300 pages (else 413), and while no service run is open an upload is refused with 503; nothing is stored for a file refused. The same file again from the same client returns what is stored for it and queues nothing. With `?force=true` it is queued again, unless the open service run already has a job for it, whose answer would be the same, from the cache.

`GET /v1/documents` lists a client's documents, newest first, 50 to a page (`limit`; the next page starts `after` the page's `next_after`). Its filters: `governing_law`, which matches a part of the answer in any case, so `new york` finds `State of New York`; `clause`, a clause type the record finds present, such as `non_compete`; `expiring_from` and `expiring_before`, dates that bound the end of the initial term; `expiration`, `perpetual` or `none`; `party`, which matches a part of any party's name; `status`, the record's (`valid`, `needs_review` or `reviewed`); and `state`, the job's (`queued`, `running`, `succeeded` or `failed`), each row with its `failure_reason`. Each filter reads the current value: a reviewer's correction where there is one, else the model's answer. `GET /v1/analytics/clauses` counts the client's portfolio from the same current values: for each clause type, the answered contracts that contain it; every document by its job's state; records by status; and the end of the initial term by year, perpetual, or not stated. A document waiting or failed is in no clause's count, as no answer is not a no. `GET /v1/documents.csv` takes the list's filters and returns every matching document, a row each, with the current value of the 41 fields and which of them were corrected; a cell that a spreadsheet would run as a formula starts with `'`. `GET /v1/documents/{id}/pdf` returns the PDF as it was uploaded, to the client that uploaded it only, and asks every cache not to keep it.

A client sees only its own documents: another client's document is 404, as an id that does not exist. A client may make 60 requests a minute and 100 uploads in any 24 hours, unless `client add` is given `--requests-per-minute` and `--uploads-per-day`; over either, the answer is 429 with `Retry-After`. Requests are counted in Redis. If Redis cannot be reached, requests are served without that count, while the daily count, taken from Postgres, still holds. `docker compose logs api` shows one JSON line for each request: its method, path, status, time and client, with no text from a contract and no file name. `uv run docintel api` serves the API outside Docker.

A reviewer corrects a field with `PATCH /v1/documents/{id}/fields/{field}` and a JSON body `{"value": ...}`, in the form the record holds it: `true` for a clause, `"2024-01-31"` or `"perpetual"` for an expiration date, `{"amount": 30, "unit": "days"}` for a duration, a list of names for the parties. The value is checked as the model's own answer is (a date that is not a date is 422, and nothing is stored). The correction is stored apart, with the model's value beside it, so the model's answer is never lost; the record then shows the corrected value, lists the field in `corrected`, and gives the model's own value in `model_answers`. Sending the model's own value confirms a field. A record sent to review becomes `reviewed` once each flagged field is corrected or confirmed. `DELETE /v1/documents/{id}` removes the document, its record, corrections and jobs, and its PDF, text and cached answers from the object store, except what another document of the same file still uses; it is refused with 409 while a worker is answering the document. Audit rows stay, and name no value from the contract. `POST /v1/documents/{id}/retry` queues a document whose job failed again, with its attempts reset; it is refused with 409 when the job did not fail, and does not count as an upload. A document's response names its `source` (the PDF's SHA-256, the run, its parser and parser version, the model, the prompt version and the commit) and lists its `corrections`, oldest first, each with the model's value and the reviewer's.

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

The three uploads were answered at once (0.07 to 0.29 seconds). The two PDFs with text were read by PDFium and answered in about 5 seconds; the scan was read by Docling in `scan-worker`, in 60 seconds for three pages. DeepSeek V4.1 Flash answered all three for $0.0093 together. After the deletion no row of that document is left but its audit rows (`queued`, `started`, `succeeded`, `deleted`), and its PDF, text and response are gone from the object store.

### Import a folder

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

### Review a contract in a browser

The browser client in `web/` (React and TypeScript, built with Vite) uses the same API. With the API running as above, in `web/`:

```sh
npm ci
npm run build
npm run preview
```

Open http://localhost:4173 and enter a client's key. The preview server forwards `/v1` to the API on port 8000, so the page and the API share one address, and it sends a Content-Security-Policy that lets the page load scripts and send requests to its own address only. `npm run dev` serves the same page with live reload while it is being changed, without that policy, as live reload needs an inline script.

The page opens on the client's contracts. Several PDFs can be chosen at once; they are sent one at a time, and keep being sent while a contract is open. Each shows what became of it: uploaded, already uploaded (the server recognises the same file), refused (not a PDF, or too large), or not sent, with a button to send it again. The list follows each job until it ends, and filters by party, governing law, a clause, the end of the initial term, the record's status and the job's state; "Needs review" opens the review queue. Filters read the current values, corrections included. A failed job can be sent again, and a contract deleted after a second click. Opening a contract shows the PDF beside its record, flagged fields first. Selecting a field shows the model's quotes; selecting a quote opens its page and marks its words, found as the server's check finds them: letters and digits only, case ignored. When a quote cannot be marked, the page says why: the page is a scanned image, the quote's letters are not on the page as the PDF reader reads it, or the quote was not found in the contract at all. Below 800 pixels the pages are one column, with the record before the PDF. A field is confirmed with the model's answer, or corrected with an input of its kind; a corrected field shows the model's answer struck through beside the reviewer's, as a redline shows a change, and its quotes stay labelled as the model's evidence. The page ends with how the record was made (parser, model, prompt version, run, commit and the PDF's fingerprint) and every correction made to it.

The Portfolio view counts the same current values: every contract by where it is (needs review, reviewed, answered, waiting, being read, failed), each clause type among the answered contracts, and when initial terms end, year by year, with perpetual terms and terms with no end stated apart. Each count opens the list filtered to the contracts behind it, and the list, as filtered, downloads as CSV.

The key is kept for the browser tab only (`sessionStorage`) and sent only in the request's header, never in an address. Any script running on the page could read it, which is why the page loads none from another address. A deployment open to other people would have them sign in instead, so that the browser holds only a cookie that scripts cannot read.

`npm run lint`, `npm test` and `npm run build`, which type checks first, are the client's checks; CI runs them.

### Extract the records

```
uv run docintel run configs/pdfium-deepseek-flash.toml --contracts smoke --ceiling-usd 0.50
```

This queues one job for each contract of a list (`smoke`, `dev`, `test` or `e1`, from `configs/`; `e1` is 50 contracts of `dev`, chosen by the same seed as `smoke`, which it holds), then prints each contract as the workers finish it. A worker sends the contract to the model the configuration names, checks the answer, and stores it. A contract whose calls all fail is stored as failed, with the reason, and the run goes on. A contract whose text holds no letter, as PDFium reads a scan, is failed at once without a call: the model would answer that it says nothing, and that would pass every check. Before every paid attempt a worker holds back the most that attempt could cost. It stops the run before any call the rest of the ceiling cannot cover. Each worker counts the ceiling against its own calls, so with two workers a run can spend up to twice its ceiling. A stopped run goes on, without repeating any finished contract, once its ceiling is raised:

```
uv run docintel resume <run id> --ceiling-usd 1.00
```

`configs/` holds one configuration for each way the model is given a contract, all with the same model and prompt: `pdfium-deepseek-flash.toml`, the text in the PDF; `docling-deepseek-flash.toml`, Docling's text, OCR included; and `direct-deepseek-flash.toml`, with no parser: the model is sent a picture of each page, drawn at 100 dpi in greyscale. Drawn smaller, a scanned page's names and dates were misread. A direct run's quotes are checked against the text PDFium reads from the PDF, or, for a scanned copy, from the PDF it was drawn from. One request may hold 120 pictures and 10 MB of them, about 70 pages at this size; a longer contract fails at once, with the reason, and is not tried again.

An answer is kept under the hash of the exact request that got it, so running the same configuration again makes no calls and costs nothing. The run records the git commit, so the working tree must have no changes to tracked files. It also records a hash of the code and of `configs/prices.toml`, and a worker takes only the jobs of runs whose hash is its own, so what a run records is what did the work. The price list is in the hash because a worker prices each answer from the copy built into it: after a price is added, the workers are built again before a run of that model. A run that nothing takes usually means the workers were built from older code: start them again with `--build`. Both the run and the workers print the first 12 characters of their code's hash. When every contract has ended, the command reports the run as below.

Every answer is checked in three layers:

1. **Structure.** It must load into the record: every field answered, with the right type, and dates that exist.
2. **Consistency.** Its answers must agree with each other. A clause marked present, and any other answer, has at least one quote. A contract does not expire before it takes effect. Dates are between 1980 and 2100.
3. **Grounding.** Every quote must be in the contract, which also gives the page it starts on. Only letters and digits are compared, so spacing, capitals and punctuation do not count, and a quote may run from one page into the next. It may leave out what belongs to the page and not to the contract: a line that is only a number (`8`, `- 15 -`), and a header or footer, which is a line found, its numbers aside, on at least half of the pages (`Page 19 of 80`). It may not leave out a word of the contract. A quote found only with a letter or two read differently is accepted with a warning: OCR reads "m" as "rn" or "l" as "1", and a model reading a picture can add or drop a letter. In each place they differ, at most two letters may be read as others, or one letter added or dropped, and at most one letter in ten of the quote may differ. A changed word, such as "carriers" for "casinos", or two letters dropped, which can be a word such as "no", is not found.

A record with an error is sent back to the model once. The repair goes on from the same conversation: the contract, the model's answer, and then the list of its errors, with a request for the whole record again. The repair is checked in the same way, and the contract ends with one of three statuses: `valid` (no error the first time), `repaired` (no error after the repair), or `needs_review` (still an error after it). Both answers are stored, each with its tokens, its cost and every problem found in it, and the repair's record is the one kept, unless it did not load into a record. A repair whose calls all fail leaves the first answer, for review. A warning, such as a contract that names one party, is noted and changes nothing. A repair is paid for and cached like any other call, so running the same configuration again repairs for free.

A contract too long for one request is split, never cut. Each configuration states the model's context window, read from the provider's model list, and the fewest bytes of contract text one of its tokens held on `dev`, measured from the provider's own counts and rounded down (2.5 for each of the three models). A contract's tokens are its bytes divided by that figure, which counted no `dev` contract short; a part that still does not fit is refused by the provider, and fails with the reason. A request must hold the prompt, the contract and the longest answer allowed. `max_contract_tokens` in a configuration sets a smaller limit on the contract, to measure splitting on contracts that fit. A contract that fits is sent as before, so its request and its cached answer are unchanged. A longer one is cut where a section starts (`1.`, `12.3`, `(a)`, `Section 5`, `ARTICLE IV`, or a short line in capitals), and a section too long on its own at a blank line, then at a line end. The contract's opening, the text before its first numbered section with the title, the parties and the dates, is put in front of every part after the first. Each part is answered, checked against its own text and repaired as a whole contract is, and its quotes keep the contract's page numbers. The parts' records are then merged:

- a clause is present when any part says so, with the quotes of every part that says so;
- the parties are every name any part gives, a party counted once when the scorer would count it once (`The Acme Inc` and `Acme Inc.`);
- a single value (the document's name, a date, a duration, the governing law) is the earliest part's that gives one, as a contract states its terms early and repeats or amends them later. When another part gives a different value, as when part 1 gives the effective date 2019-01-07 from the opening and part 3 gives 2019-02-01 from an amendment's signature page, a `parts_disagree` warning names the field;
- a quote found in two parts is kept once.

The merged record is checked again, its answers against each other and its quotes against the whole contract. An error there sends it to review, with no second repair, and so does a part whose answer did not load. A part whose calls all fail fails the contract, naming the part; the parts answered before it stay cached, so trying again pays only for the rest. Every record says how many parts it was made from, and each part's answers are stored with their part number. The `direct` configuration is not split: pictures have no sections to cut at.

A run's traces carry no text from the contracts or the answers, only ids, sizes, times, tokens and cost. `--trace-contract-text` adds the request sent to the model, with the contract's text, and the model's answer; the run's row records the choice, so it is known what was sent to the tracing tool. CUAD is public, so this is safe for its runs, not for a client's contracts.

### Report a run

```
uv run docintel report <run id>
```

`docintel run` and `docintel resume` do this at their end; the command does it again for any finished run. It scores every contract of a finished run against CUAD's answers, stores the counts in Postgres, exports them as Parquet files, and computes the report from those files with [DuckDB](https://duckdb.org/) SQL: precision, recall and F1 per field, per field type and overall, each with a 95% interval found by drawing the contracts again at random 1,000 times. A contract that has no record, because its calls failed or its answer did not have the shape of a record, counts as answering nothing, so what CUAD has in it is missed. The report is written as Markdown and CSV into `reports/`, next to the Parquet files it was computed from, so anyone can compute it again without the database. A run stopped by its ceiling is not reported.

Every report has a section on validation, which measures what the checks and the repairs are worth:

- the problems found in the first answers, by layer and rule, with the warnings apart;
- how many contracts ended valid, repaired, for review or failed, and the straight-through rate: the share that ended valid or repaired, and need no reviewer;
- how many contracts were split into parts, and into how many;
- the scores of the first answers next to those of the final ones, with the change and its 95% interval, over every contract and over those with a repair;
- the scores of the records that need review next to the others'. If they are not clearly worse, the flag sends reviewers to the wrong records, and the report says so;
- what the repairs took: calls, tokens, cost and time.

### Compare runs

```
uv run docintel compare <run id> <run id> ... --name <name>
```

This puts reported runs on the same contracts side by side, from their exported files only: micro and macro F1 with their 95% intervals, F1 per field type, cost per 1,000 contracts (the model at list price, and the machine time of reading the text, priced as an AWS c7i.2xlarge at $0.357 an hour: reading a contract costs a machine's time as a model call costs tokens), seconds per contract (median and 95th percentile) and the straight-through rate. It then names a winner. The run with the best micro F1 is compared with the next on the same 1,000 draws of contracts, which gives a 95% interval for the difference between them. If the interval does not hold zero, the better one wins; if it does, the two are not clearly different, and the cheaper one wins. The table is written as Markdown and CSV into `reports/<name>/`. Runs on different contracts are refused.

```
uv run docintel cascade <cheap run id> <stronger run id> ... --name <name>
```

This works out, from the stored results of runs on the same contracts and with no new call, what a cascade would give: every contract sent to the cheap model, and only those that would go to a reviewer (for review, or failed) sent on to the stronger one, whose record is then kept. For each stronger run it writes a row for each run alone and one for the cascade: micro F1 with its 95% interval, how many contracts were sent on, cost per 1,000 contracts (the cheap model for all, the stronger for those sent on, and reading each text once) and the straight-through rate, then how far the cascade's micro F1 is from the stronger run alone, with the interval of that difference. It is written as `cascade.md` and `cascade.csv` into `reports/<name>/`.

### Run the checks

```
uv run ruff check
uv run ruff format --check
uv run mypy
uv run pytest
```

The tests that need the database and the object store are skipped when the services are not running. One more test replaces the service containers to check that stored data survives, so it runs only when asked for:

```
uv run pytest -m restart
```

Docling's own tests need the `docling` group:

```
uv sync --group docling
uv run pytest -m docling
```

import { useCallback, useEffect, useRef, useState } from "react";
import { Document, Page, pdfjs } from "react-pdf";
import "react-pdf/dist/Page/TextLayer.css";

import { ApiError, correctField, deleteDocument, getPdf, type Answer, type Quote, type Upload } from "./api";
import { StateTag, clauseName } from "./Contracts";
import { findQuote, markedHtml, type Finding, type PageText } from "./evidence";

// Served from this page's own address, not from a CDN, so no other site's script runs here.
pdfjs.GlobalWorkerOptions.workerSrc = new URL("pdfjs-dist/build/pdf.worker.min.mjs", import.meta.url).toString();

const PAGE_WIDTH = 720;
// The width under which the page is one column: the record, then the PDF.
const PHONE = "(max-width: 800px)";

type Kind = "clause" | "text" | "names" | "date" | "expiration" | "duration";

// Every field not named here is a clause. If this falls behind the record, the
// server still checks each value, so a wrong kind is refused, never stored.
const KINDS: Record<string, Kind> = {
  document_name: "text",
  parties: "names",
  agreement_date: "date",
  effective_date: "date",
  expiration_date: "expiration",
  renewal_term: "duration",
  notice_to_terminate_renewal: "duration",
  governing_law: "text",
};

const LABELS: Record<string, string> = {
  expiration_date: "Expiration date (end of the initial term)",
};

const UNITS = ["days", "months", "years"];

function kindOf(field: string): Kind {
  return KINDS[field] ?? "clause";
}

function valueOf(answer: Answer, kind: Kind): unknown {
  if (kind === "clause") {
    return answer.present;
  }
  if (kind === "names") {
    return answer.names;
  }
  return answer.value;
}

function shown(value: unknown, kind: Kind): string {
  if (value === null || value === undefined) {
    return "none";
  }
  if (kind === "clause") {
    return value ? "yes" : "no";
  }
  if (kind === "names") {
    const names = value as string[];
    return names.length === 0 ? "none" : names.join("; ");
  }
  if (kind === "duration") {
    const duration = value as { amount: number; unit: string };
    return `${duration.amount} ${duration.unit}`;
  }
  return String(value);
}

function labelOf(field: string): string {
  return LABELS[field] ?? clauseName(field);
}

/** Reads the text of a page and of the one after it, which a quote may run into. */
async function readPages(pdf: pdfjs.PDFDocumentProxy, first: number): Promise<PageText[]> {
  const pageNumbers = first < pdf.numPages ? [first, first + 1] : [first];
  return Promise.all(
    pageNumbers.map(async (pageNumber) => {
      const content = await (await pdf.getPage(pageNumber)).getTextContent();
      const pieces = content.items.map((item) => ("str" in item ? item.str : ""));
      return { pageNumber, pieces };
    }),
  );
}

/** The PDF beside its record: a field's quotes open their page, and a field can be corrected. */
export default function Review({
  upload,
  onChange,
  onDeleted,
}: {
  upload: Upload;
  onChange: (upload: Upload) => void;
  onDeleted: () => void;
}) {
  const [file, setFile] = useState<Blob | null>(null);
  const [fileProblem, setFileProblem] = useState<string | null>(null);
  const [pdf, setPdf] = useState<pdfjs.PDFDocumentProxy | null>(null);
  const [pageNumber, setPageNumber] = useState(1);
  const [field, setField] = useState<string | null>(null);
  const [quote, setQuote] = useState<Quote | null>(null);
  const [found, setFound] = useState<{ quote: Quote; finding: Finding } | null>(null);
  const [saveProblem, setSaveProblem] = useState<string | null>(null);
  const pdfPane = useRef<HTMLElement>(null);
  const [pageWidth, setPageWidth] = useState(PAGE_WIDTH);
  const [confirmingDelete, setConfirmingDelete] = useState(false);

  useEffect(() => {
    const pane = pdfPane.current;
    if (pane === null) {
      return;
    }
    // Drawn to its pane's width, up to its full size, so a page fits a phone.
    const observer = new ResizeObserver(() => setPageWidth(Math.min(PAGE_WIDTH, pane.clientWidth - 16)));
    observer.observe(pane);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    let current = true;
    getPdf(upload.id).then(
      (blob) => current && setFile(blob),
      (error) => current && setFileProblem(error instanceof ApiError ? error.message : "The PDF could not be fetched."),
    );
    return () => {
      current = false;
    };
  }, [upload.id]);

  useEffect(() => {
    if (pdf === null || quote === null || quote.page === null) {
      return;
    }
    let current = true;
    readPages(pdf, quote.page).then((pages) => current && setFound({ quote, finding: findQuote(quote.text, pages) }));
    return () => {
      current = false;
    };
  }, [pdf, quote]);

  // The finding of an earlier quote is not shown while the new one is looked for.
  const finding = found !== null && found.quote === quote ? found.finding : null;

  const renderText = useCallback(
    ({ str, itemIndex, pageNumber }: { str: string; itemIndex: number; pageNumber: number }) => {
      if (finding?.kind !== "marked") {
        return markedHtml(str, []);
      }
      const marks = finding.marks.filter((mark) => mark.pageNumber === pageNumber && mark.piece === itemIndex);
      return markedHtml(str, marks);
    },
    [finding],
  );

  function scrollToMark() {
    const pane = pdfPane.current;
    const mark = pane?.querySelector("mark");
    if (!pane || !mark) {
      return;
    }
    if (window.matchMedia(PHONE).matches) {
      mark.scrollIntoView({ block: "center" });
      return;
    }
    // Only the PDF's pane moves, so the record beside it stays where the reviewer is.
    pane.scrollTop += mark.getBoundingClientRect().top - pane.getBoundingClientRect().top - pane.clientHeight / 3;
  }

  function showQuote(selected: Quote) {
    setQuote(selected);
    if (selected.page !== null) {
      setPageNumber(selected.page);
    }
    // On a phone the page is under the record, so the reviewer is taken to it.
    if (window.matchMedia(PHONE).matches) {
      pdfPane.current?.scrollIntoView();
    }
  }

  async function remove() {
    try {
      await deleteDocument(upload.id);
      onDeleted();
    } catch (error) {
      setSaveProblem(error instanceof ApiError ? error.message : "The service could not be reached.");
      setConfirmingDelete(false);
    }
  }

  async function save(fieldName: string, value: unknown) {
    try {
      onChange(await correctField(upload.id, fieldName, value));
      setSaveProblem(null);
    } catch (error) {
      setSaveProblem(error instanceof ApiError ? error.message : "The service could not be reached.");
    }
  }

  const record = upload.record ?? {};
  const flaggedFields = new Set(upload.flagged.map((flag) => flag.field));
  // Stored JSON keeps its keys in its own order, so the fields are put in the
  // order a reviewer reads them: the eight that are not clauses, then the clauses.
  const fieldNames = [
    ...Object.keys(KINDS).filter((name) => name in record),
    ...Object.keys(record)
      .filter((name) => !(name in KINDS))
      .sort(),
  ];
  const ordered = [
    ...fieldNames.filter((name) => flaggedFields.has(name)),
    ...fieldNames.filter((name) => !flaggedFields.has(name)),
  ];
  const recordFlags = upload.flagged.filter((flag) => flag.field === null);

  return (
    <main className="review">
      <section className="desk pdf" ref={pdfPane} aria-label="The contract">
        {quote !== null && <EvidenceNote quote={quote} finding={finding} />}
        {fileProblem !== null && <p className="problem">{fileProblem}</p>}
        {file !== null && (
          <Document file={file} onLoadSuccess={setPdf} loading={<p className="desk-note">Opening the PDF…</p>}>
            {pdf !== null && (
              <nav className="pages" aria-label="Pages">
                <button disabled={pageNumber <= 1} onClick={() => setPageNumber(pageNumber - 1)}>
                  Previous page
                </button>
                <span>
                  Page {pageNumber} of {pdf.numPages}
                </span>
                <button disabled={pageNumber >= pdf.numPages} onClick={() => setPageNumber(pageNumber + 1)}>
                  Next page
                </button>
              </nav>
            )}
            <div className="page-sheet">
              <Page
                pageNumber={pageNumber}
                width={pageWidth}
                renderAnnotationLayer={false}
                customTextRenderer={renderText}
                onRenderTextLayerSuccess={scrollToMark}
              />
            </div>
          </Document>
        )}
      </section>

      <section className="record" aria-labelledby="record-heading">
        <header className="record-head">
          <h1 id="record-heading" className="file-name">
            {upload.file_name}
          </h1>
          <div className="record-meta">
            <StateTag state={upload.state} status={upload.status} />
            <span className="hint">
              {upload.flagged.length > 0
                ? `${flaggedFields.size} ${flaggedFields.size === 1 ? "answer" : "answers"} flagged for a person to check`
                : "No flags"}
              {upload.corrected.length > 0 && `, ${upload.corrected.length} corrected`}
              {upload.flagged.length === 0 && ". Check for missed clauses."}
            </span>
            {confirmingDelete ? (
              <span className="delete-confirm">
                <button className="text-button danger" onClick={remove}>
                  Delete for good
                </button>
                <button className="text-button" onClick={() => setConfirmingDelete(false)}>
                  Keep
                </button>
              </span>
            ) : (
              <button className="text-button" onClick={() => setConfirmingDelete(true)}>
                Delete this contract
              </button>
            )}
          </div>
        </header>
        {field === null && saveProblem !== null && <p className="problem">{saveProblem}</p>}
        {recordFlags.map((flag, index) => (
          <p key={index} className="problem">
            {flag.message}
          </p>
        ))}
        <ul className="fields">
          {ordered.map((name) => {
            const answer = record[name];
            const kind = kindOf(name);
            const value = valueOf(answer, kind);
            const corrected = upload.corrected.includes(name);
            const modelValue = corrected ? upload.model_answers[name] : value;
            const selected = name === field;
            const flagged = flaggedFields.has(name);
            // A confirmation is a correction with the model's own value: nothing changed.
            const changed = corrected && JSON.stringify(modelValue) !== JSON.stringify(value);
            const classes = ["field-item"];
            if (selected) {
              classes.push("selected");
            }
            if (flagged) {
              classes.push("flagged");
            }
            return (
              <li key={name} className={classes.join(" ")}>
                <button
                  className="field"
                  aria-expanded={selected}
                  onClick={() => {
                    setField(selected ? null : name);
                    setQuote(null);
                    setSaveProblem(null);
                  }}
                >
                  <span className="field-name">
                    {labelOf(name)}
                    {flagged && <span className="flag-note">flagged</span>}
                  </span>
                  <span className={`field-value value-${kind}`}>
                    {changed && <del title="The model's answer">{shown(modelValue, kind)}</del>}
                    {changed ? <ins title="Corrected by a reviewer">{shown(value, kind)}</ins> : shown(value, kind)}
                    {corrected && !changed && <span className="confirmed">confirmed</span>}
                  </span>
                </button>
                {selected && (
                  <div className="details">
                    {upload.flagged
                      .filter((flag) => flag.field === name)
                      .map((flag, index) => (
                        <p key={index} className="problem">
                          {flag.message}
                        </p>
                      ))}
                    <p className="details-label">
                      {answer.evidence.length === 0
                        ? "The model gave no quote for this answer."
                        : "The model's evidence. Choose a quote to see it on its page."}
                    </p>
                    <ul className="quotes">
                      {answer.evidence.map((item, index) => (
                        <li key={index}>
                          <button
                            className={item === quote ? "quote selected" : "quote"}
                            aria-pressed={item === quote}
                            onClick={() => showQuote(item)}
                          >
                            <span className="quote-text">{item.text}</span>
                            <span className={item.page === null ? "quote-page missing" : "quote-page"}>
                              {item.page === null ? "Not found in the contract" : `Page ${item.page}`}
                            </span>
                          </button>
                        </li>
                      ))}
                    </ul>
                    <div className="decide">
                      <button className="primary" onClick={() => save(name, modelValue)}>
                        Confirm {corrected ? "the model's answer" : "this answer"}
                      </button>
                      <Editor key={JSON.stringify(value)} kind={kind} value={value} onSave={(corrected) => save(name, corrected)} />
                    </div>
                    {saveProblem !== null && <p className="problem">{saveProblem}</p>}
                  </div>
                )}
              </li>
            );
          })}
        </ul>
        <Trace upload={upload} />
      </section>
    </main>
  );
}

/** Where the record came from, and every correction made to it. */
function Trace({ upload }: { upload: Upload }) {
  const source = upload.source;
  if (source === null) {
    return null;
  }
  return (
    <section className="trace" aria-labelledby="trace-heading">
      <h2 id="trace-heading">How this record was made</h2>
      <dl>
        <dt>Read by</dt>
        <dd>
          {source.parser}
          {source.parser_version !== null && ` ${source.parser_version}`}
        </dd>
        <dt>Answered by</dt>
        <dd>
          {source.model.split("/").pop()}, prompt version {source.prompt_version}
        </dd>
        <dt>Run</dt>
        <dd className="code">{source.run_id}</dd>
        <dt>Code</dt>
        <dd className="code">{source.git_commit.slice(0, 12)}</dd>
        <dt>PDF fingerprint</dt>
        <dd className="code" title={source.pdf_sha256}>
          SHA-256 {source.pdf_sha256.slice(0, 16)}…
        </dd>
      </dl>
      {upload.corrections.length > 0 && (
        <>
          <h3>Corrections, oldest first</h3>
          <ol className="history">
            {upload.corrections.map((entry, index) => {
              const kind = kindOf(entry.field);
              const same = JSON.stringify(entry.model_value) === JSON.stringify(entry.corrected_value);
              return (
                <li key={index}>
                  <time dateTime={entry.made_at}>{new Date(entry.made_at).toLocaleString()}</time>
                  <span className="history-field">{labelOf(entry.field)}</span>
                  {same ? (
                    <span>confirmed as {shown(entry.corrected_value, kind)}</span>
                  ) : (
                    <span>
                      <del>{shown(entry.model_value, kind)}</del> <ins>{shown(entry.corrected_value, kind)}</ins>
                    </span>
                  )}
                </li>
              );
            })}
          </ol>
        </>
      )}
    </section>
  );
}

/** Says where the selected quote is, or why it cannot be marked on its page. */
function EvidenceNote({ quote, finding }: { quote: Quote; finding: Finding | null }) {
  if (quote.page === null) {
    return (
      <div className="note-box problem">
        The model's quote was not found in the contract, so this answer has no verified evidence:
        <blockquote>{quote.text}</blockquote>
      </div>
    );
  }
  if (finding === null) {
    return <div className="note-box">Looking for the quote on page {quote.page}…</div>;
  }
  if (finding.kind === "scanned") {
    return (
      <div className="note-box">
        This page is a scanned image, so the quote cannot be marked on it. It was found on this page in the text read
        from the scan:
        <blockquote>{quote.text}</blockquote>
      </div>
    );
  }
  if (finding.kind === "unmarked") {
    return (
      <div className="note-box">
        Could not verify this quote on the cited page ({quote.page}). Check the PDF.
        <blockquote>{quote.text}</blockquote>
      </div>
    );
  }
  return <div className="note-box">The model's quote, marked on page {quote.page}.</div>;
}

/** An input for a corrected value, of the field's kind. */
function Editor({ kind, value, onSave }: { kind: Kind; value: unknown; onSave: (value: unknown) => void }) {
  const [text, setText] = useState(() => initialText(kind, value));
  const [choice, setChoice] = useState(() => initialChoice(kind, value));

  function corrected(): unknown {
    const trimmed = text.trim();
    if (kind === "clause") {
      return choice === "yes";
    }
    if (kind === "names") {
      return text
        .split("\n")
        .map((name) => name.trim())
        .filter((name) => name !== "");
    }
    if (kind === "expiration" && choice !== "date") {
      return choice === "perpetual" ? "perpetual" : null;
    }
    if (kind === "duration") {
      return trimmed === "" ? null : { amount: Number(trimmed), unit: choice };
    }
    return trimmed === "" ? null : trimmed;
  }

  return (
    <form
      className="editor"
      onSubmit={(event) => {
        event.preventDefault();
        onSave(corrected());
      }}
    >
      <span className="visually-hidden">Or correct it:</span>
      {kind === "clause" && (
        <select aria-label="Present" value={choice} onChange={(event) => setChoice(event.target.value)}>
          <option value="yes">yes</option>
          <option value="no">no</option>
        </select>
      )}
      {kind === "text" && (
        <input aria-label="Value" placeholder="empty for none" value={text} onChange={(event) => setText(event.target.value)} />
      )}
      {kind === "names" && (
        <textarea
          aria-label="Names, one a line"
          rows={3}
          value={text}
          onChange={(event) => setText(event.target.value)}
        />
      )}
      {kind === "date" && (
        <input type="date" aria-label="Date, empty for none" value={text} onChange={(event) => setText(event.target.value)} />
      )}
      {kind === "expiration" && (
        <>
          <select aria-label="Kind of end" value={choice} onChange={(event) => setChoice(event.target.value)}>
            <option value="date">a date</option>
            <option value="perpetual">perpetual</option>
            <option value="none">none</option>
          </select>
          {choice === "date" && (
            <input type="date" aria-label="Date" value={text} onChange={(event) => setText(event.target.value)} />
          )}
        </>
      )}
      {kind === "duration" && (
        <>
          <input
            type="number"
            min={1}
            aria-label="Amount, empty for none"
            value={text}
            onChange={(event) => setText(event.target.value)}
          />
          <select aria-label="Unit" value={choice} onChange={(event) => setChoice(event.target.value)}>
            {UNITS.map((unit) => (
              <option key={unit}>{unit}</option>
            ))}
          </select>
        </>
      )}
      <button type="submit">Save correction</button>
    </form>
  );
}

function initialText(kind: Kind, value: unknown): string {
  if (value === null || value === undefined || kind === "clause") {
    return "";
  }
  if (kind === "names") {
    return (value as string[]).join("\n");
  }
  if (kind === "duration") {
    return String((value as { amount: number }).amount);
  }
  if (kind === "expiration" && value === "perpetual") {
    return "";
  }
  return String(value);
}

function initialChoice(kind: Kind, value: unknown): string {
  if (kind === "clause") {
    return value ? "yes" : "no";
  }
  if (kind === "expiration") {
    if (value === "perpetual") {
      return "perpetual";
    }
    return value === null ? "none" : "date";
  }
  if (kind === "duration" && value !== null) {
    return (value as { unit: string }).unit;
  }
  return "years";
}

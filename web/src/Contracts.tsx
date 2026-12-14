import { useEffect, useState, type ReactNode } from "react";

import {
  ApiError,
  deleteDocument,
  exportCsv,
  listDocuments,
  readTotals,
  retryDocument,
  type ClauseCount,
  type UploadSummary,
} from "./api";
import { describe, type Outcome } from "./uploads";

/** A file sent from this page, with what became of it. */
export type Sent = { key: number; file: File; outcome: Outcome };

export type Filters = Record<string, string>;

// Allow about 20 automatic requests per minute across all visible pages.
const SECONDS_PER_PAGE = 3;

export const NO_FILTERS: Filters = {
  party: "",
  governing_law: "",
  clause: "",
  expiring_from: "",
  expiring_before: "",
  expiration: "",
  status: "",
  state: "",
};

function given(filters: Filters): Filters {
  return Object.fromEntries(Object.entries(filters).filter(([, value]) => value !== ""));
}

/** A field's name as a reader writes it: "joint_ip_ownership" is "Joint IP ownership". */
export function clauseName(clause: string): string {
  const words = clause.split("_").map((word) => (word === "ip" ? "IP" : word));
  const name = words.join(" ");
  return name.charAt(0).toUpperCase() + name.slice(1);
}

/** Saves a file the browser holds, as a download. */
function download(blob: Blob, fileName: string) {
  const address = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = address;
  link.download = fileName;
  link.click();
  URL.revokeObjectURL(address);
}

/** The list page: files sent, and the client's contracts with filters. */
export default function Contracts({
  filters,
  onFilters,
  sent,
  onSend,
  onSendAgain,
  onOpen,
  onRefused,
}: {
  filters: Filters;
  onFilters: (filters: Filters) => void;
  sent: Sent[];
  onSend: (files: File[]) => void;
  onSendAgain: (item: Sent) => void;
  onOpen: (id: string) => void;
  onRefused: () => void;
}) {
  const [draft, setDraft] = useState(filters);
  const [pages, setPages] = useState(1);
  const [rows, setRows] = useState<UploadSummary[] | null>(null);
  const [nextAfter, setNextAfter] = useState<string | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  // Raised to read the list again at once, after a change made from this page.
  const [changes, setChanges] = useState(0);
  const [clauses, setClauses] = useState<ClauseCount[]>([]);
  const [exporting, setExporting] = useState(false);

  // Refresh when the batch finishes, instead of once per PDF.
  const sentDone = sent.some((item) => item.outcome.kind === "waiting" || item.outcome.kind === "sending")
    ? 0
    : sent.length;

  useEffect(() => {
    readTotals().then(
      (totals) => setClauses(totals.clauses),
      () => setClauses([]),
    );
  }, [changes]);

  useEffect(() => {
    let stopped = false;
    let timer: number | undefined;
    async function read() {
      const delay = Math.max(5, pages * SECONDS_PER_PAGE);
      try {
        let found: UploadSummary[] = [];
        let after: string | null = null;
        // Every page shown is read again, so a row further down follows its job too.
        for (let page = 0; page < pages; page++) {
          const read = await listDocuments(given(filters), after);
          if (stopped) {
            return;
          }
          found = found.concat(read.documents);
          after = read.next_after;
          if (after === null) {
            break;
          }
        }
        setRows(found);
        setNextAfter(after);
        setProblem(null);
        if (found.some((row) => row.state === "queued" || row.state === "running")) {
          timer = window.setTimeout(read, delay * 1000);
        }
      } catch (error) {
        if (stopped) {
          return;
        }
        if (error instanceof ApiError && error.status === 401) {
          onRefused();
          return;
        }
        setProblem(error instanceof ApiError ? error.message : "The service could not be reached.");
        const retryAfter = error instanceof ApiError ? error.retryAfter : null;
        timer = window.setTimeout(read, Math.max(delay, retryAfter ?? 0) * 1000);
      }
    }
    read();
    return () => {
      stopped = true;
      window.clearTimeout(timer);
    };
  }, [filters, pages, changes, sentDone, onRefused]);

  function apply(chosen: Filters) {
    setDraft(chosen);
    onFilters(chosen);
    setPages(1);
  }

  async function exportList() {
    setExporting(true);
    try {
      download(await exportCsv(given(filters)), "contracts.csv");
    } catch (error) {
      setProblem(error instanceof ApiError ? error.message : "The service could not be reached.");
    }
    setExporting(false);
  }

  function field(name: string, label: string, input: ReactNode) {
    return (
      <label className="filter" htmlFor={`filter-${name}`}>
        <span>{label}</span>
        {input}
      </label>
    );
  }

  function text(name: string) {
    return (
      <input
        id={`filter-${name}`}
        value={draft[name]}
        onChange={(event) => setDraft({ ...draft, [name]: event.target.value })}
      />
    );
  }

  function choice(name: string, options: [string, string][]) {
    return (
      <select
        id={`filter-${name}`}
        value={draft[name]}
        onChange={(event) => setDraft({ ...draft, [name]: event.target.value })}
      >
        {options.map(([value, label]) => (
          <option key={value} value={value}>
            {label}
          </option>
        ))}
      </select>
    );
  }

  function day(name: string) {
    return (
      <input
        id={`filter-${name}`}
        type="date"
        value={draft[name]}
        onChange={(event) => setDraft({ ...draft, [name]: event.target.value })}
      />
    );
  }

  const filtered = Object.keys(given(filters)).length > 0;
  const clauseOptions: [string, string][] = [["", "Any"]];
  for (const count of clauses) {
    clauseOptions.push([count.clause, `${clauseName(count.clause)} (${count.contracts})`]);
  }

  return (
    <main className="contracts-page">
      <aside className="intake" aria-labelledby="intake-heading">
        <h2 id="intake-heading">Add contracts</h2>
        <label className="dropzone">
          <input
            type="file"
            accept="application/pdf"
            multiple
            onChange={(event) => {
              const files = Array.from(event.target.files ?? []);
              // Emptied, so choosing the same files again sends them again.
              event.target.value = "";
              if (files.length > 0) {
                onSend(files);
              }
            }}
          />
          <span className="dropzone-title">Choose PDFs</span>
          <span className="hint">One or several, up to 25 MB and 300 pages each. They are sent one at a time.</span>
        </label>
        {sent.length > 0 && (
          <ol className="sent" aria-label="Files sent from this page">
            {sent.map((item) => {
              const documentId = "documentId" in item.outcome ? item.outcome.documentId : null;
              return (
                <li key={item.key} className={`sent-${item.outcome.kind}`}>
                  <span className="sent-file">{item.file.name}</span>
                  <span className="sent-outcome">{describe(item.outcome)}</span>
                  <span className="sent-actions">
                    {documentId !== null && (
                      <button className="text-button" onClick={() => onOpen(documentId)}>
                        Open
                      </button>
                    )}
                    {item.outcome.kind === "unsent" && (
                      <button className="text-button" onClick={() => onSendAgain(item)}>
                        Send again
                      </button>
                    )}
                  </span>
                </li>
              );
            })}
          </ol>
        )}
      </aside>

      <section className="register" aria-labelledby="register-heading">
        <div className="register-head">
          <h1 id="register-heading">Contracts</h1>
          <div className="register-actions">
            <button onClick={() => apply({ ...NO_FILTERS, status: "needs_review" })}>Review queue</button>
            <button onClick={exportList} disabled={exporting}>
              {exporting ? "Preparing CSV…" : filtered ? "Download these as CSV" : "Download all as CSV"}
            </button>
          </div>
        </div>
        <form
          className="filters"
          onSubmit={(event) => {
            event.preventDefault();
            apply(draft);
          }}
        >
          {field("party", "Party", text("party"))}
          {field("governing_law", "Governing law", text("governing_law"))}
          {field("clause", "Clause present", choice("clause", clauseOptions))}
          {field(
            "status",
            "Record",
            choice("status", [
              ["", "Any"],
              ["needs_review", "Needs review"],
              ["reviewed", "Reviewed"],
              ["valid", "Answered, nothing flagged"],
            ]),
          )}
          {field("expiring_from", "Initial term ends on or after", day("expiring_from"))}
          {field("expiring_before", "Initial term ends before", day("expiring_before"))}
          {field(
            "expiration",
            "Initial term",
            choice("expiration", [
              ["", "Any"],
              ["perpetual", "Perpetual"],
              ["none", "No end stated"],
            ]),
          )}
          {field(
            "state",
            "Processing",
            choice("state", [
              ["", "Any"],
              ["queued", "Waiting"],
              ["running", "Being read"],
              ["succeeded", "Answered"],
              ["failed", "Failed"],
            ]),
          )}
          <div className="filter-actions">
            <button type="submit" className="primary">
              Filter
            </button>
            {filtered && (
              <button type="button" className="quiet" onClick={() => apply(NO_FILTERS)}>
                Clear filters
              </button>
            )}
          </div>
        </form>
        <p className="hint">Filters, totals and the CSV read each contract's current values, corrections included.</p>
        {problem !== null && (
          <p className="problem" role="alert">
            {problem}
          </p>
        )}
        {rows !== null && rows.length > 0 && (
          <table className="contract-table">
            <thead>
              <tr>
                <th scope="col">Contract</th>
                <th scope="col">Uploaded</th>
                <th scope="col">State</th>
                <th scope="col">
                  <span className="visually-hidden">Actions</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <Row key={row.id} row={row} onOpen={onOpen} onChanged={() => setChanges(changes + 1)} />
              ))}
            </tbody>
          </table>
        )}
        {rows !== null && rows.length === 0 && problem === null && (
          <p className="empty">
            {filtered ? "No contract matches these filters." : "No contracts yet. Choose PDFs to send the first ones."}
          </p>
        )}
        {nextAfter !== null && (
          <button className="more" onClick={() => setPages(pages + 1)}>
            Show more
          </button>
        )}
      </section>
    </main>
  );
}

/** One contract of the list, with what can be done to it. */
function Row({ row, onOpen, onChanged }: { row: UploadSummary; onOpen: (id: string) => void; onChanged: () => void }) {
  const [confirming, setConfirming] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);

  async function act(action: () => Promise<unknown>) {
    setProblem(null);
    try {
      await action();
      onChanged();
    } catch (error) {
      setProblem(error instanceof ApiError ? error.message : "The service could not be reached.");
    }
    setConfirming(false);
  }

  const uploaded = new Date(row.uploaded_at);
  return (
    <tr>
      <td className="cell-contract">
        <a
          className="file-name"
          href={`/?document=${encodeURIComponent(row.id)}`}
          onClick={(event) => {
            event.preventDefault();
            onOpen(row.id);
          }}
        >
          {row.file_name}
        </a>
        {row.state === "failed" && <span className="failure">{row.failure_reason}</span>}
        {problem !== null && <span className="problem">{problem}</span>}
      </td>
      <td className="cell-when">
        <time dateTime={row.uploaded_at} title={uploaded.toLocaleString()}>
          {uploaded.toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" })}
        </time>
      </td>
      <td className="cell-state">
        <StateTag state={row.state} status={row.status} />
      </td>
      <td className="cell-actions">
        {row.state === "failed" && (
          <button className="text-button" onClick={() => act(() => retryDocument(row.id))}>
            Send again
          </button>
        )}
        {confirming ? (
          <>
            <button className="text-button danger" onClick={() => act(() => deleteDocument(row.id))}>
              Delete for good
            </button>
            <button className="text-button" onClick={() => setConfirming(false)}>
              Keep
            </button>
          </>
        ) : (
          <button className="text-button" onClick={() => setConfirming(true)}>
            Delete
          </button>
        )}
      </td>
    </tr>
  );
}

/** Where a contract is: waiting, being read, failed, or its record's status. */
export function StateTag({ state, status }: { state: UploadSummary["state"]; status: string | null }) {
  if (state === "queued") {
    return <span className="tag tag-waiting">Waiting</span>;
  }
  if (state === "running") {
    return <span className="tag tag-running">Being read</span>;
  }
  if (state === "failed") {
    return <span className="tag tag-failed">Failed</span>;
  }
  if (status === "needs_review") {
    return <span className="tag tag-review">Needs review</span>;
  }
  if (status === "reviewed") {
    return <span className="tag tag-reviewed">Reviewed</span>;
  }
  return <span className="tag tag-answered">Answered</span>;
}

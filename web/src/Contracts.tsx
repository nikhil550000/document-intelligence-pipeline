import { useEffect, useState } from "react";

import {
  ApiError,
  countClauses,
  deleteDocument,
  listDocuments,
  retryDocument,
  type ClauseCount,
  type UploadSummary,
} from "./api";
import { describe, type Outcome } from "./uploads";

/** A file sent from this page, with what became of it. */
export type Sent = { key: number; file: File; outcome: Outcome };

type Filters = Record<string, string>;

// 12 of a client's 60 requests a minute, while a listed contract is being answered.
const SECONDS_BETWEEN_ASKS = 5;

const NO_FILTERS: Filters = {
  party: "",
  governing_law: "",
  clause: "",
  expiring_before: "",
  status: "",
  state: "",
};

/** The list page: files sent, and the client's contracts with filters. */
export default function Contracts({
  sent,
  onSend,
  onSendAgain,
  onOpen,
  onRefused,
}: {
  sent: Sent[];
  onSend: (files: File[]) => void;
  onSendAgain: (item: Sent) => void;
  onOpen: (id: string) => void;
  onRefused: () => void;
}) {
  const [draft, setDraft] = useState(NO_FILTERS);
  const [filters, setFilters] = useState(NO_FILTERS);
  const [pages, setPages] = useState(1);
  const [rows, setRows] = useState<UploadSummary[]>([]);
  const [nextAfter, setNextAfter] = useState<string | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  // Raised to read the list again at once, after a change made from this page.
  const [changes, setChanges] = useState(0);
  const [clauses, setClauses] = useState<ClauseCount[]>([]);

  // Each file sent changes the list, so it is read again when one is done.
  const sentDone = sent.filter((item) => item.outcome.kind !== "waiting" && item.outcome.kind !== "sending").length;

  useEffect(() => {
    countClauses().then(setClauses, () => setClauses([]));
  }, []);

  useEffect(() => {
    let stopped = false;
    let timer: number | undefined;
    async function read() {
      try {
        const given = Object.fromEntries(Object.entries(filters).filter(([, value]) => value !== ""));
        let found: UploadSummary[] = [];
        let after: string | null = null;
        // Every page shown is read again, so a row further down follows its job too.
        for (let page = 0; page < pages; page++) {
          const read = await listDocuments(given, after);
          found = found.concat(read.documents);
          after = read.next_after;
          if (after === null) {
            break;
          }
        }
        if (stopped) {
          return;
        }
        setRows(found);
        setNextAfter(after);
        setProblem(null);
        if (found.some((row) => row.state === "queued" || row.state === "running")) {
          timer = window.setTimeout(read, SECONDS_BETWEEN_ASKS * 1000);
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
        timer = window.setTimeout(read, SECONDS_BETWEEN_ASKS * 1000);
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
    setFilters(chosen);
    setPages(1);
  }

  return (
    <div className="contracts">
      <section className="panel wide">
        <label>
          Contracts as PDFs, one or several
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
        </label>
        {sent.length > 0 && (
          <ul className="sent">
            {sent.map((item) => {
              const documentId = "documentId" in item.outcome ? item.outcome.documentId : null;
              const failed = item.outcome.kind === "refused" || item.outcome.kind === "unsent";
              return (
                <li key={item.key}>
                  <span className="file">{item.file.name}</span>
                  <span className={failed ? "problem" : undefined}>{describe(item.outcome)}</span>
                  {documentId !== null && <button onClick={() => onOpen(documentId)}>Open</button>}
                  {item.outcome.kind === "unsent" && <button onClick={() => onSendAgain(item)}>Send again</button>}
                </li>
              );
            })}
          </ul>
        )}
      </section>

      <section className="panel wide">
        <form
          className="filters"
          onSubmit={(event) => {
            event.preventDefault();
            apply(draft);
          }}
        >
          <label>
            Party
            <input value={draft.party} onChange={(event) => setDraft({ ...draft, party: event.target.value })} />
          </label>
          <label>
            Governing law
            <input
              value={draft.governing_law}
              onChange={(event) => setDraft({ ...draft, governing_law: event.target.value })}
            />
          </label>
          <label>
            Clause present
            <select value={draft.clause} onChange={(event) => setDraft({ ...draft, clause: event.target.value })}>
              <option value="">any</option>
              {clauses.map((count) => (
                <option key={count.clause} value={count.clause}>
                  {count.clause.replaceAll("_", " ")} ({count.contracts})
                </option>
              ))}
            </select>
          </label>
          <label>
            Initial term ends before
            <input
              type="date"
              value={draft.expiring_before}
              onChange={(event) => setDraft({ ...draft, expiring_before: event.target.value })}
            />
          </label>
          <label>
            Record
            <select value={draft.status} onChange={(event) => setDraft({ ...draft, status: event.target.value })}>
              <option value="">any</option>
              <option value="needs_review">needs review</option>
              <option value="reviewed">reviewed</option>
              <option value="valid">valid</option>
            </select>
          </label>
          <label>
            Job
            <select value={draft.state} onChange={(event) => setDraft({ ...draft, state: event.target.value })}>
              <option value="">any</option>
              <option value="queued">waiting</option>
              <option value="running">being answered</option>
              <option value="succeeded">answered</option>
              <option value="failed">failed</option>
            </select>
          </label>
          <div className="actions">
            <button type="submit">Filter</button>
            <button type="button" onClick={() => apply({ ...NO_FILTERS, status: "needs_review" })}>
              Needs review
            </button>
            <button type="button" onClick={() => apply(NO_FILTERS)}>
              Clear
            </button>
          </div>
        </form>
        <p className="note">Filters match the model's answers; corrections show in the record.</p>
        {problem !== null && <p className="problem">{problem}</p>}
        <ul className="rows">
          {rows.map((row) => (
            <Row key={row.id} row={row} onOpen={onOpen} onChanged={() => setChanges(changes + 1)} />
          ))}
        </ul>
        {rows.length === 0 && problem === null && <p className="note">No contracts match.</p>}
        {nextAfter !== null && <button onClick={() => setPages(pages + 1)}>Show more</button>}
      </section>
    </div>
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

  return (
    <li>
      <button className="link" onClick={() => onOpen(row.id)}>
        {row.file_name}
      </button>
      <span className="when">{new Date(row.uploaded_at).toLocaleString()}</span>
      <span className={row.state === "failed" ? "problem" : undefined}>{stateOf(row)}</span>
      <span className="actions">
        {row.state === "failed" && <button onClick={() => act(() => retryDocument(row.id))}>Send again</button>}
        {confirming ? (
          <>
            <button className="danger" onClick={() => act(() => deleteDocument(row.id))}>
              Delete for good
            </button>
            <button onClick={() => setConfirming(false)}>Keep</button>
          </>
        ) : (
          <button onClick={() => setConfirming(true)}>Delete</button>
        )}
      </span>
      {problem !== null && <span className="problem">{problem}</span>}
    </li>
  );
}

function stateOf(row: UploadSummary): string {
  if (row.state === "queued") {
    return "waiting for a worker";
  }
  if (row.state === "running") {
    return "being read and answered";
  }
  if (row.state === "failed") {
    return `failed: ${row.failure_reason}`;
  }
  return row.status?.replaceAll("_", " ") ?? "";
}

import { useCallback, useEffect, useRef, useState } from "react";

import { ApiError, forgetKey, getDocument, saveKey, savedKey, sessionSignal, uploadPdf, type Upload } from "./api";
import Contracts, { NO_FILTERS, type Filters, type Sent } from "./Contracts";
import Portfolio from "./Portfolio";
import Review from "./Review";
import { failedOutcome, sentOutcome, type Outcome } from "./uploads";

// 20 of a client's 60 requests a minute, while a contract is read and answered.
const SECONDS_BETWEEN_ASKS = 3;

type Place = { view: "contracts" | "portfolio" } | { view: "document"; documentId: string };

function placeInAddress(): Place {
  const query = new URLSearchParams(window.location.search);
  const documentId = query.get("document");
  if (documentId !== null) {
    return { view: "document", documentId };
  }
  return { view: query.get("view") === "portfolio" ? "portfolio" : "contracts" };
}

function addressOf(place: Place): string {
  if (place.view === "document") {
    return `/?document=${encodeURIComponent(place.documentId)}`;
  }
  return place.view === "portfolio" ? "/?view=portfolio" : "/";
}

/** The page: the client's key, then its contracts and portfolio, each contract reviewed beside its PDF. */
export default function App() {
  const [key, setKey] = useState(savedKey);
  const signOut = useCallback(() => {
    forgetKey();
    window.history.replaceState(null, "", "/");
    setKey(null);
  }, []);
  if (key === null) {
    return (
      <Welcome
        onKey={(entered) => {
          saveKey(entered);
          setKey(entered);
        }}
      />
    );
  }
  return <Workspace signOut={signOut} />;
}

// Signing out unmounts all of this client's files, filters and review state together.
function Workspace({ signOut }: { signOut: () => void }) {
  const session = sessionSignal();
  const [place, setPlace] = useState(placeInAddress());
  // Kept here, so a count opened in the portfolio filters the list.
  const [filters, setFilters] = useState<Filters>(NO_FILTERS);
  const [filtersChosen, setFiltersChosen] = useState(0);
  // Kept here, so files go on being sent while a contract is open.
  const [sent, setSent] = useState<Sent[]>([]);
  // One file at a time, across every batch chosen.
  const sending = useRef(Promise.resolve());
  const nextKey = useRef(0);

  useEffect(() => {
    // Back and forward between the views and a document.
    const follow = () => setPlace(placeInAddress());
    window.addEventListener("popstate", follow);
    return () => window.removeEventListener("popstate", follow);
  }, []);

  function go(next: Place) {
    window.history.pushState(null, "", addressOf(next));
    setPlace(next);
    window.scrollTo(0, 0);
  }

  function openDocument(documentId: string) {
    go({ view: "document", documentId });
  }

  function openList(chosen: Filters) {
    setFilters(chosen);
    setFiltersChosen((count) => count + 1);
    go({ view: "contracts" });
  }

  function setOutcome(itemKey: number, outcome: Outcome) {
    setSent((current) => current.map((item) => (item.key === itemKey ? { ...item, outcome } : item)));
  }

  function queue(item: Sent) {
    sending.current = sending.current.then(async () => {
      if (session.aborted) {
        return;
      }
      setOutcome(item.key, { kind: "sending" });
      try {
        const { upload, queued } = await uploadPdf(item.file);
        setOutcome(item.key, sentOutcome(upload.id, queued));
      } catch (error) {
        if (session.aborted) {
          return;
        }
        setOutcome(item.key, failedOutcome(error));
        if (error instanceof ApiError && error.status === 401) {
          signOut();
        }
      }
    });
  }

  function send(files: File[]) {
    const added: Sent[] = files.map((file) => ({ key: nextKey.current++, file, outcome: { kind: "waiting" } }));
    setSent((current) => [...added, ...current]);
    added.forEach(queue);
  }

  function sendAgain(item: Sent) {
    setOutcome(item.key, { kind: "waiting" });
    queue(item);
  }

  const onPortfolio = place.view === "portfolio";
  return (
    <>
      <header className="bar">
        <Wordmark />
        <nav aria-label="Views">
          <a
            href="/"
            aria-current={onPortfolio ? undefined : "page"}
            onClick={(event) => {
              event.preventDefault();
              go({ view: "contracts" });
            }}
          >
            Contracts
          </a>
          <a
            href="/?view=portfolio"
            aria-current={onPortfolio ? "page" : undefined}
            onClick={(event) => {
              event.preventDefault();
              go({ view: "portfolio" });
            }}
          >
            Portfolio
          </a>
        </nav>
        <button className="quiet" onClick={signOut}>
          Forget key
        </button>
      </header>
      {place.view === "contracts" && (
        <Contracts
          key={filtersChosen}
          filters={filters}
          onFilters={setFilters}
          sent={sent}
          onSend={send}
          onSendAgain={sendAgain}
          onOpen={openDocument}
          onRefused={signOut}
        />
      )}
      {place.view === "portfolio" && <Portfolio onOpenList={openList} onRefused={signOut} />}
      {place.view === "document" && (
        <Followed
          key={place.documentId}
          documentId={place.documentId}
          onRefused={signOut}
          onDeleted={() => go({ view: "contracts" })}
        />
      )}
    </>
  );
}

function Wordmark() {
  return (
    <span className="wordmark">
      <span className="wordmark-swipe" aria-hidden="true" />
      Contract review
    </span>
  );
}

/** The first page: what the service does, shown on a sentence of a contract, and the key. */
function Welcome({ onKey }: { onKey: (key: string) => void }) {
  const [entered, setEntered] = useState("");
  return (
    <main className="welcome">
      <section className="welcome-text">
        <Wordmark />
        <h1>Review contract terms beside the original PDF.</h1>
        <p className="lede">
          Send contracts as PDFs. Each is read for 41 fields: the parties, its dates, the governing law and 33 kinds
          of clause. Check the cited passages and correct the answers. A clause can be missed even when all checks pass.
        </p>
        <form
          className="key-form"
          onSubmit={(event) => {
            event.preventDefault();
            onKey(entered.trim());
          }}
        >
          <label htmlFor="key">Your API key</label>
          <div className="key-row">
            <input
              id="key"
              type="password"
              autoComplete="off"
              spellCheck={false}
              value={entered}
              onChange={(event) => setEntered(event.target.value)}
              required
            />
            <button type="submit" className="primary">
              Open your contracts
            </button>
          </div>
          <p className="hint">Kept for this browser tab only, and sent only to this service.</p>
        </form>
      </section>
      <section className="desk welcome-desk" aria-label="An example of an answer and its evidence">
        <figure className="specimen">
          <div className="sheet">
            <p className="sheet-heading">14. Governing law</p>
            <p>
              This Agreement and any dispute arising out of it shall be{" "}
              <mark className="sweep">governed by the laws of the State of New York</mark>, without regard to its
              conflict of laws principles.
            </p>
            <p className="sheet-faded">
              15. Notices. Any notice under this Agreement shall be in writing and delivered by hand or by courier to
              the address set out above.
            </p>
            <span className="folio">7</span>
          </div>
          <figcaption className="annotation">
            <span className="annotation-field">Governing law</span>
            <span className="annotation-value">State of New York</span>
            <span className="annotation-where">Quoted from page 7</span>
          </figcaption>
        </figure>
      </section>
    </main>
  );
}

/** Asks for the document's state until it is answered, then shows it for review. */
function Followed({
  documentId,
  onRefused,
  onDeleted,
}: {
  documentId: string;
  onRefused: () => void;
  onDeleted: () => void;
}) {
  const [upload, setUpload] = useState<Upload | null>(null);
  const [problem, setProblem] = useState<string | null>(null);

  const ended = upload !== null && (upload.state === "succeeded" || upload.state === "failed");

  useEffect(() => {
    if (ended) {
      return;
    }
    let stopped = false;
    let timer: number | undefined;
    async function ask() {
      let waitSeconds = SECONDS_BETWEEN_ASKS;
      try {
        const asked = await getDocument(documentId);
        if (stopped) {
          return;
        }
        setUpload(asked);
        setProblem(null);
      } catch (error) {
        if (stopped) {
          return;
        }
        if (error instanceof ApiError && error.status === 401) {
          onRefused();
          return;
        }
        if (error instanceof ApiError && error.status === 404) {
          setProblem(error.message);
          return;
        }
        setProblem(reasonOf(error));
        if (error instanceof ApiError && error.retryAfter !== null) {
          waitSeconds = error.retryAfter;
        }
      }
      timer = window.setTimeout(ask, waitSeconds * 1000);
    }
    ask();
    return () => {
      stopped = true;
      window.clearTimeout(timer);
    };
  }, [documentId, ended, onRefused]);

  if (upload === null) {
    return <p className="waiting-note">{problem ?? "Opening the contract…"}</p>;
  }
  if (upload.state === "failed") {
    return (
      <p className="waiting-note">
        <span className="file-name">{upload.file_name}</span> could not be answered: {upload.failure_reason}
      </p>
    );
  }
  if (upload.state !== "succeeded" || upload.record === null) {
    return (
      <p className="waiting-note">
        <span className="file-name">{upload.file_name}</span>{" "}
        {upload.state === "queued" ? "is waiting for a worker" : "is being read and answered"}. This page follows it.
        {problem !== null && <span className="problem"> {problem}</span>}
      </p>
    );
  }
  return <Review upload={upload} onChange={setUpload} onDeleted={onDeleted} />;
}

function reasonOf(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  return "The service could not be reached.";
}

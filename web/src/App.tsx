import { useCallback, useEffect, useRef, useState } from "react";

import { ApiError, forgetKey, getDocument, saveKey, savedKey, uploadPdf, type Upload } from "./api";
import Contracts, { type Sent } from "./Contracts";
import Review from "./Review";
import { failedOutcome, sentOutcome, type Outcome } from "./uploads";

// 20 of a client's 60 requests a minute, while a contract is read and answered.
const SECONDS_BETWEEN_ASKS = 3;

function documentInAddress(): string | null {
  return new URLSearchParams(window.location.search).get("document");
}

/** The page: the client's key, then its contracts, each one reviewed beside its PDF. */
export default function App() {
  const [key, setKey] = useState(savedKey());
  const [documentId, setDocumentId] = useState(documentInAddress());
  // Kept here, so files go on being sent while a contract is open.
  const [sent, setSent] = useState<Sent[]>([]);
  // One file at a time, across every batch chosen.
  const sending = useRef(Promise.resolve());
  const nextKey = useRef(0);

  useEffect(() => {
    // Back and forward between an upload and its document.
    const follow = () => setDocumentId(documentInAddress());
    window.addEventListener("popstate", follow);
    return () => window.removeEventListener("popstate", follow);
  }, []);

  function open(id: string | null) {
    window.history.pushState(null, "", id === null ? "/" : `/?document=${encodeURIComponent(id)}`);
    setDocumentId(id);
  }

  // The same function on every render, so what depends on it is not started again.
  const signOut = useCallback(() => {
    forgetKey();
    setKey(null);
  }, []);

  function setOutcome(itemKey: number, outcome: Outcome) {
    setSent((current) => current.map((item) => (item.key === itemKey ? { ...item, outcome } : item)));
  }

  function queue(item: Sent) {
    sending.current = sending.current.then(async () => {
      setOutcome(item.key, { kind: "sending" });
      try {
        const { upload, queued } = await uploadPdf(item.file);
        setOutcome(item.key, sentOutcome(upload.id, queued));
      } catch (error) {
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

  if (key === null) {
    return (
      <KeyForm
        onKey={(entered) => {
          saveKey(entered);
          setKey(entered);
        }}
      />
    );
  }
  return (
    <>
      <header>
        <strong>Contract review</strong>
        {documentId !== null && <button onClick={() => open(null)}>All contracts</button>}
        <button onClick={signOut}>Forget key</button>
      </header>
      {documentId === null ? (
        <Contracts sent={sent} onSend={send} onSendAgain={sendAgain} onOpen={open} onRefused={signOut} />
      ) : (
        <Followed key={documentId} documentId={documentId} onRefused={signOut} onDeleted={() => open(null)} />
      )}
    </>
  );
}

function KeyForm({ onKey }: { onKey: (key: string) => void }) {
  const [entered, setEntered] = useState("");
  return (
    <form
      className="panel"
      onSubmit={(event) => {
        event.preventDefault();
        onKey(entered.trim());
      }}
    >
      <label>
        Your API key
        <input
          type="password"
          autoComplete="off"
          value={entered}
          onChange={(event) => setEntered(event.target.value)}
          required
        />
      </label>
      <p className="note">Kept for this tab only, and sent only to this service.</p>
      <button type="submit">Use key</button>
    </form>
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
    return <p className="panel">{problem ?? "Loading…"}</p>;
  }
  if (upload.state === "failed") {
    return (
      <p className="panel problem">
        {upload.file_name} could not be answered: {upload.failure_reason}
      </p>
    );
  }
  if (upload.state !== "succeeded" || upload.record === null) {
    return (
      <p className="panel">
        {upload.file_name}: {upload.state === "queued" ? "waiting for a worker" : "being read and answered"}…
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

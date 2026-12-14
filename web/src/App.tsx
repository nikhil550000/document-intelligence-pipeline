import { useEffect, useState } from "react";

import { ApiError, forgetKey, getDocument, saveKey, savedKey, uploadPdf, type Upload } from "./api";
import Review from "./Review";

// 20 of a client's 60 requests a minute, while a contract is read and answered.
const SECONDS_BETWEEN_ASKS = 3;

function documentInAddress(): string | null {
  return new URLSearchParams(window.location.search).get("document");
}

/** The page: the client's key, then one PDF uploaded, followed, and reviewed. */
export default function App() {
  const [key, setKey] = useState(savedKey());
  const [documentId, setDocumentId] = useState(documentInAddress());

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

  function signOut() {
    forgetKey();
    setKey(null);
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
        {documentId !== null && <button onClick={() => open(null)}>Upload another PDF</button>}
        <button onClick={signOut}>Forget key</button>
      </header>
      {documentId === null ? (
        <UploadForm onUploaded={(upload) => open(upload.id)} onRefused={signOut} />
      ) : (
        <Followed key={documentId} documentId={documentId} onRefused={signOut} />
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

function UploadForm({
  onUploaded,
  onRefused,
}: {
  onUploaded: (upload: Upload) => void;
  onRefused: () => void;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [sending, setSending] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);

  async function send() {
    if (file === null) {
      return;
    }
    setSending(true);
    setProblem(null);
    try {
      onUploaded(await uploadPdf(file));
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        onRefused();
        return;
      }
      setProblem(reasonOf(error));
      setSending(false);
    }
  }

  return (
    <form
      className="panel"
      onSubmit={(event) => {
        event.preventDefault();
        send();
      }}
    >
      <label>
        A contract as a PDF
        <input
          type="file"
          accept="application/pdf"
          onChange={(event) => setFile(event.target.files?.[0] ?? null)}
        />
      </label>
      <button type="submit" disabled={file === null || sending}>
        {sending ? "Uploading…" : "Upload"}
      </button>
      {problem !== null && <p className="problem">{problem}</p>}
    </form>
  );
}

/** Asks for the document's state until it is answered, then shows it for review. */
function Followed({ documentId, onRefused }: { documentId: string; onRefused: () => void }) {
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
  return <Review upload={upload} onChange={setUpload} />;
}

function reasonOf(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  return "The service could not be reached.";
}

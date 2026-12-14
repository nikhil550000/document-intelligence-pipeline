/** The service's API, called with the client's key. */

export type Quote = { text: string; page: number | null };

/** One field's answer: its quotes, and its value under one of three names. */
export type Answer = {
  evidence: Quote[];
  value?: unknown;
  present?: boolean;
  names?: string[];
};

export type Flag = { field: string | null; rule: string; message: string };

/** The file, and what read and answered it. */
export type Source = {
  pdf_sha256: string;
  run_id: string;
  parser: string;
  parser_version: string | null;
  model: string;
  prompt_version: string;
  code_sha256: string | null;
  git_commit: string;
};

/** One correction of a field, oldest first. */
export type CorrectionMade = { field: string; model_value: unknown; corrected_value: unknown; made_at: string };

export type Upload = {
  id: string;
  file_name: string;
  uploaded_at: string;
  state: "queued" | "running" | "succeeded" | "failed";
  failure_reason: string | null;
  status: string | null;
  record: Record<string, Answer> | null;
  flagged: Flag[];
  corrected: string[];
  model_answers: Record<string, unknown>;
  source: Source | null;
  corrections: CorrectionMade[];
};

/** One line of the client's list of documents. */
export type UploadSummary = {
  id: string;
  file_name: string;
  uploaded_at: string;
  state: Upload["state"];
  status: string | null;
  failure_reason: string | null;
};

export type DocumentPage = { documents: UploadSummary[]; next_after: string | null };

export type ClauseCount = { clause: string; contracts: number };

/** A client's portfolio in numbers, each read from the current values. */
export type Totals = {
  // Documents with a record: the denominator of every clause count.
  contracts: number;
  clauses: ClauseCount[];
  documents: number;
  states: Record<Upload["state"], number>;
  statuses: Record<string, number>;
  expirations: { years: { year: number; contracts: number }[]; perpetual: number; none: number };
};

/** A refusal from the API, with its status and its reason in words. */
export class ApiError extends Error {
  status: number;
  // Seconds to wait before asking again, when the API says so.
  retryAfter: number | null;

  constructor(status: number, message: string, retryAfter: number | null) {
    super(message);
    this.status = status;
    this.retryAfter = retryAfter;
  }
}

// For this tab only: kept through a reload, gone when the tab is closed.
const KEY_NAME = "docintel-key";
let session = new AbortController();

export function sessionSignal(): AbortSignal {
  return session.signal;
}

export function savedKey(): string | null {
  return sessionStorage.getItem(KEY_NAME);
}

export function saveKey(key: string): void {
  sessionStorage.setItem(KEY_NAME, key);
}

export function forgetKey(): void {
  session.abort();
  session = new AbortController();
  sessionStorage.removeItem(KEY_NAME);
}

/** Sends a request with the key in its header, never in the address. */
async function send(path: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers);
  headers.set("Authorization", `Bearer ${savedKey() ?? ""}`);
  const response = await fetch(path, { ...init, headers, signal: session.signal });
  if (!response.ok) {
    throw new ApiError(response.status, await reasonOf(response), retryAfterOf(response));
  }
  return response;
}

async function reasonOf(response: Response): Promise<string> {
  try {
    const body = await response.json();
    // The API's own refusals give their reason as text; a malformed request, a list.
    if (typeof body.detail === "string") {
      return body.detail;
    }
  } catch {
    // Not JSON: a proxy's answer, as when the API is down.
  }
  return `The service did not answer (${response.status}).`;
}

function retryAfterOf(response: Response): number | null {
  const header = response.headers.get("Retry-After");
  return header === null ? null : Number(header);
}

/** Sends a PDF. `queued` is false when the same file was uploaded before. */
export async function uploadPdf(file: File): Promise<{ upload: Upload; queued: boolean }> {
  const form = new FormData();
  form.append("file", file);
  const response = await send("/v1/documents", { method: "POST", body: form });
  return { upload: await response.json(), queued: response.status === 202 };
}

/** A page of the client's documents matching the filters, starting after `after`. */
export async function listDocuments(filters: Record<string, string>, after: string | null): Promise<DocumentPage> {
  const query = new URLSearchParams(filters);
  if (after !== null) {
    query.set("after", after);
  }
  const response = await send(`/v1/documents?${query}`);
  return response.json();
}

export async function readTotals(): Promise<Totals> {
  const response = await send("/v1/analytics/clauses");
  return response.json();
}

/** Every contract matching the filters, as a CSV of their current values. */
export async function exportCsv(filters: Record<string, string>): Promise<Blob> {
  const response = await send(`/v1/documents.csv?${new URLSearchParams(filters)}`);
  return response.blob();
}

export async function retryDocument(id: string): Promise<Upload> {
  const response = await send(`/v1/documents/${encodeURIComponent(id)}/retry`, { method: "POST" });
  return response.json();
}

export async function deleteDocument(id: string): Promise<void> {
  await send(`/v1/documents/${encodeURIComponent(id)}`, { method: "DELETE" });
}

export async function getDocument(id: string): Promise<Upload> {
  const response = await send(`/v1/documents/${encodeURIComponent(id)}`);
  return response.json();
}

export async function getPdf(id: string): Promise<Blob> {
  const response = await send(`/v1/documents/${encodeURIComponent(id)}/pdf`);
  return response.blob();
}

/** Sends a reviewer's value for a field; the model's own value confirms it. */
export async function correctField(id: string, field: string, value: unknown): Promise<Upload> {
  const response = await send(
    `/v1/documents/${encodeURIComponent(id)}/fields/${encodeURIComponent(field)}`,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ value }),
    },
  );
  return response.json();
}

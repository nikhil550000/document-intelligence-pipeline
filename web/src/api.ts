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

export function savedKey(): string | null {
  return sessionStorage.getItem(KEY_NAME);
}

export function saveKey(key: string): void {
  sessionStorage.setItem(KEY_NAME, key);
}

export function forgetKey(): void {
  sessionStorage.removeItem(KEY_NAME);
}

/** Sends a request with the key in its header, never in the address. */
async function send(path: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers);
  headers.set("Authorization", `Bearer ${savedKey() ?? ""}`);
  const response = await fetch(path, { ...init, headers });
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
    // Not JSON, as from a proxy with the API down.
  }
  return `The request was refused (${response.status}).`;
}

function retryAfterOf(response: Response): number | null {
  const header = response.headers.get("Retry-After");
  return header === null ? null : Number(header);
}

export async function uploadPdf(file: File): Promise<Upload> {
  const form = new FormData();
  form.append("file", file);
  const response = await send("/v1/documents", { method: "POST", body: form });
  return response.json();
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

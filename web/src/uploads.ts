/** What became of a file sent from this page, and whether it may be sent again. */

import { ApiError } from "./api";

export type Outcome =
  | { kind: "waiting" }
  | { kind: "sending" }
  // A new document, its job queued.
  | { kind: "queued"; documentId: string }
  // The same file was uploaded before: the server answers with that document.
  | { kind: "already"; documentId: string }
  // Refused for what the file is, so sending it again would be refused again.
  | { kind: "refused"; reason: string }
  // It did not get through, for a reason that can pass: it may be sent again.
  | { kind: "unsent"; reason: string; waitSeconds: number | null };

export function sentOutcome(documentId: string, queued: boolean): Outcome {
  return queued ? { kind: "queued", documentId } : { kind: "already", documentId };
}

/** Sorts a failed send: a passing cause may be tried again, a refusal of the file not. */
export function failedOutcome(error: unknown): Outcome {
  if (!(error instanceof ApiError)) {
    return { kind: "unsent", reason: "The service could not be reached.", waitSeconds: null };
  }
  // A limit, no service run open, or the server's own failure.
  if (error.status === 429 || error.status >= 500) {
    return { kind: "unsent", reason: error.message, waitSeconds: error.retryAfter };
  }
  return { kind: "refused", reason: error.message };
}

/** The outcome in a few words, for the file's row. */
export function describe(outcome: Outcome): string {
  switch (outcome.kind) {
    case "waiting":
      return "waiting to be sent";
    case "sending":
      return "sending…";
    case "queued":
      return "uploaded";
    case "already":
      return "already uploaded: the same file was sent before";
    case "refused":
      return `refused: ${outcome.reason}`;
    case "unsent": {
      const wait = outcome.waitSeconds === null ? "" : ` Try again in ${outcome.waitSeconds} s.`;
      return `not sent: ${outcome.reason}${wait}`;
    }
  }
}

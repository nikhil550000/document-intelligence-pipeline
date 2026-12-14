import { describe as group, expect, it } from "vitest";

import { ApiError } from "./api";
import { describe, failedOutcome, sentOutcome } from "./uploads";

group("an upload's outcome", () => {
  it("tells a new document from a file uploaded before", () => {
    expect(sentOutcome("d1", true)).toEqual({ kind: "queued", documentId: "d1" });
    expect(sentOutcome("d1", false)).toEqual({ kind: "already", documentId: "d1" });
  });

  it("does not offer a file refused for what it is again", () => {
    for (const status of [413, 415]) {
      const outcome = failedOutcome(new ApiError(status, "The file does not open as a PDF.", null));
      expect(outcome).toEqual({ kind: "refused", reason: "The file does not open as a PDF." });
    }
  });

  it("offers a file that did not get through again, after the wait given", () => {
    expect(failedOutcome(new ApiError(429, "The daily upload limit is reached.", 3600))).toEqual({
      kind: "unsent",
      reason: "The daily upload limit is reached.",
      waitSeconds: 3600,
    });
    for (const status of [500, 502, 503]) {
      expect(failedOutcome(new ApiError(status, "No service run.", null)).kind).toBe("unsent");
    }
    expect(failedOutcome(new TypeError("Failed to fetch"))).toEqual({
      kind: "unsent",
      reason: "The service could not be reached.",
      waitSeconds: null,
    });
  });

  it("says when to try again", () => {
    expect(describe({ kind: "unsent", reason: "The daily upload limit is reached.", waitSeconds: 60 })).toBe(
      "not sent: The daily upload limit is reached. Try again in 60 s.",
    );
  });
});

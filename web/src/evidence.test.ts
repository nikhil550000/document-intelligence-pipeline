import { describe, expect, it } from "vitest";

import { comparable, findQuote, markedHtml } from "./evidence";

describe("findQuote", () => {
  it("marks a quote split across pieces, ignoring case, spaces and punctuation", () => {
    const pages = [
      {
        pageNumber: 7,
        pieces: ["12. Governing Law. This Agreement shall be", "governed by the laws of", "the State of New York."],
      },
    ];

    const finding = findQuote("this agreement shall be governed by the laws of the State of New-York", pages);

    expect(finding).toEqual({
      kind: "marked",
      marks: [
        { pageNumber: 7, piece: 0, start: 19, end: 42 },
        { pageNumber: 7, piece: 1, start: 0, end: 23 },
        { pageNumber: 7, piece: 2, start: 0, end: 21 },
      ],
    });
  });

  it("follows a quote onto the next page", () => {
    const pages = [
      { pageNumber: 3, pieces: ["Neither party may assign"] },
      { pageNumber: 4, pieces: ["this Agreement without consent.", "Page 4"] },
    ];

    const finding = findQuote("may assign this Agreement", pages);
    expect(findQuote("this Agreement without consent", pages)).toEqual({ kind: "unmarked" });

    expect(finding).toEqual({
      kind: "marked",
      marks: [
        { pageNumber: 3, piece: 0, start: 14, end: 24 },
        { pageNumber: 4, piece: 0, start: 0, end: 14 },
      ],
    });
  });

  it("reads a ligature as its letters", () => {
    const finding = findQuote("confidential", [{ pageNumber: 1, pieces: ["conﬁdential"] }]);

    expect(finding).toEqual({
      kind: "marked",
      marks: [{ pageNumber: 1, piece: 0, start: 0, end: 11 }],
    });
  });

  it("calls a page without text a scan", () => {
    const pages = [{ pageNumber: 1, pieces: [] }, { pageNumber: 2, pieces: ["Some text"] }];

    expect(findQuote("Some text", pages)).toEqual({ kind: "scanned" });
    expect(findQuote("Some text", [{ pageNumber: 1, pieces: ["  ", "\n"] }])).toEqual({
      kind: "scanned",
    });
  });

  it("does not mark a quote whose letters are not on the page", () => {
    const pages = [{ pageNumber: 2, pieces: ["The term is five years."] }];

    // A letter read differently, as the server allows and the page does not show.
    expect(findQuote("The term is flve years", pages)).toEqual({ kind: "unmarked" });
    expect(findQuote("...", pages)).toEqual({ kind: "unmarked" });
  });
});

describe("markedHtml", () => {
  it("marks the letters found and writes the rest as text, never as HTML", () => {
    const html = markedHtml("<script>alert(1)</script> & more", [{ pageNumber: 1, piece: 0, start: 8, end: 16 }]);

    expect(html).toBe("&lt;script&gt;<mark>alert(1)</mark>&lt;/script&gt; &amp; more");
  });
});

describe("comparable", () => {
  it("keeps letters and digits of any alphabet", () => {
    expect(comparable("Section 9.1 (a), Zürich")).toBe("section91azürich");
  });
});

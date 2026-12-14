/** Finding a quote in a page's text, and marking the letters found. */

/** The text of one page, as the pieces the PDF reader lays over it. */
export type PageText = { pageNumber: number; pieces: string[] };

/** The letters of one piece to mark, from `start` up to `end`. */
export type Mark = { pageNumber: number; piece: number; start: number; end: number };

export type Finding =
  | { kind: "marked"; marks: Mark[] }
  // The page has no text over it: an image, as a scan is.
  | { kind: "scanned" }
  // The page has text, but not the quote's letters in that order.
  | { kind: "unmarked" };

type Letter = { pageNumber: number; piece: number; offset: number; length: number };

/** Keeps letters and digits in lower case, as the server does when it checks a quote. */
export function comparable(text: string): string {
  const letters = text.normalize("NFKC").toLowerCase().match(/[\p{L}\p{N}]/gu);
  return letters === null ? "" : letters.join("");
}

/**
 * Looks for the quote in its page and the pages after it, which it may run into.
 *
 * Spaces, punctuation and case are ignored, as a PDF breaks its text into pieces
 * that do not keep them as written.
 */
export function findQuote(quote: string, pages: PageText[]): Finding {
  const firstPage = pages[0].pieces.join("");
  if (comparable(firstPage) === "") {
    return { kind: "scanned" };
  }

  let joined = "";
  const letters: Letter[] = [];
  for (const page of pages) {
    page.pieces.forEach((piece, pieceIndex) => {
      // Character by character, to know where in the piece each kept letter is.
      let offset = 0;
      for (const character of piece) {
        const kept = comparable(character);
        joined += kept;
        for (let i = 0; i < kept.length; i++) {
          letters.push({
            pageNumber: page.pageNumber,
            piece: pieceIndex,
            offset,
            length: character.length,
          });
        }
        offset += character.length;
      }
    });
  }

  const wanted = comparable(quote);
  const start = joined.indexOf(wanted);
  // An empty quote would be found everywhere.
  if (wanted === "" || start === -1 || letters[start].pageNumber !== pages[0].pageNumber) {
    return { kind: "unmarked" };
  }

  const marks: Mark[] = [];
  for (const letter of letters.slice(start, start + wanted.length)) {
    const last = marks.at(-1);
    const end = letter.offset + letter.length;
    if (last && last.pageNumber === letter.pageNumber && last.piece === letter.piece) {
      last.end = end;
    } else {
      marks.push({
        pageNumber: letter.pageNumber,
        piece: letter.piece,
        start: letter.offset,
        end,
      });
    }
  }
  return { kind: "marked", marks };
}

/** Writes a piece of text as HTML, with its marked letters inside `<mark>`. */
export function markedHtml(text: string, marks: Mark[]): string {
  let html = "";
  let position = 0;
  for (const mark of marks) {
    html += escapeHtml(text.slice(position, mark.start));
    html += `<mark>${escapeHtml(text.slice(mark.start, mark.end))}</mark>`;
    position = mark.end;
  }
  return html + escapeHtml(text.slice(position));
}

/** Contract text is never read as HTML, so `<script>` in a PDF stays text. */
function escapeHtml(text: string): string {
  return text
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

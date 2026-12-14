// Exercise the built client with local fixtures. No service, keys or model calls.
import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import { chromium } from "playwright";
import { preview } from "vite";

let server, browser;
before(async () => {
  server = await preview({ preview: { host: "127.0.0.1", port: 0 } });
  browser = await chromium.launch({ channel: process.env.BROWSER_CHANNEL ?? "chrome" });
});
after(async () => {
  await browser?.close();
  await server?.close();
});

async function open(t, documents) {
  const page = await browser.newPage();
  t.after(() => page.close());
  page.setDefaultTimeout(5000);
  await page.route("**/v1/**", (route) => {
    const url = new URL(route.request().url());
    if (url.pathname === "/v1/analytics/clauses") return route.fulfill({ json: { clauses: [] } });
    return documents(route, url);
  });
  await page.goto(server.resolvedUrls.local[0]);
  return page;
}

async function enter(page, key) {
  await page.getByLabel("Your API key").fill(key);
  await page.getByText("Open your contracts").click();
  await page.getByText("Forget key").waitFor();
}

test("switching clients discards pending files and starts a fresh queue", { timeout: 15000 }, async (t) => {
  const sent = [];
  const first = Promise.withResolvers();
  const page = await open(t, (route) => {
    const req = route.request();
    if (req.method() === "GET") return route.fulfill({ json: { documents: [], next_after: null } });
    sent.push([req.headers().authorization, req.postDataBuffer().toString().match(/filename="([^"]+)"/)[1]]);
    if (sent.length === 1) return first.resolve(); // Keep it in flight until sign-out.
    return route.fulfill({ status: 202, json: { id: "new", state: "queued" } });
  });
  async function upload(...names) {
    await page.locator('input[type="file"]').setInputFiles(
      names.map((name) => ({ name, mimeType: "application/pdf", buffer: Buffer.from("%PDF-1.4") })),
    );
  }
  await enter(page, "A");
  await upload("one.pdf", "two.pdf");
  await first.promise;
  await page.getByText("Forget key").click();
  await enter(page, "B");
  assert.equal(await page.getByText("two.pdf").count(), 0);
  const done = page.waitForResponse((response) => response.status() === 202);
  await upload("three.pdf");
  await done;
  assert.deepEqual(sent, [["Bearer A", "one.pdf"], ["Bearer B", "three.pdf"]]);
});

const row = { id: "sample", file_name: "sample.pdf", uploaded_at: "2026-01-01", state: "succeeded", status: "reviewed" };

test("confirmation replaces the previous correction in the editor", async (t) => {
  const doc = {
    ...row, flagged: [], corrected: ["governing_law"], corrections: [], source: null,
    record: { governing_law: { value: "Texas", evidence: [] } }, model_answers: { governing_law: "Ohio" },
  };
  const page = await open(t, (route, url) => {
    if (url.pathname.endsWith("/documents")) return route.fulfill({ json: { documents: [row], next_after: null } });
    if (url.pathname.endsWith("/pdf")) return route.fulfill({ status: 404 });
    if (route.request().method() === "PATCH") doc.record.governing_law.value = route.request().postDataJSON().value;
    return route.fulfill({ json: doc });
  });
  await enter(page, "A");
  await page.getByText(row.file_name).click();
  await page.getByText("Governing law").click();
  const editor = page.getByLabel("Value", { exact: true });
  assert.equal(await editor.inputValue(), "Texas");
  await page.getByText("Confirm the model's answer").click();
  await page.getByText("confirmed", { exact: true }).waitFor();
  assert.equal(await editor.inputValue(), "Ohio");
});

test("polling waits for the server and scales with visible pages", async (t) => {
  let requests = 0;
  const page = await open(t, (route, url) => {
    if (++requests === 1) return route.fulfill({ status: 429, headers: { "Retry-After": "30" }, json: { detail: "Wait" } });
    const id = url.searchParams.get("after") ?? "first";
    return route.fulfill({ json: { documents: [{ ...row, id, file_name: id, state: "queued" }], next_after: "second" } });
  });
  await page.clock.install({ time: new Date("2026-01-01T12:00:00Z") });
  await page.clock.pauseAt(new Date("2026-01-01T12:01:00Z"));
  await enter(page, "A");
  await page.getByText("Wait", { exact: true }).waitFor();
  await page.clock.fastForward(25000);
  assert.equal(requests, 1);
  await page.clock.fastForward(5000);
  await page.getByText("Show more").click();
  await page.getByText("second", { exact: true }).waitFor();
  await page.clock.fastForward(5100);
  assert.equal(requests, 4);
  const next = page.waitForResponse("**/v1/documents?after=second");
  await page.clock.fastForward(1000);
  await next;
  assert.equal(requests, 6);
});

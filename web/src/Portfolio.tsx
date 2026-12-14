import { useEffect, useState } from "react";

import { ApiError, readTotals, type Totals } from "./api";
import { NO_FILTERS, clauseName, type Filters } from "./Contracts";

type Segment = { label: string; count: number; tone: string; filters: Filters };

/** The client's portfolio in numbers. Every count opens the contracts behind it. */
export default function Portfolio({
  onOpenList,
  onRefused,
}: {
  onOpenList: (filters: Filters) => void;
  onRefused: () => void;
}) {
  const [totals, setTotals] = useState<Totals | null>(null);
  const [problem, setProblem] = useState<string | null>(null);

  useEffect(() => {
    let current = true;
    readTotals().then(
      (read) => current && setTotals(read),
      (error) => {
        if (!current) {
          return;
        }
        if (error instanceof ApiError && error.status === 401) {
          onRefused();
          return;
        }
        setProblem(error instanceof ApiError ? error.message : "The service could not be reached.");
      },
    );
    return () => {
      current = false;
    };
  }, [onRefused]);

  if (totals === null) {
    return <p className="waiting-note">{problem ?? "Counting your contracts…"}</p>;
  }

  function open(chosen: Filters) {
    onOpenList({ ...NO_FILTERS, ...chosen });
  }

  const segments: Segment[] = [
    { label: "Needs review", count: totals.statuses.needs_review ?? 0, tone: "review", filters: { status: "needs_review" } },
    { label: "Reviewed", count: totals.statuses.reviewed ?? 0, tone: "reviewed", filters: { status: "reviewed" } },
    { label: "Answered, nothing flagged", count: totals.statuses.valid ?? 0, tone: "answered", filters: { status: "valid" } },
    { label: "Waiting", count: totals.states.queued, tone: "waiting", filters: { state: "queued" } },
    { label: "Being read", count: totals.states.running, tone: "running", filters: { state: "running" } },
    { label: "Failed", count: totals.states.failed, tone: "failed", filters: { state: "failed" } },
  ];
  const unresolved = totals.states.queued + totals.states.running + totals.states.failed;

  return (
    <main className="portfolio">
      <header className="portfolio-head">
        <h1>Portfolio</h1>
        <p className="lede">
          {totals.documents} {totals.documents === 1 ? "contract" : "contracts"} uploaded. {totals.contracts} answered
          {unresolved > 0 && <>, {unresolved} not yet or not at all</>}. Each number opens the contracts behind it.
        </p>
      </header>

      {totals.documents === 0 ? (
        <p className="empty">No contracts yet. Add some on the Contracts page and their numbers appear here.</p>
      ) : (
        <>
          <Ledger segments={segments} total={totals.documents} onOpen={open} />
          <div className="portfolio-grid">
            <ClauseIndex totals={totals} onOpen={open} />
            <Expirations totals={totals} onOpen={open} />
          </div>
        </>
      )}
    </main>
  );
}

/** Every document in one bar, by where it is: answered, in review, waiting or failed. */
function Ledger({ segments, total, onOpen }: { segments: Segment[]; total: number; onOpen: (filters: Filters) => void }) {
  const shown = segments.filter((segment) => segment.count > 0);
  return (
    <section className="ledger" aria-labelledby="ledger-heading">
      <h2 id="ledger-heading">Where every contract is</h2>
      <div className="ledger-bar" aria-hidden="true">
        {shown.map((segment) => (
          <span
            key={segment.label}
            className={`ledger-part tone-${segment.tone}`}
            style={{ flexGrow: segment.count }}
            title={`${segment.label}: ${segment.count} of ${total}`}
          />
        ))}
      </div>
      <ul className="ledger-keys">
        {segments.map((segment) => (
          <li key={segment.label}>
            <button
              className="ledger-key"
              disabled={segment.count === 0}
              onClick={() => onOpen(segment.filters)}
              aria-label={`${segment.label}: ${segment.count}. Open the list.`}
            >
              <span className={`swatch tone-${segment.tone}`} aria-hidden="true" />
              <span className="ledger-count">{segment.count}</span>
              <span className="ledger-label">{segment.label}</span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}

/** How many answered contracts have each clause, most common first. */
function ClauseIndex({ totals, onOpen }: { totals: Totals; onOpen: (filters: Filters) => void }) {
  const clauses = [...totals.clauses].sort(
    (first, second) => second.contracts - first.contracts || first.clause.localeCompare(second.clause),
  );
  const unanswered = totals.documents - totals.contracts;
  return (
    <section className="clause-index" aria-labelledby="clauses-heading">
      <h2 id="clauses-heading">Clauses found</h2>
      <p className="hint">
        In how many of the {totals.contracts} answered contracts each clause is present.
        {unanswered > 0 && ` The ${unanswered} not answered count neither way.`}
      </p>
      <ol>
        {clauses.map((count) => {
          const share = totals.contracts === 0 ? 0 : count.contracts / totals.contracts;
          return (
            <li key={count.clause}>
              <button
                className="clause-row"
                disabled={count.contracts === 0}
                onClick={() => onOpen({ clause: count.clause })}
                title={`${clauseName(count.clause)}: ${count.contracts} of ${totals.contracts} answered contracts`}
              >
                <span className="clause-name">{clauseName(count.clause)}</span>
                <span className="clause-track" aria-hidden="true">
                  <span className="clause-fill" style={{ width: `${share * 100}%` }} />
                </span>
                <span className="clause-count">{count.contracts}</span>
              </button>
            </li>
          );
        })}
      </ol>
    </section>
  );
}

/** When the answered contracts' initial terms end, year by year, with no gap left out. */
function Expirations({ totals, onOpen }: { totals: Totals; onOpen: (filters: Filters) => void }) {
  const byYear = new Map(totals.expirations.years.map((count) => [count.year, count.contracts]));
  const thisYear = new Date().getFullYear();
  const years: number[] = [];
  if (byYear.size > 0) {
    const first = Math.min(...byYear.keys());
    const last = Math.max(...byYear.keys());
    for (let year = first; year <= last; year++) {
      years.push(year);
    }
  }
  const highest = Math.max(1, ...byYear.values());
  return (
    <section className="expirations" aria-labelledby="expirations-heading">
      <h2 id="expirations-heading">When initial terms end</h2>
      <p className="hint">The end of the first term as the contract states it, not a renewal deadline.</p>
      {years.length > 0 && (
        <>
          <div className="year-chart" role="list">
            {years.map((year) => {
              const count = byYear.get(year) ?? 0;
              const tense = year < thisYear ? "ended" : "ahead";
              return (
                <div key={year} role="listitem" className="year">
                  <button
                    className={`year-bar ${tense}`}
                    disabled={count === 0}
                    onClick={() => onOpen({ expiring_from: `${year}-01-01`, expiring_before: `${year + 1}-01-01` })}
                    title={`${count} ending in ${year}`}
                    aria-label={`${year}: ${count}. Open the list.`}
                  >
                    {count > 0 && <span className="year-count">{count}</span>}
                    <span className="year-fill" style={{ height: `${(count / highest) * 100}%` }} />
                  </button>
                  <span className={year % 5 === 0 || years.length <= 12 ? "year-label" : "year-label minor"}>
                    {year}
                  </span>
                </div>
              );
            })}
          </div>
          <p className="year-legend">
            <span className="swatch ended" aria-hidden="true" /> Before {thisYear}
            <span className="swatch ahead" aria-hidden="true" /> {thisYear} or later
          </p>
        </>
      )}
      <ul className="term-others">
        <li>
          <button disabled={totals.expirations.perpetual === 0} onClick={() => onOpen({ expiration: "perpetual" })}>
            <span className="ledger-count">{totals.expirations.perpetual}</span> perpetual
          </button>
        </li>
        <li>
          <button disabled={totals.expirations.none === 0} onClick={() => onOpen({ expiration: "none" })}>
            <span className="ledger-count">{totals.expirations.none}</span> with no end stated
          </button>
        </li>
      </ul>
    </section>
  );
}

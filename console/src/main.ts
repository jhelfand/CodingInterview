import { formatMoney, formatRisk, riskBand, summarize, type QueueRow } from "./format";

const rowsEl = document.querySelector<HTMLTableSectionElement>("#rows")!;
const statsEl = document.querySelector<HTMLElement>("#stats")!;

// Escape anything that came from the API before it goes into HTML.
function esc(value: unknown): string {
  return String(value).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
}

function renderStats(rows: QueueRow[]): void {
  const { count, avgRisk, declines } = summarize(rows);
  statsEl.innerHTML = `
    <div class="stat"><b>${count}</b><span>Payments in queue</span></div>
    <div class="stat"><b>${formatRisk(avgRisk)}</b><span>Average risk</span></div>
    <div class="stat"><b>${declines}</b><span>Auto-declined (sanctions)</span></div>`;
}

function renderRows(rows: QueueRow[]): void {
  rowsEl.innerHTML = rows
    .map((r) => {
      const band = riskBand(r.risk);
      const rules = r.rules_triggered.map((id) => `<span class="rule">${esc(id)}</span>`).join("") || "—";
      return `<tr data-id="${esc(r.payment_id)}">
        <td class="mono">${esc(r.payment_id)}</td>
        <td>${esc(r.counterparty)}${r.cross_border ? " · cross-border" : ""}</td>
        <td class="num">${formatMoney(r.amount)}</td>
        <td><span class="pill ${band}">${formatRisk(r.risk)}</span></td>
        <td>${rules}</td>
        <td class="decision ${esc(r.decision)}">${esc(r.decision)}</td>
        <td><button data-action="clear">Clear</button> <button data-action="escalate">Escalate</button></td>
      </tr>`;
    })
    .join("");
}

// Analyst actions are local to this demo view: no write-back to the API.
rowsEl.addEventListener("click", (e) => {
  const btn = (e.target as HTMLElement).closest("button");
  if (!btn) return;
  const cell = btn.parentElement!;
  cell.innerHTML = `<span class="done">${btn.dataset.action === "clear" ? "Cleared" : "Escalated"}</span>`;
});

async function load(): Promise<void> {
  try {
    const res = await fetch("/api/queue");
    if (!res.ok) throw new Error(`API returned ${res.status}`);
    const rows: QueueRow[] = await res.json();
    renderStats(rows);
    renderRows(rows);
  } catch (err) {
    rowsEl.innerHTML = `<tr><td colspan="7" class="empty error">Couldn't load the queue. Is the API running? (${esc((err as Error).message)})</td></tr>`;
  }
}

load();

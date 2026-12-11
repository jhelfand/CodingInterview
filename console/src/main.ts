import { renderRuleImpact, type RuleImpact } from "./ruleImpact";
import { renderFeedback, sendFeedback, validateComment, type Action, type FeedbackSummary } from "./feedback";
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

// Analyst actions: ask for a reason, then log it as a decision trace via the API.
rowsEl.addEventListener("click", async (e) => {
  const btn = (e.target as HTMLElement).closest("button");
  if (!btn) return;
  const cell = btn.closest("td")!;
  const id = btn.closest("tr")!.dataset.id!;

  if (btn.dataset.action === "clear" || btn.dataset.action === "escalate") {
    const action = btn.dataset.action as Action;
    cell.dataset.prev = cell.innerHTML;
    cell.innerHTML = `<div class="fb-form">
        <textarea rows="2" maxlength="500" placeholder="${action === "clear" ? "Why clear? e.g. known payroll batch" : "Why escalate? e.g. new beneficiary, high-risk corridor"}"></textarea>
        <div class="fb-form-row"><button data-submit="${action}" class="primary">${action === "clear" ? "Clear" : "Escalate"}</button>
        <button data-cancel>Cancel</button><span class="fb-err"></span></div></div>`;
    cell.querySelector("textarea")!.focus();
    return;
  }
  if (btn.dataset.cancel !== undefined) {
    cell.innerHTML = cell.dataset.prev ?? "";
    return;
  }
  if (btn.dataset.submit) {
    const text = cell.querySelector("textarea")!.value;
    const err = cell.querySelector<HTMLElement>(".fb-err")!;
    const problem = validateComment(text);
    if (problem) { err.textContent = problem; return; }
    btn.setAttribute("disabled", "");
    try {
      const entry = await sendFeedback(id, btn.dataset.submit as Action, text);
      cell.innerHTML = `<span class="done">${entry.action === "clear" ? "Cleared" : "Escalated"} · ${esc(entry.comment)}</span>`;
      loadFeedback();
    } catch (ex) {
      err.textContent = (ex as Error).message;
      btn.removeAttribute("disabled");
    }
  }
});

async function loadFeedback(): Promise<void> {
  const el = document.querySelector<HTMLElement>("#feedback")!;
  try {
    const res = await fetch("/api/feedback/summary");
    if (!res.ok) throw new Error(`API returned ${res.status}`);
    renderFeedback(el, (await res.json()) as FeedbackSummary, esc);
  } catch (err) {
    el.innerHTML = `<p class="error">Couldn't load feedback (${esc((err as Error).message)})</p>`;
  }
}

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

async function loadRuleImpact(): Promise<void> {
  const el = document.querySelector<HTMLElement>("#extra")!;
  try {
    const res = await fetch("/api/rule-impact");
    if (!res.ok) throw new Error(`API returned ${res.status}`);
    renderRuleImpact(el, (await res.json()) as RuleImpact);
  } catch (err) {
    el.innerHTML = `<p class="error">Couldn't load rule impact (${esc((err as Error).message)})</p>`;
  }
}

load();
loadFeedback();
loadRuleImpact();

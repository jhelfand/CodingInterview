export type Action = "clear" | "escalate";

export interface FeedbackEntry {
  payment_id: string;
  action: Action;
  comment: string;
  model_decision: string;
  rules: string[];
  ts: string;
  source: "beta" | "live";
}

export interface FeedbackSummary {
  total: number;
  live: number;
  agreement_pct: number;
  rules: { rule_id: string; cleared: number; escalated: number; clear_rate: number }[];
  recent: FeedbackEntry[];
}

export const MAX_COMMENT = 500;

/** Returns an error message, or null if the comment is valid. */
export function validateComment(text: string): string | null {
  const t = text.trim();
  if (!t) return "Add a short reason before submitting.";
  if (t.length > MAX_COMMENT) return `Keep it under ${MAX_COMMENT} characters.`;
  return null;
}

export async function sendFeedback(payment_id: string, action: Action, comment: string): Promise<FeedbackEntry> {
  const res = await fetch("/api/feedback", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ payment_id, action, comment: comment.trim() }),
  });
  const body = await res.json();
  if (!res.ok) throw new Error(body.error ?? `API returned ${res.status}`);
  return body as FeedbackEntry;
}

export function renderFeedback(el: HTMLElement, s: FeedbackSummary, esc: (v: unknown) => string): void {
  el.innerHTML = `
    <div class="panel fb">
      <div class="fb-head">
        <div><h2>Live analyst feedback</h2>
          <p class="lede">Every clear or escalate is logged with the model's decision and the analyst's reason.</p></div>
        <div class="fb-figs">
          <div><b>${s.total}</b><span>decisions logged</span></div>
          <div><b>${s.live}</b><span>today, live</span></div>
          <div><b>${s.agreement_pct}%</b><span>agree with model</span></div>
        </div>
      </div>
      <div class="fb-cols">
        <div>
          <h3>Cleared by analysts, by rule</h3>
          ${s.rules
            .map(
              (r) => `<div class="fb-rule"><span class="ri-id">${esc(r.rule_id)}</span>
                <div class="fb-track"><div style="width:${r.clear_rate}%"></div></div>
                <span class="fb-pct">${r.clear_rate}%</span>
                <span class="fb-n">${r.cleared + r.escalated} reviews</span></div>`,
            )
            .join("")}
        </div>
        <div>
          <h3>Latest comments</h3>
          <ul class="fb-list">${s.recent
            .map(
              (e) => `<li><span class="tag ${esc(e.action)}">${e.action === "clear" ? "Cleared" : "Escalated"}</span>
                <span class="mono">${esc(e.payment_id)}</span> ${esc(e.comment)}
                ${e.source === "live" ? '<span class="live">live</span>' : ""}</li>`,
            )
            .join("")}</ul>
        </div>
      </div>
    </div>`;
}

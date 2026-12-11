export interface RuleImpact {
  change: { rule_id: string; date: string };
  overall: { fp_rate_before: number; fp_rate_after: number };
  rules: { rule_id: string; fp_per_1k_before: number; fp_per_1k_after: number }[];
}

export function deltaLabel(before: number, after: number): string {
  const d = Math.round((after - before) * 10) / 10;
  return `${d > 0 ? "+" : ""}${d.toFixed(1)}`;
}

export function renderRuleImpact(el: HTMLElement, data: RuleImpact): void {
  const max = Math.max(...data.rules.flatMap((r) => [r.fp_per_1k_before, r.fp_per_1k_after]), 1);
  const bar = (v: number, cls: string) =>
    `<div class="ri-bar ${cls}" style="width:${(v / max) * 100}%"></div>`;
  el.innerHTML = `
    <div class="panel ri">
      <h2>Rule impact: false positives</h2>
      <p class="lede">Legitimate payments flagged, per 1,000, in the two weeks before and after
        ${data.change.rule_id} changed on ${data.change.date}. Overall false positive rate:
        <b>${data.overall.fp_rate_before}% → ${data.overall.fp_rate_after}%</b>.</p>
      ${data.rules
        .map(
          (r) => `<div class="ri-row${r.rule_id === data.change.rule_id ? " changed" : ""}">
            <span class="ri-id">${r.rule_id}</span>
            <div class="ri-bars">${bar(r.fp_per_1k_before, "before")}${bar(r.fp_per_1k_after, "after")}</div>
            <span class="ri-val">${r.fp_per_1k_before} → ${r.fp_per_1k_after}
              <em>${deltaLabel(r.fp_per_1k_before, r.fp_per_1k_after)}</em></span>
          </div>`,
        )
        .join("")}
      <p class="ri-key"><i class="before"></i> Before <i class="after"></i> After</p>
    </div>`;
}

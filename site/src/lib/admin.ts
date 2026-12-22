// What the staging admin page shows. Mirrors pipeline/src/indicharts_pipeline/releasecal.py (14 / 60 days).
import type { Row } from "./csv.ts";

const DAY = 86_400_000;
export const OVERDUE_DAYS = 14;
export const HORIZON_DAYS = 60;

export function adminView(calendar: Row[], releases: Row[], datasets: Row[], today: Date) {
  const name = (id: string) => datasets.find((d) => d.id === id)?.name ?? id;
  const how = (id: string) => datasets.find((d) => d.id === id)?.how ?? "";
  const t = Date.UTC(today.getUTCFullYear(), today.getUTCMonth(), today.getUTCDate());
  const overdue: Row[] = [], due: Row[] = [], upcoming: Row[] = [];
  for (const r of calendar) {
    if (r.status !== "waiting" || !r.expected) continue;
    const e = Date.parse(r.expected + "T00:00:00Z");
    const item = { ...r, name: name(r.dataset_id), how: how(r.dataset_id) };
    if (t > e + OVERDUE_DAYS * DAY) overdue.push(item);
    else if (t >= e) { if (r.arrives === "manual") due.push(item); }
    else if (e - t <= HORIZON_DAYS * DAY) upcoming.push(item);
  }
  const sorted = [...releases].sort((a, b) => b.fetched_at.localeCompare(a.fetched_at));
  const latest = [...new Set(sorted.map((r) => r.dataset_id))].map((id) => ({
    ...sorted.find((r) => r.dataset_id === id)!, name: name(id) }));
  return { overdue, due, upcoming, latest, recent: sorted.slice(0, 10) };
}

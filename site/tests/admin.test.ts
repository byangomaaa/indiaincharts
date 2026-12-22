import { test } from "node:test";
import assert from "node:assert/strict";
import { adminView } from "../src/lib/admin.ts";

const cal = [
  { dataset_id: "mospi-cpi-2024", expected: "2027-01-12", reference: "2026-12", arrives: "api", status: "waiting" },
  { dataset_id: "rbi-handbook-states", expected: "2027-11-30", reference: "2026-27 edition", arrives: "manual", status: "waiting" },
  { dataset_id: "mospi-cpi-2024", expected: "", reference: "2026-11", arrives: "api", status: "received" },
];
const rel = [
  { id: "a@2026-12-21T01:00:00Z", dataset_id: "mospi-cpi-2024", fetched_at: "2026-12-21T01:00:00Z", reference: "2026-11" },
  { id: "b@2026-12-20T01:00:00Z", dataset_id: "mospi-nas-state", fetched_at: "2026-12-20T01:00:00Z", reference: "2025-26" },
];
const ds = [{ id: "mospi-cpi-2024", name: "CPI", how: "" }, { id: "rbi-handbook-states", name: "RBI", how: "Download it." }];

test("upcoming within 60 days; overdue after 14 days; manual due is a to-do", () => {
  assert.equal(adminView(cal, rel, ds, new Date("2026-12-21")).upcoming.length, 1);
  assert.equal(adminView(cal, rel, ds, new Date("2027-01-27")).overdue.length, 1);
  assert.equal(adminView(cal, rel, ds, new Date("2027-11-30")).due[0].how, "Download it.");
});

test("latest release per dataset and the newest first", () => {
  const v = adminView(cal, rel, ds, new Date("2026-12-21"));
  assert.equal(v.latest.length, 2);
  assert.equal(v.recent[0].dataset_id, "mospi-cpi-2024");
});

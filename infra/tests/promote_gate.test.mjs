import { test } from "node:test";
import assert from "node:assert/strict";
import { gate } from "../scripts/promote_gate.mjs";

const ROBOT = "indicharts-data-robot[bot]";
const ok = { headSha: "abc1234", status: "completed", conclusion: "success" };

test("robot-only data after a green staging deploy may be promoted", () => {
  assert.deepEqual(gate({ authors: [ROBOT, ROBOT, ""], robot: ROBOT, stagingSha: "abc1234", deploy: ok }), []);
});

test("data committed by anyone else waits for the owner's merge into main", () => {
  const p = gate({ authors: [ROBOT, "IndiaInCharts"], robot: ROBOT, stagingSha: "abc1234", deploy: ok });
  assert.deepEqual(p.map((x) => x.code), ["owner"]);
  assert.match(p[0].text, /IndiaInCharts/);
});

test("a failed, running or older staging deploy blocks promotion", () => {
  for (const deploy of [{ ...ok, conclusion: "failure" }, { ...ok, status: "in_progress", conclusion: "" },
                        { ...ok, headSha: "old0000" }, {}, null]) {
    assert.deepEqual(gate({ authors: [ROBOT], robot: ROBOT, stagingSha: "abc1234", deploy }).map((x) => x.code), ["deploy"]);
  }
});

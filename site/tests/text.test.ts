import { test } from "node:test";
import assert from "node:assert/strict";
import { strong, embedCode } from "../src/lib/text.ts";

test("bold markers become <strong> after the text is escaped", () => {
  assert.equal(strong("GDP was **₹51.01 lakh crore** in 2025-26"), "GDP was <strong>₹51.01 lakh crore</strong> in 2025-26");
  assert.equal(strong("a **b** c **d**"), "a <strong>b</strong> c <strong>d</strong>");
});

test("source text can never inject markup", () => {
  assert.equal(strong('<script>x</script> & "q" **<b>**'), "&lt;script&gt;x&lt;/script&gt; &amp; &quot;q&quot; <strong>&lt;b&gt;</strong>");
});

test("tidyPath drops only the spaces SVG does not need", async () => {
  const { tidyPath } = await import("../src/lib/text.ts");
  assert.equal(tidyPath("M1.5 .5l.2 .3-.1 .4 5 .6 12.25 .75z"), "M1.5.5l.2.3-.1.4 5 .6 12.25.75z");
  assert.equal(tidyPath("M138 165.9l-3.9-.4-8-.8 1.7-5.1z"), "M138 165.9l-3.9-.4-8-.8 1.7-5.1z");
  // a path reader (SVG number grammar) reads back the same numbers in the same order
  const nums = (s: string) => s.match(/-?(\d+\.?\d*|\.\d+)/g);
  const d = "M96.4 387.5l-.1 0 0 .1 0-.1 0 .1 1.6 3.4 3.2 .5 .5-1.7-.1 0z";
  assert.deepEqual(nums(tidyPath(d)), nums(d));
});

test("embedCode escapes the title inside the copied snippet", () => {
  const c = embedCode("https://indicharts.com", "gsdp-goa", 'A "B" & <C>');
  assert.equal(c, '<iframe src="https://indicharts.com/embed/?chart=gsdp-goa" width="720" height="420" style="border:0"'
    + ' loading="lazy" title="A &quot;B&quot; &amp; &lt;C&gt;"></iframe>');
});

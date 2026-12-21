import assert from "node:assert/strict";
import { chromium } from "playwright";
import { pathToFileURL } from "node:url";
import { readFileSync } from "node:fs";
const base = process.argv[2] || pathToFileURL("../index.html").href;
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  for (const width of [1280, 390, 320, 820]) {
    const p = await browser.newPage({
      viewport: { width, height: 890 },
      reducedMotion: "reduce",
    });
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    await p.goto(base);
    await p.evaluate(() => document.fonts.ready);
    await p.addScriptTag({ path: "node_modules/axe-core/axe.min.js" });
    let a = await p.evaluate(async () =>
      (await window.axe.run(document)).violations.map((v) => [
        v.id,
        v.nodes.slice(0, 2).map((n) => [n.target, n.failureSummary]),
      ]),
    );
    console.log("axe", width, JSON.stringify(a).slice(0, 700));
    if (process.env.PREVIEW)
      await p.screenshot({ path: process.env.PREVIEW + "/ring" + width + ".png" });
    for (let i = 0; i < 4; i++) {
      await p.locator('[data-set="' + i + '"]').click();
      const routes = new Set();
      for (let j = 0; j < 14; j++) {
        const [route, all, nums, skips, head, over] = await p.evaluate(() => [
          document.getElementById("plate").textContent,
          document.getElementById("direction").textContent,
          document.querySelectorAll("svg#dial g").length,
          document.querySelectorAll("#dial>text")[1].textContent,
          document.getElementById("sequence").textContent,
          document.documentElement.scrollWidth - window.innerWidth,
        ]);
        assert.equal(nums, 19);
        assert.equal(over, 0);
        if (i !== 1) assert.ok(all.includes([41, 0, 70, 33][i] + " total skips"), all);
        if (route === "HT 122a") {
          assert.equal(head.includes("16"), i === 2);
          if (i === 0) assert.equal(skips, "10");
        }
        routes.add(route);
        await p.locator("#next").click();
      }
      assert.equal(routes.size, 14);
    }
    await p.goto(base + "?set=2&face=HT122a");
    assert.match(await p.locator("#sequence").textContent(), /13 → 16 → 14/);
    assert.deepEqual(errors, []);
    assert.equal(a.length, 0);
    assert.equal(await p.locator("#swap-cost").textContent(), "41");
    await p.locator("#lock").check();
    assert.equal(await p.locator("#swap-cost").textContent(), "58");
    await p.locator("#normal").click();
    assert.equal(await p.locator("#swap-cost").textContent(), "41");
    await p.locator("#swapped").click();
    assert.equal(await p.locator("#swap-cost").textContent(), "58");
    await p.locator("#lock").uncheck();
    assert.equal(await p.locator("#swap-cost").textContent(), "41");
    const weight = p.locator("#weight");
    await weight.press("ArrowLeft");
    assert.equal(await p.innerText("#rival"), "111");
    assert.match(await p.innerText("#winner"), /tie/);
    await weight.press("Home");
    assert.equal(await p.innerText("#rival"), "109");
    await weight.press("End");
    assert.equal(await p.innerText("#rival"), "112");
    assert.deepEqual(errors, []);
    await p.close();
    console.log("PASS", width);
  }
} finally {
  await browser.close();
}

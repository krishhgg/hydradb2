const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs"),
  { pathToFileURL } = require("node:url");
(async () => {
  const b = await chromium.launch(),
    folder = process.argv[2] || "data/ui";
  fs.mkdirSync(folder, { recursive: true });
  try {
    for (const width of [1440, 390]) {
      const p = await b.newPage({
        viewport: { width, height: width === 390 ? 844 : 920 },
      });
      const errors = [];
      p.on("pageerror", (e) => errors.push(e.message));
      await p.goto(pathToFileURL("Sourcepair.html").href);
      assert.equal(await p.innerText("#prediction"), "Laretei");
      assert.equal(
        await p.locator("#sources mark").first().innerText(),
        "directed by Daniel Bergman",
      );
      assert(await p.evaluate(() => document.body.scrollWidth <= innerWidth));
      await p.screenshot({
        path: folder + "/desk" + width + ".png",
        fullPage: true,
      });
      await p.click("#switch button:last-child");
      assert.equal(await p.innerText("#prediction"), "Not established");
      await p.click("#miss");
      assert.match(await p.innerText("#comparison"), /Check manually/);
      await p.fill("#search", "no-such-clue-12345");
      assert(!(await p.isVisible("#decision")));
      await p.fill("#search", "Brenda Brave");
      assert((await p.locator("#picker option").count()) > 0);
      await p.fill("#search", "");
      await p.selectOption("#picker", "947");
      await p.selectOption("#verdict", { label: "Request rewrite" });
      await p.fill("#notes", "Check spelling");
      await p.click("#save");
      await p.click("#next");
      await p.click("#prev");
      assert.equal(await p.inputValue("#notes"), "Check spelling");
      const download = p.waitForEvent("download");
      await p.click("#export");
      const result = JSON.parse(
        fs.readFileSync(await (await download).path(), "utf8"),
      );
      assert.equal(result.sources.length, 2);
      assert.equal(result.notes, "Check spelling");
      await p.click("#bench");
      assert.match(await p.innerText("#stats"), /57.1%/);
      await p.screenshot({
        path: folder + "/stats" + width + ".png",
        fullPage: true,
      });
      await p.click("#new");
      await p.click("#example");
      assert.match(await p.innerText("#path"), /Daniel Bergman/);
      assert.equal(await p.innerText("#prediction"), "Laretei");
      assert(await p.evaluate(() => document.body.scrollWidth <= innerWidth));
      await p.fill("#proposal", "Different answer");
      assert(!(await p.isVisible("#decision")));
      await p.click("#compose .primary");
      assert.equal(await p.innerText("#prediction"), "Different answer");
      assert.match(await p.innerText("#path"), /Daniel Bergman/);
      await p.fill("#draft", "zzznomatchzzz");
      await p.click("#compose .primary");
      assert.match(await p.innerText("#feedback"), /No match/);
      assert(!(await p.isVisible("#decision")));
      await p.click("#desk");
      assert.equal(await p.innerText("#prediction"), "Laretei");
      await p.goto(pathToFileURL("Sourcepair-local.html").href);
      await p.selectOption("#verdict", { label: "Verified" });
      await p.click("#save");
      await p.evaluate(() => {
        current().answers.graph.revision = "updated";
        render();
      });
      assert.equal(await p.inputValue("#verdict"), "Pending review");
      console.log(
        width,
        await p.innerText("#path"),
        await p.innerText("#prediction"),
      );
      assert.equal(await p.locator("#sources a").count(), 2);
      assert.equal(await p.isVisible("#bench"), false);
      assert.deepEqual(errors, []);
      await p.close();
    }
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});

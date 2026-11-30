// Re-capture one stage page; used when a single snapshot needs refreshing.
const { chromium } = require("../node_modules/playwright");
const fs = require("fs");
const path = require("path");

const OUT = path.join(__dirname, "shots");
fs.mkdirSync(OUT, { recursive: true });
const [label, file] = [process.argv[2] || "Run history", process.argv[3] || "12-run-history"];

(async () => {
  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 1600, height: 1000 },
    deviceScaleFactor: 2,
  });
  const page = await context.newPage();
  await page.goto("http://127.0.0.1:5199/", { waitUntil: "networkidle" });
  await page.waitForTimeout(1200);
  await page.fill("#auth-email", "admin@ecomind.ai");
  await page.fill("#auth-password", "admin123");
  await page.getByRole("button", { name: "Enter workspace" }).click();
  await page.getByText("EcoMind Synthetic Campus (30-day hourly)").first().waitFor({ timeout: 60000 });
  await page.waitForTimeout(2500);
  await page.getByRole("button", { name: label, exact: true }).first().click();
  await page.waitForLoadState("networkidle").catch(() => {});
  await page.waitForTimeout(2600);
  await page.screenshot({ path: path.join(OUT, `${file}-raw.png`) });
  console.log("captured", file);
  await browser.close();
})();

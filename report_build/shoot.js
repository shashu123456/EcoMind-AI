// Capture every stage page of the running platform for the report appendix.
// The browser is real Chromium driven against the local dev server, so the
// images show the recorded run rather than mock-ups.
const { chromium } = require("../node_modules/playwright");
const fs = require("fs");
const path = require("path");

const OUT = path.join(__dirname, "shots");
fs.mkdirSync(OUT, { recursive: true });

const pages = [
  ["mission-control", "Mission control"],
  ["dataset-library", "Dataset library"],
  ["import", "Import dataset"],
  ["schema", "Schema discovery"],
  ["quality", "Data quality"],
  ["transformation", "Transformation"],
  ["model-competition", "Model competition"],
  ["anomalies", "Anomaly detection"],
  ["prediction", "Prediction"],
  ["recommendations", "Recommendations"],
  ["reports", "Reports"],
  ["run-history", "Run history"],
];

(async () => {
  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: 1600, height: 1000 },
    deviceScaleFactor: 2,
  });
  const page = await context.newPage();
  await page.goto("http://127.0.0.1:5199/", { waitUntil: "networkidle" });
  await page.waitForTimeout(1200);
  await page.screenshot({ path: path.join(OUT, "00-signin.png") });

  await page.fill("#auth-email", "admin@ecomind.ai");
  await page.fill("#auth-password", "admin123");
  await page.getByRole("button", { name: "Enter workspace" }).click();
  await page.getByRole("button", { name: "Mission control" }).waitFor({ timeout: 30000 });
  // Wait for the workspace loader to attach the recorded run before capturing,
  // otherwise Mission control shows its empty state.
  await page.getByText("EcoMind Synthetic Campus (30-day hourly)").first().waitFor({ timeout: 60000 });
  await page.waitForTimeout(3000);

  let i = 1;
  for (const [file, label] of pages) {
    try {
      await page.getByRole("button", { name: label, exact: true }).first().click();
      await page.waitForLoadState("networkidle").catch(() => {});
      await page.waitForTimeout(2600);
      await page.screenshot({ path: path.join(OUT, `${String(i).padStart(2, "0")}-${file}.png`) });
      console.log("ok", file);
    } catch (err) {
      console.log("skip", file, err.message.split("\n")[0]);
    }
    i += 1;
  }
  await browser.close();
})();

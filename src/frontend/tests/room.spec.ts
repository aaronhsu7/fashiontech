import { expect, test, type Page } from "@playwright/test";

const generation = "/api/avatar/generate";
const errors: string[] = [];
test.beforeEach(async ({ page }) => {
  errors.length = 0;
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (msg) => {
    if (
      msg.type() === "error" &&
      !msg.text().includes("Failed to load resource")
    )
      errors.push(msg.text());
  });
});
test.afterEach(() => expect(errors).toEqual([]));

async function ready(page: Page) {
  await page.goto("/");
  await expect(page.getByTestId("height")).toHaveText("183.2 cm", {
    timeout: 20000,
  });
  await expect(page.locator("canvas")).toBeVisible({ timeout: 15000 });
  await expect(page.locator(".height-guide")).toHaveAttribute(
    "style",
    /height:/,
    { timeout: 20000 },
  );
  await expect(page.getByRole("button", { name: "Front" })).toBeVisible();
}

const button = (page: Page, name: string) =>
  page.getByRole("button", { name, exact: true });

test("desktop studio, camera presets, orbit, zoom and local actions", async ({
  page,
}, info) => {
  let posts = 0;
  page.on("request", (r) => {
    if (r.url().endsWith(generation)) posts++;
  });
  await ready(page);
  await page.screenshot({ path: info.outputPath("desktop.png") });
  const front = await page.locator("canvas").screenshot();
  for (const view of ["Side", "Back", "Front"]) {
    await button(page, view).click();
    await expect(button(page, view)).toHaveAttribute("aria-pressed", "true", {
      timeout: 10000,
    });
    if (view !== "Front") {
      const shot = await page
        .locator("canvas")
        .screenshot({ path: info.outputPath(view + ".png") });
      expect(shot.equals(front)).toBeFalsy();
    }
  }
  const box = (await page.locator("canvas").boundingBox())!;
  const x = box.x + box.width / 2,
    y = box.y + box.height / 2;
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x + 120, y, { steps: 6 });
  await page.mouse.up();
  await expect(button(page, "Front")).toHaveAttribute("aria-pressed", "false");
  const guide = page.locator(".height-guide");
  const size = async () => (await guide.boundingBox())!.height;
  const base = await size();
  await button(page, "Zoom in").click();
  await expect.poll(size).toBeGreaterThan(base * 1.15);
  await button(page, "Zoom out").click();
  await expect.poll(size).toBeLessThan(base * 1.05);
  await button(page, "Reset camera").click();
  await expect(button(page, "Front")).toHaveAttribute("aria-pressed", "true");
  await expect.poll(size).toBeCloseTo(base, 0);
  await button(page, "Height guide").click();
  await expect(guide).toBeHidden();
  await button(page, "Expand view").click();
  await expect(page.getByRole("heading", { name: "Body shape" })).toBeHidden();
  await page.keyboard.press("Escape");
  await button(page, "in").click();
  await expect(page.getByTestId("height")).toHaveText("72.1 in");
  await button(page, "Fitting room guide").click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  expect(posts).toBe(1);
});

test("mobile studio and real GLB regeneration", async ({ page }, info) => {
  await page.setViewportSize({ width: 390, height: 844 });
  const models: Buffer[] = [];
  page.on("response", async (r) => {
    if (r.url().endsWith(generation)) models.push(await r.body());
  });
  await ready(page);
  await page.screenshot({ path: info.outputPath("mobile.png") });
  const canvas = page.locator("canvas");
  const original = await canvas.screenshot();
  const height = page.getByRole("slider", { name: "Stature" });
  await height.focus();
  for (let i = 0; i < 4; i++) await page.keyboard.press("ArrowLeft");
  await expect(page.getByTestId("height")).toHaveText("178.9 cm");
  await expect.poll(() => models.length).toBe(2);
  expect(models[1].subarray(0, 4).toString()).toBe("glTF");
  expect(models[0].equals(models[1])).toBeFalsy();
  await expect
    .poll(async () => original.equals(await canvas.screenshot()))
    .toBeFalsy();
  await button(page, "Reset").click();
  await expect(page.getByTestId("height")).toHaveText("183.2 cm");
  await page.getByText("Local adjustments").click();
  await expect(
    page.getByRole("slider", { name: "Upper arm length" }),
  ).toBeVisible();
  await page.getByText("Cross-sections", {exact:true}).click();
  await expect(page.getByText("97.5 / 34.7 / 34.7")).toBeVisible();
  await expect(page.getByText("No garment selected")).toBeVisible();
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth),
  ).toBeLessThanOrEqual(390);
});

test("old responses cannot replace newer edits, generation failure is recoverable", async ({
  page,
}) => {
  await ready(page);
  let release!: () => void;
  const waitForRelease = new Promise<void>((resolve) => {
    release = resolve;
  });
  let waiting = false;
  await page.route("**" + generation, async (route) => {
    const { height } = route.request().postDataJSON();
    if (height === 0.49) {
      const result = await route.fetch();
      waiting = true;
      await waitForRelease;
      await route.fulfill({ response: result });
    } else if (height === 0.47)
      await route.fulfill({ status: 500, body: "{}" });
    else await route.continue();
  });
  const slider = page.getByRole("slider", { name: "Stature" });
  await slider.press("ArrowLeft");
  await expect.poll(() => waiting).toBe(true);
  await slider.press("ArrowLeft");
  await expect(page.getByTestId("height")).toHaveText("181.0 cm");
  release();
  await slider.press("ArrowLeft");
  await expect(page.getByRole("main").getByRole("alert")).toContainText("last result");
  await expect(page.getByTestId("height")).toHaveText("181.0 cm");
  await page.unroute("**" + generation);
  await button(page, "Try again").click();
  await expect(page.getByTestId("height")).toHaveText("179.9 cm");
  await expect(page.getByRole("main").getByRole("alert")).toHaveCount(0);
});

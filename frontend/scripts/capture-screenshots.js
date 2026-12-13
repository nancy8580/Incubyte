import { mkdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

import { chromium } from "playwright";

const scriptDirectory = path.dirname(fileURLToPath(import.meta.url));
const outputDirectory = path.resolve(scriptDirectory, "../../docs/screenshots");
const baseUrl = process.env.SCREENSHOT_BASE_URL || "http://127.0.0.1:5173";

await mkdir(outputDirectory, { recursive: true });

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 1 });

async function signIn(email, password) {
  await page.goto(`${baseUrl}/login`);
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByRole("heading", { name: /coming up near you/i }).waitFor();
}

async function capture(name, options = {}) {
  await page.screenshot({ path: path.join(outputDirectory, name), fullPage: true, animations: "disabled", ...options });
  console.log(`Captured docs/screenshots/${name}`);
}

try {
  await page.goto(`${baseUrl}/login`);
  await page.getByRole("heading", { name: "Welcome back." }).waitFor();
  await capture("01-login.png");

  await page.getByRole("link", { name: "Create an account" }).click();
  await page.getByRole("heading", { name: "Find your people." }).waitFor();
  await capture("02-register.png");

  await page.getByRole("link", { name: "Sign in" }).click();
  await signIn("user@example.com", "DemoUser2026!");
  await page.getByRole("heading", { name: /coming up near you/i }).waitFor();
  await capture("03-events-dashboard.png");

  const bookButtons = page.getByRole("button", { name: "Book tickets" });
  await bookButtons.first().click();
  const bookingDialog = page.getByRole("dialog", { name: "Book tickets" });
  await bookingDialog.waitFor();
  const dialogBounds = await bookingDialog.boundingBox();
  const viewport = page.viewportSize();
  const dialogCenter = {
    x: dialogBounds.x + dialogBounds.width / 2,
    y: dialogBounds.y + dialogBounds.height / 2,
  };
  if (Math.abs(dialogCenter.x - viewport.width / 2) > 2
      || Math.abs(dialogCenter.y - viewport.height / 2) > 2) {
    throw new Error("Booking dialog should be centered in the viewport.");
  }
  await page.getByLabel("Number of tickets").fill("2");
  await page.getByText("Total: ₹2500.00").waitFor();
  await capture("04-booking-quantity.png");
  await page.getByRole("button", { name: "Confirm booking" }).click();
  await page.getByRole("status").filter({ hasText: /booked for Jazz by the Harbour/i }).waitFor();
  await page.getByRole("button", { name: "Dismiss notification" }).click();
  await page.getByRole("link", { name: "My bookings" }).click();
  await page.getByRole("heading", { name: "My bookings." }).waitFor();
  await page.getByRole("heading", { name: "Jazz by the Harbour" }).waitFor();
  await capture("05-my-bookings.png");

  await page.getByRole("link", { name: "Events" }).click();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("heading", { name: /coming up near you/i }).waitFor();
  await capture("06-events-mobile.png");
  await page.setViewportSize({ width: 1440, height: 1000 });

  await page.getByRole("button", { name: "Sign out" }).click();
  await signIn("admin@example.com", "DemoAdmin2026!");
  await page.getByRole("link", { name: "Manage events" }).click();
  await page.getByRole("heading", { name: "Events to manage." }).waitFor();
  await page.getByRole("heading", { name: "Jazz by the Harbour" }).waitFor();
  await capture("07-admin-events.png");
} finally {
  await browser.close();
}

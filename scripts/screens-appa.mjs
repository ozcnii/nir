// Снимки для приложения А «Руководство пользователя»: сообщения об ошибках.
// Система должна быть запущена (по умолчанию http://127.0.0.1:8010). Данные не изменяются:
// страница удаления региона открывается только для просмотра (GET).
// Запуск из корня репозитория: ADMIN_PASSWORD=... node scripts/screens-appa.mjs
import { chromium } from "playwright";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";
import { mkdirSync } from "node:fs";

const BASE = process.env.BASE_URL ?? "http://127.0.0.1:8010";
const OUT = resolve(dirname(fileURLToPath(import.meta.url)), "..", "thesis", "nir", "diagrams", "appa");
mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({ channel: "chrome", headless: true });
const ctx = await browser.newContext({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: 2, locale: "ru-RU", timezoneId: "Europe/Samara", colorScheme: "light" });
const p = await ctx.newPage();
const shot = async (name, clip) => {
  await p.waitForLoadState("networkidle").catch(() => {});
  await p.waitForTimeout(800);
  await p.screenshot({ path: resolve(OUT, name + ".png"), ...(clip ? { clip } : {}) });
  console.log("ok", name);
};

await p.goto(BASE + "/catalog/?price_min=5000000&price_max=1000000");
await shot("a_filter_error", { x: 0, y: 0, width: 1280, height: 356 });
await p.goto(BASE + "/catalog/?rooms_min=9");
await shot("a_no_results", { x: 0, y: 0, width: 1280, height: 500 });
await p.setViewportSize({ width: 1000, height: 700 });
await p.goto(BASE + "/admin/login/");
await p.fill("input[name=\"username\"]", "admin"); await p.fill("input[name=\"password\"]", "wrong-password");
await p.click("input[type=\"submit\"], button[type=\"submit\"]"); await p.waitForLoadState();
await shot("a_login_error", { x: 290, y: 90, width: 420, height: 440 });
await p.fill("input[name=\"username\"]", "admin"); await p.fill("input[name=\"password\"]", process.env.ADMIN_PASSWORD ?? "");
await p.click("input[type=\"submit\"], button[type=\"submit\"]"); await p.waitForLoadState();
await p.goto(BASE + "/admin/catalog/region/68/delete/");
await shot("a_region_delete", { x: 0, y: 0, width: 1000, height: 520 });
await browser.close();

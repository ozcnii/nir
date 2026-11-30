// Снимки экранных форм для подраздела 3.1 (система должна быть запущена, по умолчанию http://127.0.0.1:8010).
// Запуск из корня репозитория: ADMIN_PASSWORD=... node scripts/screens-ch3.mjs
import { chromium } from 'playwright';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';
import { mkdirSync } from 'node:fs';

const BASE = process.env.BASE_URL ?? 'http://127.0.0.1:8010';
const OUT = resolve(dirname(fileURLToPath(import.meta.url)), '..', 'thesis', 'nir', 'diagrams', 'ch3');
mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({ channel: 'chrome', headless: true });
const settle = async (page) => {
  await page.waitForLoadState('networkidle').catch(() => {});
  await page.evaluate(async () => {
    for (const img of document.images) img.loading = 'eager';
    await Promise.all([...document.images].filter((i) => !i.complete).map((i) => new Promise((r) => { i.onload = i.onerror = r; setTimeout(r, 8000); })));
  });
};
const shot = async (page, name, clip) => { await settle(page); await page.waitForTimeout(1000); await page.screenshot({ path: resolve(OUT, name + '.png'), ...(clip ? { clip } : {}) }); console.log('ok', name); };
const ctx = await browser.newContext({ viewport: { width: 1280, height: 860 }, deviceScaleFactor: 2, locale: 'ru-RU', timezoneId: 'Europe/Samara', colorScheme: 'light' });
const p = await ctx.newPage();

// Поиск
await p.goto(BASE + '/catalog/');
await shot(p, 's31_search');
// Карточка объекта (первый объект выдачи)
await p.goto(BASE + '/catalog/');
const href = await p.locator('a[href^="/properties/"]').first().getAttribute('href');
await p.setViewportSize({ width: 1280, height: 1000 });
await p.goto(new URL(href, BASE).href); await shot(p, 's31_card', { x: 0, y: 0, width: 1280, height: 765 });
await p.setViewportSize({ width: 1280, height: 860 });
// Избранное и сравнение: добавить по два объекта с первой страницы выдачи
for (const label of ['В избранное', 'В сравнение']) {
  for (let i = 0; i < 2; i++) {
    await p.goto(BASE + '/catalog/');
    await p.locator('button[type="submit"]', { hasText: label }).first().click(); await p.waitForLoadState();
  }
}
// Карта
await p.goto(BASE + '/map/'); await p.waitForTimeout(2500); await shot(p, 's31_map');
// Избранное
await p.goto(BASE + '/favorites/'); await shot(p, 's31_favorites', { x: 0, y: 0, width: 1280, height: 640 });
// Сравнение
await p.setViewportSize({ width: 1000, height: 1100 });
await p.goto(BASE + '/compare/'); await shot(p, 's31_compare', { x: 0, y: 0, width: 1000, height: 928 });
await p.setViewportSize({ width: 1280, height: 860 });
// Обзор цен
await p.goto(BASE + '/market/'); await shot(p, 's31_market', { x: 0, y: 0, width: 1280, height: 620 });

// Панель администрирования (узкое окно, обрезка по содержимому)
await p.setViewportSize({ width: 1000, height: 700 });
await p.goto(BASE + '/admin/'); await shot(p, 's31_admin_login', { x: 200, y: 60, width: 600, height: 380 });
await p.fill('input[name="username"]', 'admin'); await p.fill('input[name="password"]', process.env.ADMIN_PASSWORD ?? '');
await p.click('input[type="submit"], button[type="submit"]'); await p.waitForLoadState();
await shot(p, 's31_admin_index', { x: 0, y: 0, width: 1000, height: 445 });
await p.goto(BASE + '/admin/catalog/source/'); await shot(p, 's31_admin_sources', { x: 0, y: 0, width: 1000, height: 380 });
await p.goto(BASE + '/admin/catalog/region/');
const first = p.locator('#result_list tbody tr th a').first();
if (await first.count()) { await first.click(); await p.waitForLoadState(); await shot(p, 's31_admin_region_edit', { x: 0, y: 0, width: 1000, height: 540 }); }
await browser.close();

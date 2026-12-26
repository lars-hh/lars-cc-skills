#!/usr/bin/env node
// Opens pages in a hidden browser, takes pictures and measures what a picture hides easily.
//
//   node look.mjs <folder> <url>... [--widths 390,1280] [--dark] [--click <selector>]...
//                 [--fill <selector>=<text>]... [--at <selector>] [--state <storageState.json>] [--webkit]
//
// --click   opens a menu or dialog before the picture, --fill writes into a field; in the order given,
//           on the first page only, but once for each width and colour scheme
// --at      scrolls to this element on the first page and shows what is around it
// --state   a signed-in session, saved by Playwright (context.storageState)
// Pictures go into <folder>, findings to the output. side-by-side-<width>.png holds all pages next
// to each other, controls.png each kind of button and field once. Uses the Playwright of the project, else a global one.
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2), rest = [], steps = [];
let widths = [390, 1280], dark = false, state, at, engine = 'chromium';
const fail = (m) => { console.error('look.mjs: ' + m); process.exit(1); };
while (args.length) {
  const a = args.shift();
  if (a === '--widths') widths = (args.shift() ?? '').split(',').map(Number);
  else if (a === '--dark') dark = true;
  else if (a === '--click') steps.push({ on: args.shift() ?? '' });
  else if (a === '--fill') { const v = args.shift() ?? '', cut = v.replace(/\[[^\]]*\]/g, (m) => '_'.repeat(m.length)).indexOf('='); if (cut < 1) fail('--fill needs <selector>=<text>'); steps.push({ on: v.slice(0, cut), text: v.slice(cut + 1) }); }
  else if (a === '--at') at = args.shift();
  else if (a === '--state') state = args.shift();
  else if (a === '--webkit') engine = 'webkit';
  else if (a.startsWith('--')) fail('unknown option ' + a);
  else rest.push(a);
}
const [folder, ...given] = rest;
const urls = given.map((u) => (/^[a-z]+:\/\//i.test(u) ? u : 'http://' + u));
if (!folder || !urls.length || widths.some((w) => !(w >= 200))) fail('usage: look.mjs <folder> <url>... [--widths 390,1280] [--dark] [--click <selector>] [--fill <selector>=<text>] [--at <selector>] [--state <file>] [--webkit]');
if (folder.includes('://')) fail('the first argument is the folder for the pictures');
for (const u of urls) try { new URL(u); } catch { fail('no address: ' + u); }

function playwright() {
  const from = [process.cwd() + '/', import.meta.url];
  try { from.push(execSync('npm root -g', { stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim() + '/'); } catch {}
  for (const base of from) for (const name of ['playwright', 'playwright-core', '@playwright/test', './playwright'])
    try { return createRequire(base)(name); } catch {}
  fail('Playwright not found, neither in this project nor globally (npm install -g playwright)');
}

// Runs in the page.
function measure({ phone, opened }) {
  const out = {}, add = (k, v) => (out[k] ??= []).push(v);
  const canvas = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
  const rgba = (c) => { canvas.clearRect(0, 0, 1, 1); canvas.fillStyle = c; canvas.fillRect(0, 0, 1, 1); const d = canvas.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const seen = (e) => { if (e.checkVisibility && !e.checkVisibility({ contentVisibilityAuto: true })) return false; const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && +s.opacity > 0.05 && !e.closest('[inert],[hidden],[aria-hidden=true]') && s.clipPath !== 'inset(50%)'; };
  const short = (t, n = 40) => { t = (t ?? '').replace(/\s+/g, ' ').trim(); return t.length > n ? t.slice(0, n) + '…' : t; };
  const name = (e) => short(e.getAttribute('aria-label') || (e.getAttribute('aria-labelledby') ?? '').split(' ').map((i) => document.getElementById(i)?.textContent ?? '').join(' ') || e.labels?.[0]?.textContent || e.innerText || e.querySelector('img[alt]')?.alt || e.querySelector('svg title')?.textContent || e.querySelector('[aria-label]')?.getAttribute('aria-label') || e.title || (e.type === 'submit' || e.type === 'button' ? e.value : ''));
  const where = (e) => { const n = name(e); return `${e.tagName.toLowerCase()}${e.id ? '#' + e.id : typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/)[0] : ''}${n ? ` "${n}"` : ''}`; };
  const W = document.documentElement.clientWidth;

  const all = [...document.body.querySelectorAll('*')].filter(seen);
  if (document.documentElement.scrollWidth > W + 1) {
    const wide = all.filter((e) => e.getBoundingClientRect().right > W + 1 && ![...ancestors(e)].some((a) => getComputedStyle(a).overflowX !== 'visible'));
    add('page scrolls sideways', `${document.documentElement.scrollWidth} px wide on ${W} px, because of ${wide.slice(0, 3).map(where).join(', ')}`);
  }
  function* ancestors(e) { for (let a = e.parentElement; a && a !== document.documentElement; a = a.parentElement) yield a; }

  const layer = (e) => { for (let a = e; a && a !== document.body; a = a.parentElement) if (getComputedStyle(a).position === 'fixed') return a; return null; };
  const bad = new Set();
  const controls = all.filter((e) => e.matches('button,a[href],input:not([type=hidden]),select,textarea,summary,[role=button],[role=tab],[role=menuitem],[role=switch],[role=checkbox],[onclick]') && !e.disabled);
  for (const e of controls) {
    let r = e.getBoundingClientRect(), hidden = '', sideways = false;
    if (getComputedStyle(e).position !== 'fixed') for (const a of ancestors(e)) {
      const s = getComputedStyle(a), b = a.getBoundingClientRect();
      const cut = Math.max(b.left - r.left, r.right - b.right, 0) / r.width, cutY = Math.max(b.top - r.top, r.bottom - b.bottom, 0) / r.height;
      if (cut > 0.1 && /auto|scroll/.test(s.overflowX)) { sideways = true; break; }
      if (cut > 0.1 && /hidden|clip/.test(s.overflowX)) { hidden = cut >= 0.95 ? 'gone' : 'partly cut off'; break; }
      if (cutY > 0.1 && /auto|scroll/.test(s.overflowY)) break;
      if (cutY > 0.1 && /hidden|clip/.test(s.overflowY)) { hidden = cutY >= 0.95 ? 'gone' : 'partly cut off'; break; }
      if (s.position === 'fixed') break;
    }
    if (hidden) bad.add(e);
    if (hidden) add(hidden === 'gone' ? 'control cannot be reached' : 'control partly cut off', where(e));
    else if (sideways) add('control only after scrolling sideways', where(e));
    else if (r.left >= W || r.right <= 0) { const parked = [e, ...ancestors(e)].some((a) => { const s = getComputedStyle(a), b = a.getBoundingClientRect(); return s.transform !== 'none' && /fixed|absolute/.test(s.position) && (b.right <= 0 || b.left >= W); }); if (!parked && !/skip|sprung/i.test(e.className + name(e))) add('control outside the screen', where(e)); }
    else if (r.left < -2 || r.right > W + 2) add('control partly outside the screen', where(e));
    else {
      e.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' }); r = e.getBoundingClientRect();
      const points = [[.5, .5], [.15, .5], [.85, .5], [.5, .2], [.5, .8]].map(([x, y]) => [r.left + r.width * x, r.top + r.height * y]).filter(([x, y]) => x > 0 && y > 0 && x < W && y < innerHeight);
      const over = points.map(([x, y]) => document.elementFromPoint(x, y)).filter((h) => h && !e.contains(h) && !h.contains(e) && !e.labels?.[0]?.contains(h) && !(opened && layer(h) && layer(h) !== layer(e)));
      if (over.length) bad.add(e);
      if (points.length && over.length >= 2) add(over.length >= points.length - 1 ? 'control covered' : 'control partly covered', `${where(e)} by ${where(over[0])}`);
    }
    const inline = e.matches('a') && getComputedStyle(e).display === 'inline';
    if (phone && !inline && Math.min(r.width, r.height) < 44 && !e.labels?.[0]) add('touch area under 44 px', { size: Math.round(Math.min(r.width, r.height)), text: `${where(e)} ${Math.round(r.width)}×${Math.round(r.height)}` });
    if (!name(e) && !(e.matches('input,textarea,select') && e.placeholder)) add('control without a name', where(e));
    else if (e.matches('input,textarea,select') && !e.labels?.length && !e.getAttribute('aria-label') && !e.getAttribute('aria-labelledby') && !/submit|button|reset/.test(e.type)) add('field without a label', where(e) + (e.placeholder ? ` placeholder "${e.placeholder}"` : ''));
    if (phone && e.matches('input,textarea,select') && parseFloat(getComputedStyle(e).fontSize) < 16 && !/checkbox|radio|range|submit|button/.test(e.type)) add('field under 16 px, Safari zooms in', where(e));
  }
  scrollTo(0, 0);

  const behind = (e) => { for (let a = e; a; a = a.parentElement) { const s = getComputedStyle(a); if (s.backgroundImage !== 'none') return null; const c = rgba(s.backgroundColor); if (c[3] > 0.95) return c; if (c[3] > 0.02) return null; } return rgba(getComputedStyle(document.documentElement).colorScheme.includes('dark') && matchMedia('(prefers-color-scheme: dark)').matches ? '#121212' : '#fff'); };
  // A picture between the text and the next solid colour behind it: the colour says nothing then.
  const onPicture = (e) => {
    e.scrollIntoView({ block: 'center', behavior: 'instant' });
    const b = e.getBoundingClientRect();
    for (const x of document.elementsFromPoint(b.left + Math.min(b.width, 40) / 2, b.top + b.height / 2)) { if (x.matches('img,video,canvas')) return true; if (rgba(getComputedStyle(x).backgroundColor)[3] > 0.95) return false; }
    return false;
  };
  const light = (c) => { const [r, g, b] = c.map((v) => (v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  for (const e of all.filter((e) => [...e.childNodes].some((n) => n.nodeType === 3 && n.data.trim())).slice(0, 1500)) {
    const s = getComputedStyle(e), t = short(e.innerText);
    if (!t) continue;
    // The text itself, not its box: it may stick out of a box that fits.
    const line = document.createRange(); line.selectNodeContents(e); const box = line.getBoundingClientRect(), own = e.getBoundingClientRect();
    if (s.overflowX === 'visible' && s.display !== 'inline' && box.right > own.right + 2 && box.right <= W + 2) add('text sticks out of its box', `"${t}"`);
    if ((box.left < -2 && box.right > 0) || (box.right > W + 2 && box.left < W)) if (s.overflowX === 'visible' && ![...ancestors(e)].some((a) => getComputedStyle(a).overflowX !== 'visible')) add('text runs off the screen', `"${t}"`);
    if (/\b(undefined|NaN|\[object Object\]|Invalid Date)\b|\{\{|^null$|^(?!www\.)[a-z]+(\.[a-zA-Z_]+){2,}$/.test(t) && !/\.(com|org|net|io|eu|de|at|ch|uk|fr|test|local)$/.test(t) && !e.closest('code,pre')) add('raw value', `"${t}"`);
    if (/Ã.|â€|�/.test(t)) add('broken characters', `"${t}"`);
    if (e.scrollWidth > e.clientWidth + 1 && /hidden|clip/.test(s.overflowX) && e.clientWidth) add('text cut off', `"${t}" shows ${Math.round(e.clientWidth / e.scrollWidth * 100)} %`);
    const bg = behind(e), fg = rgba(s.color);
    let shown = fg[3]; for (let a = e; a; a = a.parentElement) shown *= +getComputedStyle(a).opacity;
    if (bg) for (const i of [0, 1, 2]) fg[i] = fg[i] * shown + bg[i] * (1 - shown);
    if (bg && shown > 0.1 && !e.closest(':disabled,[aria-disabled=true]')) {
      const [a, b] = [light(fg), light(bg)].sort((x, y) => y - x), ratio = (a + 0.05) / (b + 0.05), big = parseFloat(s.fontSize) >= 24 || (parseFloat(s.fontSize) >= 18.6 && +s.fontWeight >= 700);
      if (ratio < (big ? 3 : 4.5) && !onPicture(e)) add('low contrast', `${ratio.toFixed(1)} : 1 "${t}"`);
    }
  }
  scrollTo(0, 0);
  for (const i of all.filter((e) => e.matches('img'))) if (i.complete && !i.naturalWidth) add('picture missing', i.getAttribute('src')?.slice(0, 80)); else if (i.naturalWidth && getComputedStyle(i).objectFit === 'fill' && Math.abs(i.clientWidth / i.clientHeight / (i.naturalWidth / i.naturalHeight) - 1) > 0.05) add('picture distorted', where(i) + ' ' + (i.getAttribute('src') ?? '').slice(0, 60));
  if (/user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b/.test(document.querySelector('meta[name=viewport]')?.content ?? '')) add('zooming is locked', 'meta viewport');

  // What cannot be looked into from here, and the part of the page that scrolls by itself.
  const shadows = all.filter((e) => e.shadowRoot).length, frames = all.filter((e) => e.matches('iframe,frame')).length;
  if (shadows || frames) add('NOT MEASURED, only in the picture', `${frames} iframes, ${shadows} elements with a shadow root`);
  const inner = all.filter((e) => /auto|scroll/.test(getComputedStyle(e).overflowY) && e.scrollHeight > e.clientHeight * 1.1 && e.clientHeight > innerHeight / 2 && e.clientWidth > W / 2)[0];

  const words = (f) => { let n = 0; const w = document.createTreeWalker(document.body, 4); while (w.nextNode()) { const e = w.currentNode.parentElement; if (e && seen(e) && (!f || e.getBoundingClientRect().top < innerHeight)) n += w.currentNode.data.trim().split(/\s+/).filter(Boolean).length; } return n; };
  const kinds = controls.filter((e) => !e.matches('input[type=checkbox],input[type=radio],input[type=range]')).map((e) => {
    const s = getComputedStyle(e), box = parseFloat(s.borderTopWidth) > 0 && s.borderTopStyle !== 'none' || rgba(s.backgroundColor)[3] > 0.02;
    if (e.matches('a') && !box) return null;
    const kind = e.matches('input,textarea') ? 'field' : e.matches('select') ? 'select' : e.matches('[role=tab]') ? 'tab' : e.matches('summary') ? 'summary' : 'button';
    e.dataset.uiLook = String((window.__n = (window.__n ?? 0) + 1));
    return { n: window.__n, ok: !bad.has(e), kind, text: name(e), look: [Math.round(e.getBoundingClientRect().height) + ' px high', s.fontSize + ' ' + s.fontWeight, 'radius ' + s.borderTopLeftRadius, 'background ' + s.backgroundColor, 'text ' + s.color, parseFloat(s.borderTopWidth) > 0 && s.borderTopStyle !== 'none' ? `border ${s.borderTopWidth} ${s.borderTopColor}` : 'no border', s.fontFamily.split(',')[0]] };
  }).filter(Boolean);
  return { out, kinds, words: words(false), first: words(true), screens: +(document.documentElement.scrollHeight / innerHeight).toFixed(1), inner: inner && { where: where(inner), screens: +(inner.scrollHeight / inner.clientHeight).toFixed(1) } };
}

function focusless() {
  const pick = (e) => { const s = getComputedStyle(e); return [s.outlineStyle + s.outlineWidth + s.outlineColor, s.boxShadow, s.borderColor + s.borderWidth, s.backgroundColor, s.textDecorationLine, s.color].join('|'); }, bad = [];
  for (const e of [...document.querySelectorAll('button,a[href],input:not([type=hidden]),select,textarea,summary,[tabindex="0"]')].filter((e) => e.offsetParent && !e.disabled).slice(0, 60)) {
    e.blur(); const before = pick(e), up = e.parentElement && pick(e.parentElement); e.focus({ preventScroll: true });
    if (document.activeElement === e && pick(e) === before && (!e.parentElement || pick(e.parentElement) === up)) bad.push(e.innerText?.trim().slice(0, 30) || e.getAttribute('aria-label') || e.tagName.toLowerCase());
    e.blur();
  }
  return bad;
}

mkdirSync(folder, { recursive: true });
const pw = playwright();
const browser = await pw[engine].launch().catch(async (e) => engine === 'chromium' ? pw.chromium.launch({ channel: 'chrome' }).catch(() => fail(e.message.split('\n')[0])) : fail(e.message.split('\n')[0]));
const styles = new Map(), slugs = new Set(), shots = [];
let looks = 0, ran = 0;
for (const url of urls) {
  let slug = (new URL(url).pathname + new URL(url).search).replace(/[^\w-]+/g, '-').replace(/^-|-$/g, '').slice(-50) || 'start';
  while (slugs.has(slug)) slug += '-2';
  slugs.add(slug);
  for (const width of widths) { const before = new Map(); for (const scheme of dark ? ['light', 'dark'] : ['light']) {
    const phone = width < 700, height = phone ? 844 : 800;
    const first = url === urls[0], act = first ? steps : [], spot = first ? at : undefined;
    const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: phone ? 2 : 1, isMobile: phone && engine !== 'firefox', hasTouch: phone, colorScheme: scheme, storageState: state, reducedMotion: 'reduce' });
    const page = await context.newPage(), noise = [], open = new Set();
    page.on('request', (q) => open.add(q)); page.on('requestfinished', (q) => open.delete(q)); page.on('requestfailed', (q) => open.delete(q));
    // Until nothing has been loading for half a second, at most 6 seconds.
    const settle = async () => { for (let calm = 0, n = 0; calm < 5; n++) { if (n > 60) return console.log('- still loading, the picture may be too early'); await page.waitForTimeout(100); calm = open.size ? 0 : calm + 1; } };
    page.on('console', (m) => m.type() === 'error' && noise.push(m.text().slice(0, 160)));
    page.on('pageerror', (e) => noise.push(String(e).slice(0, 160)));
    page.on('response', (r) => r.status() >= 400 && noise.push(`${r.status()} ${r.url().slice(0, 120)}`));
    const label = `${slug}-${width}${scheme === 'dark' ? '-dark' : ''}${act.length ? '-open' : ''}${spot ? '-at' : ''}`;
    console.log(`\n## ${url} · ${width} px${scheme === 'dark' ? ' · dark' : ''}${act.length ? ' · after ' + act.map((c) => c.on + (c.text ?? '' ? ` = ${c.text}` : '')).join(', ') : ''}`);
    try {
      const answer = await page.goto(url, { waitUntil: 'load', timeout: 30000 });
      await settle();
      for (const c of act) await (c.text === undefined ? page.locator(c.on).first().click({ timeout: 5000 }) : page.locator(c.on).first().fill(c.text, { timeout: 5000 }));
      if (act.length) { ran++; await settle(); }
      if (spot) await page.locator(spot).first().evaluate((e) => e.scrollIntoView({ block: 'center', behavior: 'instant' }));
      if (answer && new URL(page.url()).pathname !== new URL(url).pathname) console.log(`- ended up at ${page.url()}`);
      const tall = await page.evaluate(() => document.documentElement.scrollHeight), show = Math.min(tall, height * 2);
      const file = path.join(folder, label + '.png');
      await page.screenshot({ path: file, fullPage: !act.length && !spot, ...(act.length || spot ? {} : { clip: { x: 0, y: 0, width, height: Math.max(show, height) } }) });
      shots.push({ file, slug, width, scheme });
      const m = await page.evaluate(measure, { phone, opened: act.length > 0 });
      console.log(`${file}\n- ${m.first} words on the first screen, ${m.words} in all, ${m.screens} screens long${tall > show ? ', THE PICTURE SHOWS ONLY THE FIRST 2, use --at for what is further down' : ''}`);
      if (m.inner) console.log(`- ${m.inner.where.slice(0, 60)} scrolls by itself and is ${m.inner.screens} screens long, THE PICTURE SHOWS ONLY ITS BEGINNING, use --at for the rest`);
      if (scheme === 'light') { await page.keyboard.press('Tab'); const f = await page.evaluate(focusless); if (f.length) m.out['no visible focus with the keyboard'] = f; }
      let same = 0;
      for (const [k, v] of Object.entries(m.out)) {
        const all = k.startsWith('touch') ? v.sort((a, b) => a.size - b.size).map((x) => x.text) : v;
        const list = [...new Set(all)].map((t) => { const n = all.filter((x) => x === t).length; return n > 1 ? `${n}× ${t}` : t; });
        if (scheme === 'dark' && before.get(k) === list.join()) { same++; continue; }
        if (scheme === 'light') before.set(k, list.join());
        console.log(`- ${k} (${v.length}): ${list.slice(0, 6).join(' · ')}${list.length > 6 ? ` · and ${list.length - 6} more` : ''}`);
      }
      if (same) console.log(`- ${same} more, the same as in the light one`);
      if (noise.length) console.log(`- errors in the browser (${noise.length}): ${[...new Set(noise)].slice(0, 4).join(' · ')}`);
      if (width === Math.max(...widths) && scheme === 'light') for (const k of m.kinds) {
        const id = k.kind + ' · ' + k.look.join(' · '), s = styles.get(id) ?? { ...k, id, count: 0, pages: new Set() };
        if (k.ok && !s.crop && styles.size < 48) s.crop = await page.locator(`[data-ui-look="${k.n}"]`).screenshot({ timeout: 2000, animations: 'disabled' }).then((b) => b.toString('base64')).catch(() => null);
        s.count++; s.pages.add(slug); styles.set(id, s);
      }
      looks++;
    } catch (e) { console.log(`- could not be looked at: ${e.message.split('\n')[0]}`); }
    await context.close();
  } }
}
const esc = (t) => t.replace(/[<&]/g, (c) => (c === '<' ? '&lt;' : '&amp;'));
const data = (file) => 'data:image/png;base64,' + readFileSync(file).toString('base64');
const sheets = [];
for (const width of widths) {
  // One row for light, one for dark, the pages in the order given; at most four in a row.
  const own = shots.filter((s) => s.width === width), cols = Math.min(4, new Set(own.map((s) => s.slug)).size || 1), each = width < 700 ? 380 : cols > 2 ? 620 : 900;
  if (!own.length) continue;
  const page = await browser.newPage({ viewport: { width: cols * (each + 20) + 20, height: 300 } });
  await page.setContent(`<style>body{margin:20px;background:#888;font:bold 16px sans-serif;display:grid;gap:20px;grid-template-columns:repeat(${cols},${each}px);align-items:start}img{width:100%;display:block;max-height:${width < 700 ? 1650 : 1130}px;object-fit:cover;object-position:top}</style>` +
    ['light', 'dark'].flatMap((k) => own.filter((s) => s.scheme === k)).map((s) => `<div>${esc(s.slug)}${s.scheme === 'dark' ? ' · dark' : ''}<img src="${data(s.file)}"></div>`).join(''), { waitUntil: 'load' });
  const file = path.join(folder, `side-by-side-${width}${steps.length ? '-open' : ''}.png`);
  await page.screenshot({ path: file, fullPage: true });
  await page.close();
  sheets.push(file);
}
const list = [...styles.values()].sort((a, b) => a.kind.localeCompare(b.kind) || b.count - a.count);
if (list.length) {
  const total = list.reduce((n, s) => n + s.count, 0);
  console.log(`\n## Buttons and fields at ${Math.max(...widths)} px: ${total} in ${list.length} looks`);
  list.slice(0, 30).forEach((s, i) => console.log(`${i + 1}. ${s.count}× ${s.id} · e.g. "${s.text}" on ${[...s.pages].slice(0, 3).join(', ')}`));
  const page = await browser.newPage({ viewport: { width: 1200, height: 400 } });
  await page.setContent(`<style>body{font:13px sans-serif;margin:16px;display:grid;grid-template-columns:repeat(4,1fr);gap:14px;align-items:start;background:#ddd}div{background:#fff;padding:8px;overflow:hidden}img{max-width:100%;display:block;margin-bottom:6px}</style>` +
    list.map((s, i) => s.crop ? `<div><img src="data:image/png;base64,${s.crop}">${i + 1}. ${s.count}× ${s.kind}<br>${esc([...s.pages].slice(0, 3).join(', '))}</div>` : '').join(''));
  const file = path.join(folder, steps.length ? 'controls-open.png' : 'controls.png');
  writeFileSync(file, await page.screenshot({ fullPage: true }));
  sheets.push(file);
}
if (ran > 1) console.log(`\nThe steps ran ${ran} times, once for each width and colour scheme.`);
if (sheets.length) console.log('\nOpen these, they hold everything above:\n' + sheets.join('\n'));
await browser.close();
if (!looks) process.exit(1);

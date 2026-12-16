// Downloads full-resolution public-domain scans (Wikimedia Commons) and typed
// texts (Wikisource) for Clio's primary sources, as listed in
// tools/archive-sources.json. Run from the repository root on a machine with
// internet access (the "Archive" workflow does this on GitHub):
//   npm install --no-save node-html-parser && node tools/fetch-archive.mjs
// Writes img/hi/*.jpg, data/texts/*.txt and data/archive.json, plus a report
// in archive-report.md. Images not marked public domain are skipped.
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { parse } from 'node-html-parser';

const UA = 'ClioArchiveBot/1.0 (https://github.com/shanbill510/clio; educational site)';
const WIDTH = 2400;
const list = JSON.parse(readFileSync('tools/archive-sources.json', 'utf8'));
const out = existsSync('data/archive.json') ? JSON.parse(readFileSync('data/archive.json', 'utf8')) : {};
const report = [];
mkdirSync('img/hi', { recursive: true });
mkdirSync('data/texts', { recursive: true });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function getJSON(url) {
  for (let i = 0; i < 3; i++) {
    const r = await fetch(url, { headers: { 'user-agent': UA } });
    if (r.ok) return r.json();
    await sleep(2000 * (i + 1));
  }
  throw new Error(`HTTP error for ${url}`);
}
const PD = /public domain|^pd|cc0|no restrictions/i;

async function commonsImage(title, page, outFile) {
  const p = new URLSearchParams({ action: 'query', titles: title, prop: 'imageinfo', iiprop: 'url|size|extmetadata|mime', format: 'json', formatversion: '2' });
  if (page) p.set('iiurlparam', `page${page}-${WIDTH}px`); else p.set('iiurlwidth', String(WIDTH));
  const j = await getJSON('https://commons.wikimedia.org/w/api.php?' + p);
  const pg = j.query.pages[0];
  if (pg.missing) return { ok: false, why: 'not found on Commons' };
  const ii = pg.imageinfo[0], md = ii.extmetadata || {};
  const lic = (md.LicenseShortName && md.LicenseShortName.value) || (md.License && md.License.value) || '';
  if (!PD.test(lic)) return { ok: false, why: `licence is "${lic}", not public domain` };
  const url = ii.thumburl || ii.url;
  const r = await fetch(url, { headers: { 'user-agent': UA } });
  if (!r.ok) return { ok: false, why: `download failed (${r.status})` };
  const buf = Buffer.from(await r.arrayBuffer());
  if (!/^image\/jpeg/.test(r.headers.get('content-type') || '')) return { ok: false, why: `not a JPEG (${r.headers.get('content-type')})` };
  writeFileSync(outFile, buf);
  return { ok: true, file: outFile, w: ii.thumbwidth || ii.width, h: ii.thumbheight || ii.height, bytes: buf.length, license: lic, source: ii.descriptionurl };
}

const norm = (t) => t.toLowerCase().replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"').replace(/\s+/g, ' ');
async function wikisourcePage(title) {
  const p = new URLSearchParams({ action: 'parse', page: title, prop: 'text', redirects: '1', format: 'json', formatversion: '2' });
  const j = await getJSON('https://en.wikisource.org/w/api.php?' + p);
  if (j.error) return null;
  const root = parse(j.parse.text);
  root.querySelectorAll('style,script,sup.reference,.ws-noexport,.wst-header,.ws-header,.mw-editsection,.navbox,.licenseContainer,.wst-license,.mw-references-wrap,ol.references,.noprint,.ws-summary,figure,figcaption,.thumb,.thumbcaption,.gallery,table.toccolours').forEach((n) => n.remove());
  const text = root.structuredText.replace(/\[edit\]/g, '').replace(/[ \t]+\n/g, '\n').replace(/\n{3,}/g, '\n\n').trim();
  return { title: j.parse.title, text };
}
// Accept a page only if it contains the passage in "must", so a wrong page is never used.
async function wikisourceText(spec) {
  const ok = (r) => r && r.text.length >= 150 && (!spec.must || norm(r.text).includes(norm(spec.must)));
  let res = await wikisourcePage(spec.wikisource);
  if (!ok(res)) {
    res = null;
    const p = new URLSearchParams({ action: 'query', list: 'search', srsearch: spec.search || `"${spec.must}"`, srnamespace: '0', srlimit: '6', format: 'json', formatversion: '2' });
    const j = await getJSON('https://en.wikisource.org/w/api.php?' + p);
    for (const hit of j.query.search) {
      await sleep(800);
      const r = await wikisourcePage(hit.title);
      if (ok(r) && r.text.length < 40000) { res = r; break; }
    }
  }
  if (!res) return { ok: false, why: `no Wikisource page containing "${spec.must}" was found` };
  return { ok: true, title: res.title, text: res.text, source: 'https://en.wikisource.org/wiki/' + encodeURIComponent(res.title.replace(/ /g, '_')) };
}

for (const item of list) {
  const rec = out[item.doc] || {};
  for (const [i, im] of (item.images || []).entries()) {
    const file = `img/hi/${item.doc.replace(/^d-/, '')}-${i + 1}.jpg`;
    try {
      const r = await commonsImage(im.commons, im.page, file);
      if (r.ok) {
        rec.images = rec.images || [];
        rec.images[i] = { file, label: im.label, w: r.w, h: r.h, license: r.license, source: r.source };
        report.push(`- ✅ ${item.doc} image ${i + 1}: ${r.w}×${r.h}, ${Math.round(r.bytes / 1024)} KB, ${r.license} — ${r.source}`);
      } else report.push(`- ⚠️ ${item.doc} image ${i + 1} (${im.commons}): ${r.why}`);
    } catch (e) { report.push(`- ⚠️ ${item.doc} image ${i + 1}: ${e.message}`); }
    await sleep(1500);
  }
  if (item.text) {
    try {
      const r = await wikisourceText(item.text);
      if (r.ok) {
        const file = `data/texts/${item.doc}.txt`;
        writeFileSync(file, r.text + '\n');
        rec.text = { file, title: r.title, source: r.source };
        report.push(`- ✅ ${item.doc} text: "${r.title}", ${r.text.length} characters — ${r.source}`);
      } else report.push(`- ⚠️ ${item.doc} text: ${r.why}`);
    } catch (e) { report.push(`- ⚠️ ${item.doc} text: ${e.message}`); }
    await sleep(1500);
  }
  if (Object.keys(rec).length) out[item.doc] = rec;
}

writeFileSync('data/archive.json', JSON.stringify(out, null, 1) + '\n');
writeFileSync('archive-report.md', `# Archive download report\n\n${report.join('\n')}\n`);
console.log(report.join('\n'));

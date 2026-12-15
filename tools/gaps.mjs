// Lists paragraphs that have no checked source yet ("needs a source" on the site).
// Run from the repository root: node tools/gaps.mjs [--json]
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const html = readFileSync('index.html', 'utf8');

// Pull one `const NAME=<literal>;` out of the page and evaluate just that literal.
function literal(name) {
  const start = html.indexOf(`const ${name}=`);
  if (start < 0) throw new Error(`index.html has no const ${name}`);
  let i = start + `const ${name}=`.length;
  const open = html[i], close = open === '{' ? '}' : ']';
  let depth = 0, quote = null;
  for (let j = i; j < html.length; j++) {
    const c = html[j];
    if (quote) { if (c === '\\') { j++; continue; } if (c === quote) quote = null; continue; }
    if (c === '"' || c === "'" || c === '`') { quote = c; continue; }
    if (c === open) depth++;
    else if (c === close && --depth === 0) return vm.runInNewContext('(' + html.slice(i, j + 1) + ')');
  }
  throw new Error(`Could not read const ${name}`);
}

const PROF = literal('PROF'), EVTD = literal('EVTD'), CITES = literal('CITES');
const names = {};
for (const m of html.matchAll(/\{id:'([a-z0-9-]+)',t:'(per|evt)',n:'((?:[^'\\]|\\.)*)'/g)) names[m[1]] = m[3].replace(/\\'/g, "'");

// Approved citations added through data/edits.json count too.
let extra = new Set();
try {
  for (const e of JSON.parse(readFileSync('data/edits.json', 'utf8'))) if (e.kind === 'cite' && e.key) extra.add(e.key);
} catch { /* no data file */ }

const cited = (k) => (CITES[k] && CITES[k].length) || extra.has(k);
const gaps = [];
for (const [id, p] of Object.entries(PROF)) (p.bio || []).forEach((t, i) => {
  const key = `${id}:${i}`;
  if (!cited(key)) gaps.push({ key, item: names[id] || id, type: 'person', text: t });
});
const PART = { bg: 'Background', wh: 'What happened', wy: 'Why it mattered' };
for (const [id, parts] of Object.entries(EVTD)) ['bg', 'wh', 'wy'].forEach((k, i) => {
  const key = `${id}:${k}`;
  if (parts[i] && !cited(key)) gaps.push({ key, item: `${names[id] || id} (${PART[k]})`, type: 'event', text: parts[i] });
});

if (process.argv.includes('--json')) console.log(JSON.stringify(gaps, null, 1));
else {
  console.log(`${gaps.length} paragraphs need a source.\n`);
  for (const g of gaps) console.log(`- ${g.key}  ${g.item}\n    ${g.text.slice(0, 160)}${g.text.length > 160 ? '…' : ''}`);
}

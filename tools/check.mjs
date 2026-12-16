// Checks Clio's code and data. Run from the repository root: node tools/check.mjs
import { readFileSync, writeFileSync, existsSync, mkdtempSync, rmSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import vm from 'node:vm';

const problems = [];
const fail = (msg) => problems.push(msg);

// 1. Every inline script must parse.
const html = readFileSync('index.html', 'utf8');
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
if (!scripts.length) fail('index.html has no inline scripts.');
const dir = mkdtempSync(join(tmpdir(), 'clio-'));
try {
  scripts.forEach((code, i) => {
    const f = join(dir, `script-${i}.js`);
    writeFileSync(f, code);
    try { execFileSync(process.execPath, ['--check', f], { stdio: 'pipe' }); }
    catch (e) { fail(`Script ${i + 1} in index.html does not parse:\n${e.stderr}`); }
  });
} finally { rmSync(dir, { recursive: true, force: true }); }

// 2. Images that index.html points to must exist.
for (const m of html.matchAll(/['"](img\/[a-z0-9./_-]+\.(?:jpg|png|webp))['"]/gi)) {
  if (!existsSync(m[1])) fail(`index.html points to a missing image: ${m[1]}`);
}

// 3b. data/archive.json: every scan and typed text it lists must exist.
if (existsSync('data/archive.json')) {
  let ar = {};
  try { ar = JSON.parse(readFileSync('data/archive.json', 'utf8')); } catch (e) { fail(`data/archive.json is not valid JSON: ${e.message}`); }
  for (const [doc, v] of Object.entries(ar)) {
    for (const im of v.images || []) if (!im || !/^img\/hi\/[a-z0-9-]+\.jpg$/.test(im.file) || !existsSync(im.file)) fail(`data/archive.json ${doc}: missing or badly named scan ${im && im.file}`);
    if (v.text && (!/^data\/texts\/[a-z0-9-]+\.txt$/.test(v.text.file) || !existsSync(v.text.file))) fail(`data/archive.json ${doc}: missing typed text ${v.text.file}`);
  }
}
// 3d. the map outlines must load.
if (!existsSync('data/map-states.json')) fail('data/map-states.json (the map outlines) is missing.');
else { try { const m = JSON.parse(readFileSync('data/map-states.json', 'utf8')); if (!Array.isArray(m.states) || m.states.length < 40) fail('data/map-states.json looks incomplete.'); } catch (e) { fail(`data/map-states.json is not valid JSON: ${e.message}`); } }
// 3c. data/agenda.json: the helpers' shared to-do list.
if (existsSync('data/agenda.json')) {
  let ag = null;
  try { ag = JSON.parse(readFileSync('data/agenda.json', 'utf8')); } catch (e) { fail(`data/agenda.json is not valid JSON: ${e.message}`); }
  if (ag) {
    if (!Array.isArray(ag.items) || !Array.isArray(ag.leads)) fail('data/agenda.json needs "items" and "leads" lists.');
    const seen = new Set();
    for (const it of ag.items || []) {
      if (!it || typeof it.id !== 'string' || seen.has(it.id)) fail(`data/agenda.json: missing or repeated id ${it && it.id}`);
      else seen.add(it.id);
      if (!['open', 'proposed', 'blocked', 'done'].includes(it && it.status)) fail(`data/agenda.json ${it && it.id}: status must be open, proposed, blocked or done`);
      if (!it || typeof it.title !== 'string' || !it.title) fail(`data/agenda.json ${it && it.id}: needs a title`);
    }
    for (const l of ag.leads || []) if (!l || !/^https:\/\//.test(l.url || '')) fail('data/agenda.json: every lead needs an https url');
  }
}
// 3. data/edits.json must be a valid list of known edit kinds.
let edits = [];
try { edits = JSON.parse(readFileSync('data/edits.json', 'utf8')); }
catch (e) { fail(`data/edits.json is not valid JSON: ${e.message}`); }
if (!Array.isArray(edits)) fail('data/edits.json must be a list.');
const KINDS = new Set(['item', 'link', 'portrait', 'ref', 'cite', 'addition']);
const ids = new Set();
const isUrl = (u) => typeof u === 'string' && /^https?:\/\//.test(u);
for (const [i, e] of (Array.isArray(edits) ? edits : []).entries()) {
  const at = `data/edits.json entry ${i + 1}`;
    if (e.kind === 'item' && (e.lat !== undefined || e.lon !== undefined)) {
      const la = +e.lat, lo = +e.lon;
      if (!(la > 24 && la < 50 && lo > -125 && lo < -66)) fail(`${at} (item) lat/lon must be a place in the lower 48 states, e.g. "lat":38.81,"lon":-77.52`);
    }
  if (!e || typeof e !== 'object') { fail(`${at} is not an object.`); continue; }
  if (!KINDS.has(e.kind)) fail(`${at} has an unknown kind: ${e.kind}`);
  if (!e._id) fail(`${at} has no _id.`);
  else if (ids.has(e._id)) fail(`${at} repeats the _id ${e._id}.`);
  else ids.add(e._id);
  if (e.kind === 'portrait') {
    if (!/^img\/portraits\/[a-z0-9-]+\.jpg$/.test(e.file || '')) fail(`${at} (portrait ${e.key}) needs file: img/portraits/<name>.jpg`);
    else if (!existsSync(e.file)) fail(`${at} points to a missing file: ${e.file}`);
    if (!e.credit) fail(`${at} (portrait ${e.key}) has no credit.`);
    if (!e.rights) fail(`${at} (portrait ${e.key}) has no rights statement.`);
  }
  if (e.kind === 'ref' && (!e.ref || !e.ref.title)) fail(`${at} (source ${e.id}) has no title.`);
  if (e.kind === 'ref' && e.ref && e.ref.url && !isUrl(e.ref.url)) fail(`${at} (source ${e.id}) has a link that is not http(s).`);
  if (e.kind === 'addition' && !(Array.isArray(e.refs) && e.refs.length)) fail(`${at} (addition) cites no source.`);
  if (e.kind === 'cite' && !(typeof e.ref === 'string' && e.ref && typeof e.key === 'string')) fail(`${at} (cite) needs a key and a ref.`);
  if (e.kind === 'item' && (!e.node || !e.node.id || !e.node.n)) fail(`${at} (item) needs node.id and node.n.`);
}

// 4. Content rules for data/edits.json: ids, targets, sources and quotes must line up.
function literal(name) {
  const start = html.indexOf(`const ${name}=`);
  if (start < 0) return null;
  const i = start + `const ${name}=`.length, open = html[i], close = open === '{' ? '}' : ']';
  let depth = 0, quote = null;
  for (let j = i; j < html.length; j++) {
    const c = html[j];
    if (quote) { if (c === '\\') { j++; continue; } if (c === quote) quote = null; continue; }
    if (c === '"' || c === "'" || c === '`') { quote = c; continue; }
    if (c === open) depth++;
    else if (c === close && --depth === 0) return vm.runInNewContext('(' + html.slice(i, j + 1) + ')');
  }
  return null;
}
const REFS = literal('REFS') || {}, PROF = literal('PROF') || {}, EVTD = literal('EVTD') || {};
const baseIds = new Set([...html.matchAll(/\{id:'([a-z0-9-]+)',t:'/g)].map((m) => m[1]));
const list = Array.isArray(edits) ? edits : [];
const newIds = new Set(list.filter((e) => e.kind === 'item' && e.node).map((e) => e.node.id));
const allIds = new Set([...baseIds, ...newIds]);
const edRefs = Object.fromEntries(list.filter((e) => e.kind === 'ref').map((e) => [e.id, e.ref || {}]));
const norm = (t) => String(t || '').replace(/[‘’]/g, "'").replace(/[“”]/g, '"').replace(/[–—]/g, '-').replace(/\s+/g, ' ').trim().toLowerCase();
const refExists = (r) => r in REFS || r in edRefs || (typeof r === 'string' && baseIds.has(r));
const paraExists = (k) => {
  const [id, part] = String(k).split(':');
  if (PROF[id] && /^\d+$/.test(part)) return +part < (PROF[id].bio || []).length;
  if (EVTD[id]) return ['bg', 'wh', 'wy'].includes(part);
  return false;
};
const TYPES = new Set(['doc', 'per', 'evt', 'idea', 'book']);
const quoteIn = (q, r) => { const ex = edRefs[r] && edRefs[r].excerpt; return !ex || norm(ex).includes(norm(q)); };
list.forEach((e, i) => {
  const at = `data/edits.json entry ${i + 1}`;
  if (e.kind === 'ref' && !/^r-ed-[a-z0-9-]{3,80}$/.test(e.id || '')) fail(`${at} (source) id must look like r-ed-some-name.`);
  if (e.kind === 'item' && e.node) {
    if (!/^ed-[a-z0-9-]{2,70}$/.test(e.node.id || '')) fail(`${at} (item) id must look like ed-some-name.`);
    if (!TYPES.has(e.node.t)) fail(`${at} (item ${e.node.id}) has an unknown type: ${e.node.t}`);
    if (baseIds.has(e.node.id)) fail(`${at} (item ${e.node.id}) repeats an id that already exists.`);
  }
  if (e.kind === 'link') {
    if (!allIds.has(e.from)) fail(`${at} (link) starts from an unknown item: ${e.from}`);
    if (!allIds.has(e.to)) fail(`${at} (link) points to an unknown item: ${e.to}`);
  }
  if (e.kind === 'addition') {
    if (!allIds.has(e.target)) fail(`${at} (addition) is for an unknown item: ${e.target}`);
    for (const r of e.refs || []) if (!refExists(r)) fail(`${at} (addition) cites an unknown source: ${r}`);
    if (!e.quote) fail(`${at} (addition) needs the supporting quote from its source.`);
    else if (!(e.refs || []).some((r) => quoteIn(e.quote, r))) fail(`${at} (addition) quote is not found word for word in its source's excerpt.`);
  }
  if (e.kind === 'cite') {
    if (!refExists(e.ref)) fail(`${at} (cite) cites an unknown source: ${e.ref}`);
    if (!paraExists(e.key)) fail(`${at} (cite) is for an unknown paragraph: ${e.key}`);
    if (!e.quote) fail(`${at} (cite) needs the supporting quote from its source.`);
    else if (!quoteIn(e.quote, e.ref)) fail(`${at} (cite) quote is not found word for word in its source's excerpt.`);
  }
});

if (problems.length) {
  console.error(`Found ${problems.length} problem${problems.length > 1 ? 's' : ''}:\n`);
  for (const p of problems) console.error(`- ${p}`);
  process.exit(1);
}
console.log(`All checks passed: ${scripts.length} scripts, ${edits.length} data entries.`);

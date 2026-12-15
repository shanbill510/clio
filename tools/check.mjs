// Checks Clio's code and data. Run from the repository root: node tools/check.mjs
import { readFileSync, writeFileSync, existsSync, mkdtempSync, rmSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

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

if (problems.length) {
  console.error(`Found ${problems.length} problem${problems.length > 1 ? 's' : ''}:\n`);
  for (const p of problems) console.error(`- ${p}`);
  process.exit(1);
}
console.log(`All checks passed: ${scripts.length} scripts, ${edits.length} data entries.`);

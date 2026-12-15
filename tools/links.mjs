// Checks every outside link in Clio and prints a Markdown report.
// Run from the repository root: node tools/links.mjs > report.md
// Exits 0 always; the report says what needs attention.
import { readFileSync } from 'node:fs';

const text = readFileSync('index.html', 'utf8') + '\n' + readFileSync('data/edits.json', 'utf8');
const SKIP = /fonts\.(googleapis|gstatic)\.com|github\.com\/\$\{|claude\.ai|creativecommons\.org|example\.(com|org)/;
const urls = [...new Set([...text.matchAll(/https?:\/\/[^\s"'<>`)\]\\]+/g)].map((m) => m[0].replace(/[.,;:]+$/, '')))]
  .filter((u) => !SKIP.test(u) && !u.includes('${'));

const UA = 'Mozilla/5.0 (compatible; ClioLinkCheck/1.0; +https://github.com)';
async function check(url) {
  for (const method of ['HEAD', 'GET']) {
    try {
      const res = await fetch(url, { method, redirect: 'follow', headers: { 'user-agent': UA }, signal: AbortSignal.timeout(20000) });
      if (res.ok) return { url, status: res.status, kind: 'ok' };
      if (method === 'HEAD' && [403, 405, 400, 501].includes(res.status)) continue; // some sites refuse HEAD
      if ([404, 410].includes(res.status)) return { url, status: res.status, kind: 'broken' };
      return { url, status: res.status, kind: 'hand' }; // 401/403/429/5xx: often bot blocking
    } catch (e) {
      if (method === 'HEAD') continue;
      const dns = /ENOTFOUND|EAI_AGAIN/.test(String(e.cause?.code || e.message));
      return { url, status: dns ? 'no such site' : 'no response', kind: dns ? 'broken' : 'hand' };
    }
  }
  return { url, status: '?', kind: 'hand' };
}

const results = [];
const queue = [...urls];
await Promise.all(Array.from({ length: 6 }, async () => { while (queue.length) results.push(await check(queue.shift())); }));

const broken = results.filter((r) => r.kind === 'broken'), hand = results.filter((r) => r.kind === 'hand');
if (results.length > 10 && broken.length + hand.length > results.length * 0.6) {
  console.log(`Checked ${results.length} links on ${new Date().toISOString().slice(0, 10)}, but ${broken.length + hand.length} failed. That usually means the checker itself couldn't reach the internet, so no list this time. Run the workflow again later.`);
  process.exit(0);
}
const line = (r) => `- [ ] ${r.url} (${r.status})`;
console.log(`Checked ${results.length} links on ${new Date().toISOString().slice(0, 10)}.\n`);
if (!broken.length && !hand.length) console.log('Every link answered. Nothing to do.');
if (broken.length) console.log(`## Broken (${broken.length})\n\nThese pages are gone. Find the new address or a replacement source.\n\n${broken.map(line).join('\n')}\n`);
if (hand.length) console.log(`## Check by hand (${hand.length})\n\nThese sites refused the checker or didn't answer. Many block automated visitors, so open each one in a browser before changing anything.\n\n${hand.map(line).join('\n')}\n`);

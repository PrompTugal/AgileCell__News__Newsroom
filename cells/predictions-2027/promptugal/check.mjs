// Checks promptugal/entries.json against PrompTugal.news's own validator, and the reader versions against the style rules.
// Usage: node promptugal/check.mjs   (from anywhere; Node 22, no dependencies). Exits 1 on any failure.
//
// 1. The site's real code: checkStories and fromArticles from the read-only website clone, on (a) the entries as
//    proposed (publish false), (b) a copy with publish forced true, so every ready-story check runs, and (c) that copy
//    without verification, to show nothing else fails. Towns come from the Editor's towns.json at a pinned commit.
// 2. Style: the reader .md files and each entry's headline, standfirst and body: banned words, em and en dashes,
//    quotation marks, a teaser of 160 characters or fewer, he/she pronouns (they/them), and that each image exists.
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { checkStories, fromArticles } from '/home/user/promptugal/promptugal__news__website/build/content.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const TOWNS_URL = 'https://raw.githubusercontent.com/PrompTugal/PrompTugal__Agent__Editor/21462fb2e30aba53aaa79c14cdb19bb34eb794ac/site/factory/dinis-cruz/account-f/lets/towns.json';
const doc = JSON.parse(readFileSync(join(here, 'entries.json'), 'utf8'));
const failures = [];
const say = (s) => console.log(s);

// Towns, read-only from the pinned Editor commit.
let towns = null;
try {
  const res = await fetch(TOWNS_URL);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  towns = (await res.json()).towns;
  say(`towns.json: read at 21462fb (${Object.keys(towns).length} entries; international -> ${towns.international && towns.international.region})`);
} catch (e) {
  say(`towns.json: could not be read (${e.message}); town and region checks skipped`);
}

const copy = (f) => ({ ...doc, articles: doc.articles.map((a) => f(structuredClone(a))) });
const run = (label, d, expected = null) => {
  try {
    const { ready, held } = checkStories(fromArticles(d), towns);
    say(`site validator, ${label}: OK (${ready.length} ready, ${held.length} held)`);
  } catch (e) {
    const lines = String(e.message).split('\n').slice(1).map((l) => l.trim());
    const other = lines.filter((l) => !(expected && expected.test(l)));
    if (other.length) { failures.push(...other.map((l) => `${label}: ${l}`)); say(`site validator, ${label}: FAIL\n  ${other.join('\n  ')}`); }
    else say(`site validator, ${label}: OK except the expected rule, on ${lines.length} entries: ${lines[0].replace(/^ready story \S+: /, '')}`);
  }
};
run('as proposed (publish false)', doc);
run('publish forced true', copy((a) => ({ ...a, publish: true })), /a published story is below verification level 2$/);
run('publish forced true, verification set aside', copy((a) => { delete a.verification; return { ...a, publish: true }; }));

// Style.
const BANNED = /\b(perfect|perfectly|unusually|simple|simply|almost|mostly|best|worst|most|least|largest|biggest|greatest|smallest|highest|lowest|strongest|weakest|fastest|finest)\b/gi;
const QUOTE = /["“”„«»]/;
const PRONOUN = /\b(he|she|his|hers|him)\b/gi;
const strip = (t) => t.replace(/\]\([^)]*\)/g, ']').replace(/https?:\/\/\S+/g, '').replace(/`[^`]*`/g, '').replace(/images\/\S+\.png/g, '');
function style(where, text, strict = true) {
  const t = strip(text);
  const found = [];
  const w = [...new Set((t.match(BANNED) || []).map((x) => x.toLowerCase()))];
  if (w.length) found.push(`banned words: ${w.join(', ')}`);
  if (/[—–]/.test(t)) found.push('em or en dash');
  t.split('\n').forEach((l, i) => { if (QUOTE.test(l)) found.push(`quotation mark, line ${i + 1}: ${l.trim().slice(0, 90)}`); });
  const p = [...new Set((t.match(PRONOUN) || []).map((x) => x.toLowerCase()))];
  if (p.length) found.push(`pronouns (use they/them): ${p.join(', ')}`);
  for (const f of found) (strict ? failures : warnings).push(`${where}: ${f}`);
  return found.length;
}
const warnings = [];
const listed = new Set(doc.articles.map((a) => a.slug));
let mdCount = 0;
for (const f of readdirSync(here).filter((f) => f.endsWith('.md') && f !== 'HANDOFF.md').sort()) {
  const text = readFileSync(join(here, f), 'utf8');
  const strict = listed.has(f.replace(/\.md$/, ''));
  mdCount++;
  const fm = /^---\n([\s\S]*?)\n---\n/.exec(text);
  const teaser = fm && /^teaser: (.*)$/m.exec(fm[1]);
  if (teaser && teaser[1].length > 160) (strict ? failures : warnings).push(`${f}: teaser is ${teaser[1].length} characters (160 or fewer)`);
  style(f, fm ? text.slice(fm[0].length) : text, strict);
  for (const m of text.matchAll(/\]\((images\/[^)]+)\)/g)) if (!existsSync(join(here, m[1]))) (strict ? failures : warnings).push(`${f}: missing image ${m[1]}`);
}
for (const a of doc.articles) {
  style(`entry ${a.id}`, [a.headline, a.standfirst, a.body].join('\n'));
  if ((a.standfirst || '').length > 300) failures.push(`entry ${a.id}: standfirst over 300 characters`);
  for (const im of a.images || []) if (!existsSync(join(here, im))) failures.push(`entry ${a.id}: missing image ${im}`);
}
say(`style: ${mdCount} .md files and ${doc.articles.length} entries checked (strict for the ${listed.size} listed articles)`);
for (const w of warnings) say(`  warning (not a listed article): ${w}`);
if (failures.length) { say(`FAIL (${failures.length}):\n  ${failures.join('\n  ')}`); process.exit(1); }
say('check: OK');

// Checks the built site (dist/) against BCN's locked rules in CLAUDE.md.
// Run with `npm test`, which builds first.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';

const dist = new URL('../dist/', import.meta.url).pathname;

function htmlFiles(dir) {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) return name === 'admin' ? [] : htmlFiles(path);
    return name.endsWith('.html') ? [path] : [];
  });
}
const pages = htmlFiles(dist).map((path) => ({
  path: relative(dist, path),
  html: readFileSync(path, 'utf8'),
}));
const text = (html) => html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ');

test('the main pages are built', () => {
  for (const p of ['index.html', 'our-story/index.html', 'programs/index.html', 'employers/index.html', 'resources/index.html', 'contact/index.html', '404.html']) {
    assert.ok(existsSync(join(dist, p)), `${p} is missing`);
  }
});

test('every page has a title and a description', () => {
  for (const { path, html } of pages) {
    assert.match(html, /<title>[^<]+<\/title>/, `${path}: no title`);
    assert.match(html, /<meta name="description" content="[^"]+"/, `${path}: no description`);
  }
});

// Each entry: what must never appear on the public site, and why.
const banned = [
  [/403[\s.-]*889[\s.-]*4257/, 'admin phone stays off the website'],
  [/5,000/, 'community size is 3,000+'],
  [/buy social/i, 'Buy Social Canada was removed; only BEBC #B8001'],
  [/calendly/i, 'booking uses Google Calendar Appointment Schedules'],
  [/whatsapp/i, 'say "sector community groups"'],
  [/co-?found/i, 'Banks is the sole founder; NCL co-hosts are not co-founders'],
  [/olamide/i, 'Olamide goes by "Lami" in public'],
  [/western ?f(inancial|g)/i, 'never mention Western Financial Group'],
  [/licen[cs]e (no|number|#)/i, 'no licence number is held yet'],
  [/sponsorship|immigration help/i, 'never claim immigration or sponsorship help'],
  [/\$\s?\d[\d,]*\s*(CAD|fee)/i, 'BCN Talent fee amount is not set'],
  [/accelerator/i, 'the Employment Accelerator is off the site (Banks, 2026-10-24)'],
  [/mentor conversations/i, 'the mentors did not agree to Mentor Conversations (Banks, 2026-10-24)'],
  [/pre-arrival track/i, 'Pre-Arrival is parked with the Accelerator (context/parked_offers.md)'],
];

test('no page breaks a locked rule', () => {
  for (const { path, html } of pages) {
    const body = text(html);
    for (const [pattern, why] of banned) {
      assert.doesNotMatch(body, pattern, `${path}: ${why}`);
    }
  }
});

test('the BCN Talent guarantee and the referral wording never mix', () => {
  for (const { path, html } of pages) {
    const body = text(html);
    if (/90-day/.test(body)) assert.equal(path, 'employers/index.html', `${path}: 90-day guarantee belongs on the employers page only`);
  }
  const employers = readFileSync(join(dist, 'employers/index.html'), 'utf8');
  const talent = employers.slice(employers.indexOf('BCN Talent</h2>'), employers.indexOf('Community referrals</h2>'));
  const referrals = employers.slice(employers.indexOf('Community referrals</h2>'));
  assert.match(text(talent), /Placed candidates come with a 90-day replacement guarantee\./);
  assert.doesNotMatch(text(talent), /no guarantees/i);
  assert.match(text(referrals), /Community referrals, no vouching, no guarantees\./);
  assert.doesNotMatch(text(referrals), /90-day|pre-screened|screens/i);
});

test('internal links point at pages that exist', () => {
  for (const { path, html } of pages) {
    for (const [, href] of html.matchAll(/href="(\/[^"#?]*)"/g)) {
      const target = href.endsWith('/') ? join(dist, href, 'index.html') : join(dist, href);
      assert.ok(existsSync(target), `${path} links to ${href}, which doesn't exist`);
    }
  }
});

test('the blog editor is published', () => {
  assert.ok(existsSync(join(dist, 'admin/index.html')));
  assert.match(readFileSync(join(dist, 'admin/config.yml'), 'utf8'), /folder: website\/src\/content\/posts/);
});

test('every footer shows the BEBC emblem and #B8001 (Banks, 2026-10-24)', () => {
  for (const { path, html } of pages) {
    const footer = html.slice(html.indexOf('<footer'));
    assert.match(footer, /images\/bebc-emblem\.png/, `${path}: no BEBC emblem in the footer`);
    assert.match(footer, /#B8001/, `${path}: no #B8001 in the footer`);
  }
});

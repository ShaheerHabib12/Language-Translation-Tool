// Tests the text splitter inside index.html, so the browser app and the
// agent skill keep the same rule: every request stays under MyMemory's
// 500-byte limit and nothing is lost. Run: node --test tests/*.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const html = readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const block = html.split('// BEGIN splitIntoChunks')[1].split('// END splitIntoChunks')[0];
const setup = html.match(/const MAX_CHUNK_BYTES = \d+;/)[0];
const { splitIntoChunks, MAX_CHUNK_BYTES } = new Function(`
  ${setup}
  const encoder = new TextEncoder();
  const byteLength = (str) => encoder.encode(str).length;
  ${block.slice(block.indexOf('\n'))}
  return { splitIntoChunks, MAX_CHUNK_BYTES };
`)();
const bytes = (s) => new TextEncoder().encode(s).length;

const cases = {
  short: 'Hello world.',
  'leading punctuation': '...hi there',
  'one long word': 'a'.repeat(1200),
  urdu: 'اردو '.repeat(300),
  'mixed scripts and lines': 'First line\nSecond line!  Third? 你好。'.repeat(40),
  'many words': 'word '.repeat(900),
};

for (const [label, text] of Object.entries(cases)) {
  test(`${label}: pieces fit the limit and rejoin to the original`, () => {
    const pieces = splitIntoChunks(text);
    assert.ok(pieces.length > 0);
    for (const p of pieces) assert.ok(bytes(p) <= MAX_CHUNK_BYTES, `${bytes(p)} bytes`);
    assert.equal(pieces.join('').trim(), text.trim());
  });
}

test('short text stays in one piece', () => {
  assert.deepEqual(splitIntoChunks('Hello.'), ['Hello.']);
});

test('the limit is below the 500-byte API maximum', () => {
  assert.ok(MAX_CHUNK_BYTES < 500);
});

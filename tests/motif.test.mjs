import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { marginWeight } from '../src/shared/margin.js';
import { motifFor } from '../src/poetry/motif.js';
const poem = (n, lines) => ({ n, k: lines.map((line) => ({ n: line })) });
test('eight subjects still dispatch from a title and its lines', () => {
  assert.equal(motifFor(poem('月夜行', ['江上有灯'])).motif, 'moon-boat');
  assert.equal(motifFor(poem('登楼', ['远望一层'])).motif, 'high-tower');
  assert.equal(motifFor(poem('出塞', ['关上有人'])).motif, 'city-gate');
  assert.equal(motifFor(poem('清明', ['庭前小坐'])).motif, 'garden-pavilion');
  assert.equal(motifFor(poem('山居', ['竹下小住'])).motif, 'cottage-hill');
  assert.equal(motifFor(poem('梅花', ['一枝先开'])).motif, 'shizhuzhai-sprig');
  assert.equal(motifFor(poem('江雪', ['远处无声'])).motif, 'snow-crag');
  assert.equal(motifFor(poem('开卷', ['先看见整张纸']), 0.01).motif, 'scroll-folio');
});
test('printing tools have no application or edition dependency', () => {
  for (const path of [
    'poetry/motif',
    'art/knife',
    'art/architecture',
    'art/river-print',
    'art/sprig',
    'art/plate-worker',
  ]) {
    const src = readFileSync(new URL('../src/' + path + '.js', import.meta.url), 'utf8');
    assert.doesNotMatch(
      src,
      /from ['"](?:edition|\.\.\/(?:app|winter|press)\/)|\b(?:document|window|localStorage)\b/,
    );
  }
});

test('all four banks remain visible while a single touching glyph clears the print', () => {
  const field = {
    width: 1536,
    height: 864,
    margin: 82,
    reserve: [620, 135, 1260, 620],
    plate: [112, 310, 610, 681],
  };
  for (const [x, y] of [
    [0, 100],
    [768, 0],
    [1536, 450],
    [800, 864],
  ])
    assert.ok(marginWeight(field, x, y) > 0.9);
  assert.equal(marginWeight(field, 100, 350, 14, 6), 0);
  assert.equal(marginWeight(field, 954, 129, 55, 8), 0);
  assert.equal(marginWeight(field, 710, 319), 0);
  assert.ok(marginWeight(field, 48, 390) > marginWeight(field, 82, 390));
});

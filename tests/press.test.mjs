import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { composeReading } from '../src/press/layout.js';
import { visibleCells } from '../src/poetry/verse-layout.js';
import { pressIndex } from '../src/poetry/cadence.js';
import { THEMES, THEME_ORDER } from '../src/poetry/palettes.js';
import { fontLibrary, pressRoles, pairings, defaultFonts } from '../src/poetry/font.js';
import { runFace } from '../src/press/optics.js';
import { planReading, offsetAt } from '../src/poetry/verse-layout.js';

import { works } from './sample.mjs';
const read = (name) => readFileSync(new URL('../data/' + name, import.meta.url), 'utf8');
const prefs = { verseScale: 100, verseFont: 'fang', headingFont: 'script', settingLines: 'auto' };
test('eight paper colours, six independent roles and three new cuts', () => {
  assert.deepEqual(
    THEME_ORDER.map((id) => THEMES[id].id),
    ['indigo', 'dusk', 'xuan', 'ink', 'celadon', 'dunhuang', 'qinglv', 'lacquer'],
  );
  assert.deepEqual(
    THEME_ORDER.slice(0, 3).map((id) => THEMES[id].name),
    ['星汉', '飞雪', '云笺'],
  );
  assert.deepEqual(
    pressRoles.map(([k]) => k),
    ['poetFont', 'mapTitleFont', 'mapLineFont', 'headingFont', 'bylineFont', 'verseFont'],
  );
  for (const id of ['kxi', 'huotype', 'chankai']) assert.ok(fontLibrary[id].family.startsWith('JS'));
});

for (const pageVertical of [false, true]) {
  test('all poems preserve characters, stops, anchors and scroll endpoints, vertical=' + pageVertical, () => {
    assert.equal(works.length, 6);
    for (const poem of works) {
      const source = poem.k.map((a) => a.n + a.end).join('');
      for (const settingLines of ['auto', 'clause', 'text']) {
        const p = composeReading(poem, { ...prefs, pageVertical, settingLines }, true);
        assert.equal(p.lines.map((r) => r.text).join(''), source, poem.n);
        assert.equal(p.runs.map((c) => c.text + c.end).join(''), source, poem.n);
        assert.equal(p.cells.length, poem.k.length);
        assert.ok(p.cells.every((c, i) => c.i === i && c.start === 0 && Number.isFinite(c.x + c.y)));
        assert.ok(p.size > 0 && p.limit >= 0 && p.heads.every((c) => Number.isFinite(c.x + c.y + c.size)));
        assert.equal(visibleCells(p, 0)[0].i, 0);
        assert.equal(visibleCells(p, p.limit).at(-1).i, poem.k.length - 1);
        if (pageVertical) assert.ok(p.lines.every((r) => r.indent === 0));
      }
    }
  });
}
test('a sample work keeps its lines and stops on the reading sheet', () => {
  const poem = works.find((a) => a.n === '开卷');
  const sheet = composeReading(poem, { ...prefs, pageVertical: false }, true);
  assert.equal(sheet.cells.length, poem.k.length);
  assert.equal(sheet.lines.map((row) => row.text).join(''), poem.k.map((line) => line.n + line.end).join(''));
});

test('five complete pairings and whole-run fallback for all fifteen choices', () => {
  assert.deepEqual(pairings.map(([name]) => name), ['墨韵', '刻本', '行书', '正楷', '重宋']);
  assert.deepEqual(pressRoles.map(([key]) => defaultFonts[key]), pairings[0].slice(1));
  for (const [, ...faces] of pairings) {
    assert.equal(faces.length, 6);
    assert.ok(faces.every((id) => id !== 'song' && fontLibrary[id]));
  }
  const routes = JSON.parse(read('font-routes.json'));
  assert.equal(Object.keys(fontLibrary).length, 15);
  for (const id of Object.keys(fontLibrary)) {
    for (const poem of works) {
      for (const text of [poem.p.n, ...poem.n.split('·'), ...poem.k.map((line) => line.n)]) {
        const actual = runFace(id, text);
        assert.ok(fontLibrary[actual] && ![...text].some((ch) => routes[actual]?.[0].includes(ch)));
      }
    }
  }
});

test('sample desktop and narrow layouts retain text, stops and reading positions', () => {
  for (const poem of works) {
    const source = poem.k.map((line) => line.n + line.end).join('');
    for (const pageVertical of [false, true]) for (const verseScale of [75, 100, 120, 135]) {
      const sheet = composeReading(poem, { ...prefs, pageVertical, verseScale }, true);
      assert.equal(sheet.lines.map((row) => row.text).join(''), source);
      assert.ok(sheet.lines.every((row) => !/^[，。！？；：、]/u.test(row.text)));
      const narrow = planReading(poem, true, pageVertical, verseScale);
      assert.equal(narrow.cells.map(({ i }) => poem.k[i].n + poem.k[i].end).join(''), source);
      for (const plan of [sheet, narrow]) {
        for (const { i } of plan.cells) {
          assert.ok(visibleCells(plan, offsetAt(plan, i)).some((cell) => cell.i === i), poem.n + ':' + i);
        }
      }
    }
  }
});

test('hidden ink does not contribute to map pressure', () => {
  const head = { id: 0, l: 2, n: '李白', op: 1 };
  const poem = { id: 1, l: 1, n: '静夜思', lit: 0.5, op: 1 };
  const line = { id: 2, l: 0, n: '床前明月光', p: poem, op: 1 };
  const nodes = [head, poem, line];
  const pos = [100, 120, 200, 100, 120, 40, 100, 120, 12];
  const tones = (mask) => pressIndex(nodes, 2640, 1360, mask, pos);
  assert.ok(tones(15)[2] > tones(14)[2]);
  const hidden = tones(14);
  pos[2] = 1;
  assert.deepEqual(tones(14), hidden);
});

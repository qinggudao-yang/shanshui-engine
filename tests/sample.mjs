import { readFileSync } from 'node:fs';

export const edition = JSON.parse(readFileSync(new URL('../editions/sample/edition.json', import.meta.url), 'utf8'));

export const works = edition.groups.flatMap((group) =>
  group.works.map((work, index) => {
    const lines = work.lines;
    return {
      title: work.title,
      n: work.title,
      uid: 'poem/sample-' + group.name + '-' + index,
      split: 0,
      p: { n: group.name, era: group.era },
      k: lines.map((n, row) => ({ n, row, end: '。', unit: row })),
      units: lines.map((_, row) => ({ begin: row, end: row })),
    };
  }),
);

export const authors = edition.groups.map((group) => ({
  n: group.name,
  k: group.works.map((work) => ({ n: work.title })),
}));

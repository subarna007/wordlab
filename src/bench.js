// node bench.js  -> best openers + full simulation over every answer
const S = require('./solver-core.js');
const fs = require('fs');
const allowed = fs.readFileSync('../data/allowed_words.txt', 'utf8').split(/\s+/).filter(w => w.length === 5);
const answers = fs.readFileSync('../data/possible_words.txt', 'utf8').split(/\s+/).filter(w => w.length === 5);
S.load(allowed);
const pool = allowed.map((_, i) => i), all = answers.map(w => S.id(w));

let t = Date.now();
const openers = S.rank(pool, all, 12);
console.log('openers in', Date.now() - t, 'ms');
openers.forEach(o => console.log(S.word(o.g), o.h.toFixed(3), o.score.toFixed(3)));
const tares = S.id('tares');
console.log('tares H =', S.entropy(tares, all).toFixed(3));

const opener = openers[0].g;
// cache second guess per first pattern (same for every answer sharing that pattern)
const second = new Map();
const dist = [0, 0, 0, 0, 0, 0, 0, 0, 0]; let fails = 0, total = 0;
t = Date.now();
for (const ans of all) {
  let cand = all, g = opener, n = 1, key = '';
  while (true) {
    const p = S.pattern(g, ans);
    if (p === 242) break;
    cand = S.filter(cand, g, p); n++;
    if (n === 2) { if (!second.has(p)) second.set(p, S.best(pool, cand).g); g = second.get(p); }
    else g = S.best(pool, cand).g;
    if (n > 8) break;
  }
  dist[Math.min(n, 8)]++; total += n; if (n > 6) fails++;
}
console.log('sim', Date.now() - t, 'ms');
console.log('avg', (total / all.length).toFixed(3), 'fails', fails, 'dist', dist.slice(1).join(' '));
fs.writeFileSync('bench.json', JSON.stringify({
  opener: S.word(opener),
  openers: openers.map(o => ({ w: S.word(o.g), h: +o.h.toFixed(3), p: o.p, s: +o.score.toFixed(3) })),
  second: Object.fromEntries([...second].map(([k, v]) => [k, S.word(v)])),
  avg: +(total / all.length).toFixed(3), fails, dist: dist.slice(1)
}));

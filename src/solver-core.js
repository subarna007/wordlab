// Entropy solver core — a JS port of run_solver.py (same pattern rule, same H = Σ p·log2(1/p)),
// plus an expected-score tie-break (3Blue1Brown's model) so it prefers guesses that might win now.
// Runs in a Web Worker in the app and in Node for benchmarking.
const SolverCore = (() => {
  const A = 97;
  let W = null, N = 0;            // all allowed words, flat char codes (N*5)
  let index = new Map();          // word -> id
  const cnt = new Int8Array(26), r = new Int8Array(5), buckets = new Int32Array(243);

  function load(words) {
    N = words.length; W = new Uint8Array(N * 5); index = new Map();
    words.forEach((w, i) => { index.set(w, i); for (let k = 0; k < 5; k++) W[i * 5 + k] = w.charCodeAt(k) - A; });
  }
  // Pattern as base-3 int: 2 green, 1 yellow, 0 grey; position 0 is the most significant digit.
  function pattern(g, a) {
    const go = g * 5, ao = a * 5;
    cnt.fill(0);
    for (let i = 0; i < 5; i++) {
      if (W[go + i] === W[ao + i]) r[i] = 2; else { r[i] = 0; cnt[W[ao + i]]++; }
    }
    for (let i = 0; i < 5; i++) {
      if (r[i] !== 2) { const c = W[go + i]; if (cnt[c] > 0) { r[i] = 1; cnt[c]--; } }
    }
    return r[0] * 81 + r[1] * 27 + r[2] * 9 + r[3] * 3 + r[4];
  }
  function entropy(g, cand) {
    buckets.fill(0);
    for (let j = 0; j < cand.length; j++) buckets[pattern(g, cand[j])]++;
    const n = cand.length; let h = 0;
    for (let b = 0; b < 243; b++) { const c = buckets[b]; if (c) { const p = c / n; h -= p * Math.log2(p); } }
    return h;
  }
  // Expected extra guesses once `bits` of uncertainty remain (fit from 3b1b's simulations).
  const f = bits => 1 + 0.56 * Math.log(bits + 1) + 0.08 * bits;

  // Rank guesses. pool: guess ids to consider; cand: remaining answer ids.
  function rank(pool, cand, top = 8) {
    const n = cand.length, h0 = Math.log2(n), inCand = new Uint8Array(N);
    for (const c of cand) inCand[c] = 1;
    const rows = [];
    for (const g of pool) {
      const h = entropy(g, cand), p = inCand[g] ? 1 / n : 0;
      const score = p + (1 - p) * (1 + f(Math.max(0, h0 - h)));
      rows.push({ g, h, p, score });
    }
    rows.sort((x, y) => x.score - y.score || y.h - x.h);
    return rows.slice(0, top);
  }
  function best(pool, cand) {
    if (cand.length <= 2) return { g: cand[0], h: cand.length === 2 ? 1 : 0, p: 1 / cand.length, score: cand.length === 2 ? 1.5 : 1 };
    return rank(pool, cand, 1)[0];
  }
  function filter(cand, g, pat) { return cand.filter(a => pattern(g, a) === pat); }
  const word = i => String.fromCharCode(...Array.from(W.subarray(i * 5, i * 5 + 5), c => c + A));
  return { load, pattern, entropy, rank, best, filter, word, id: w => index.get(w), size: () => N };
})();
if (typeof module !== 'undefined') module.exports = SolverCore;

# Wordlab

A five-letter word game with a live **information-theory AI**. Play the daily word, play unlimited words, race the AI in Blitz, or hand the board to the AI and watch it reason through the puzzle with entropy.

It runs entirely in the browser: no server, no account, no tracking. It installs on a phone as a home-screen app and works offline.

## Modes

- **Daily**: one word per day, the same for everyone. Progress resumes if you close the app.
- **Unlimited**: a new random word whenever you like.
- **Blitz**: you and the AI race through the same words against the clock (1, 2 or 3 minutes). Solving a word in 1 guess scores 6 points, down to 1 point in 6. Pick the AI's level (Easy, Medium, Hard, Insane). The AI's mini board shows only its colours, never its letters, and there are no hints. Your record against each level and your best score are saved, and every word goes into your notebook.
- **AI solves**: the solver plays a random word or one you choose. For every step it shows its top picks, the expected information of each, the spread of possible colour patterns, and how many bits it actually earned.

**Vocabulary builder**: a card under the board shows what your latest word means. Tap any guessed row for its full definition, with part of speech and an example. Every word you play, and every answer, is saved to a searchable **word notebook** you can copy out to study. Definitions cover 7,026 words, including all 2,309 answers.

Extras: hard mode, a high-contrast palette, light and dark themes, statistics with a guess distribution, and share text with an emoji grid. A **lab notebook** shows, beside each row, how many answers are still possible and how many bits that guess earned. **Lab assist** gives the AI's top picks during your own game; using it marks the game as assisted.

## How the AI works

The starting point is `python/run_solver.py`.

1. Every candidate answer is grouped by the colour pattern a guess would produce: 3⁵ = 243 possible patterns.
2. A guess is scored by its expected information, `E[I] = Σ p(x) · log₂(1/p(x))`, where p(x) is the share of remaining answers that give pattern x.
3. Version 2 searches **all 12,953 allowed words** instead of only the remaining candidates. It then ranks guesses by expected number of guesses, `p·1 + (1 − p)·(1 + f(H − E[I]))`, where p is the chance the guess is the answer and f is the uncertainty-to-guesses fit from 3Blue1Brown's analysis. This makes it prefer a guess that could win now when the information is about equal.
4. The work runs in a Web Worker, so animations stay smooth on a phone.

### Benchmark: every one of the 2,309 answers

| Strategy | Average guesses | More than 6 guesses |
|---|---|---|
| Original `run_solver.py` (opens with TARES, searches remaining words only) | 3.577 | 6 words |
| Wordlab AI (opens with SOARE, searches all allowed words, expected-score ranking) | **3.464** | **0** |

Wordlab's guess distribution: 1 → 0 · 2 → 61 · 3 → 1,241 · 4 → 890 · 5 → 108 · 6 → 9.

To reproduce: `cd src && node bench.js` and `node bench_orig.js`.

## Project layout

```
index.html            the built app (single file: game, solver and word lists)
manifest.webmanifest  install metadata
sw.js                 service worker for offline play
icons/                app icons
src/index.src.html    app source (UI and game logic)
src/solver-core.js    entropy solver shared by the app and the benchmarks
src/build.py          builds index.html from the source, solver and word lists
src/bench*.js         benchmarks
defs.json             definitions (built from WordNet 3.1, loaded on demand)
data/                 allowed guesses (12,953), possible answers (2,309), WordNet licence
python/               original Python solver and simulation
```

To rebuild after editing: `cd src && python build.py`. Bump `VERSION` in `sw.js` so installed copies update.

## Run locally

```
python -m http.server 8000
```

Then open http://localhost:8000.

## Credits

Built by Subarna Dahal. Word definitions come from WordNet 3.1, Princeton University (licence in `data/WORDNET_LICENSE.txt`), plus a few hand-written entries for common words WordNet doesn't cover. The entropy approach is inspired by 3Blue1Brown's video *Solving Wordle using information theory*. Wordlab is an independent project and is not affiliated with The New York Times or Wordle.

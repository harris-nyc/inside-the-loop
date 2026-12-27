# Three comparisons

Made with Codex. Each PNG and silent MP4 is 1080 x 1350. Every loop count is a separate run of the same model with frozen weights.

- **10, one token per answer.** 300 five-step puzzles, clues in order. A light square is a correct one-token answer. 37, 184 and 269 right at 1, 3 and 5 loops. The last video frame compares 3 and 5 loops: 86 fixed, 1 lost.
- **11, less writing.** 400 STEM questions with thinking on. 1 loop: 294 right, 1,898,826 tokens. 3 loops: 345 right, 1,129,273 tokens. One full line is 40,000 tokens.
- **12, token cutoff.** Counted after the runs. 1 loop got 294 right within 16,384 tokens per answer. 5 loops had 321 right by token 4,096. Fewer tokens does not mean less compute.

To rebuild (Node.js 24 and ffmpeg): `cd scripts && npm install && npm run build`. Fonts and their licenses are in `scripts/fonts/`.

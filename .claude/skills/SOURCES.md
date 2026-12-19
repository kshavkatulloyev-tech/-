# Skill sources

Third-party skills copied into this repo on 2026-12-19. To update, copy the folder again from the source.

| Skill | Source | Commit | Licence |
|---|---|---|---|
| lemo-opuscar | github.com/lemomo-ai/lemo-opuscar (`plugin/skills/lemo-opuscar`) | 439b98a | see LICENSE |
| huashu-motion | github.com/alchaincyf/huashu-motion (`skills/huashu-motion`) | eae3d7f | MIT |
| hallmark | github.com/Nutlope/hallmark (`skills/hallmark`) | 04977e1 | MIT |
| openmontage | wrapper written here; clones github.com/calesthio/OpenMontage | 4daa056 | AGPL-3.0 (OpenMontage) |

Notes
- lemo-opuscar and openmontage download their libraries (to `~/lemo-opuscar`, `~/OpenMontage`) on first use.
- huashu-motion's `bin/om` runs the `huashu-motion` npm package via `npx` (same author, v0.6.1).
- hallmark's image generation is opt-in and needs `TOGETHER_API_KEY`; without it, it uses CSS art or placeholders.

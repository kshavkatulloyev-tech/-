# Skill sources

Third-party skills copied into this repo on 2026-12-19. To update, copy the folder again from the source.

| Skill | Source | Commit | Licence |
|---|---|---|---|
| lemo-opuscar | github.com/lemomo-ai/lemo-opuscar (`plugin/skills/lemo-opuscar`) | 439b98a | see LICENSE |
| huashu-motion | github.com/alchaincyf/huashu-motion (`skills/huashu-motion`) | eae3d7f | MIT |
| hallmark | github.com/Nutlope/hallmark (`skills/hallmark`) | 04977e1 | MIT |
| ghost-editor | github.com/kurbaitaev/ghost-editor (whole repo, without `.git` and `docs/media` demo GIFs) | 3f0fd7d | MIT |
| remotion-* (14 skills) | github.com/remotion-dev/skills (`skills/`) | 5aa7ec5 | no licence file; Remotion itself needs a company licence for larger companies (see remotion-license) |
| video-shotcraft | github.com/Vincentwei1021/video-shotcraft (whole repo, without `.git`) | 94b1378 | Apache-2.0 |
| openmontage | wrapper written here; clones github.com/calesthio/OpenMontage | 4daa056 | AGPL-3.0 (OpenMontage) |
| ffmpeg-skill (added 2026-12-25) | github.com/kajisho5/ffmpeg-skill (`skills/ffmpeg-skill`); program from npm `ffmpeg-skill@5.1.0` | c58c2ef | MIT |
| explainer-video (added 2026-12-25) | github.com/doorlessai/explainer-video (`skills/explainer-video`); engine fetched at the same commit | 54f8e68 | MIT |

Notes
- ffmpeg-skill: SKILL.md changed here to pin the npm version and warn that its Whisper speech model is poor for Uzbek. Needs FFmpeg 6.1+ and Node 18+.
- explainer-video: SKILL.md changed here (pinned bootstrap, Uzbek voice). `scripts/bootstrap.sh` downloads the engine (~260 MB with git data) to `~/.cache/doorlessai/explainer-video`; `scripts/tts.py` was written here. 3D styles render slowly without a GPU. OpenSpeaker and Renoise are optional paid partners; do not use them without asking.
- lemo-opuscar and openmontage download their libraries (to `~/lemo-opuscar`, `~/OpenMontage`) on first use.
- huashu-motion's `bin/om` runs the `huashu-motion` npm package via `npx` (same author, v0.6.1).
- hallmark's image generation is opt-in and needs `TOGETHER_API_KEY`; without it, it uses CSS art or placeholders.
- ghost-editor is built for a Mac with Apple silicon (ffmpeg, Node, Python, Whisper, OpenCV, ~4 GB); follow its `docs/INSTALL.md`. Posting to Instagram/TikTok/YouTube goes through Zernio and only after a dry run and the user's yes. Optional keys: Gemini, Apify, ElevenLabs.
- video-shotcraft publishing (`publish/upload_post.py`) is opt-in and needs `UPLOAD_POST_API_KEY`.
- video-talkcraft was NOT added: PolyForm Noncommercial licence, commercial use needs the author's permission.

---
name: openmontage
description: Produce or edit a video with the OpenMontage agentic video production system (github.com/calesthio/OpenMontage): script, storyboard, generated or stock visuals, voiceover, music, captions and a Remotion/FFmpeg render. Use when the user names OpenMontage (Open Montaj), or asks for an end-to-end produced video from a prompt using its pipelines (explainer, documentary, reel, ink-art, animated drawing, backlot). Not for a quick trim or conversion of an existing file.
---

# OpenMontage

OpenMontage is a full application (Python tools, pipeline definitions, a Remotion composer), not a self-contained skill. This skill fetches it and hands you over to its own guide.

1. **Get the library.** If `~/OpenMontage/AGENT_GUIDE.md` is missing, run
   `git clone --depth 1 https://github.com/calesthio/OpenMontage.git ~/OpenMontage`.
   If it exists, update it with `git -C ~/OpenMontage pull --ff-only` (skip on failure and use the local copy).
2. **Read its guide before anything else.** Read `~/OpenMontage/AGENT_GUIDE.md` and follow its routing rules for the user's request. Its `CLAUDE.md`, `skills/INDEX.md`, `pipeline_defs/` and `.claude/skills/` are referenced from there; read them when the guide points to them.
3. **Dependencies.** Install Python packages from `~/OpenMontage/requirements.txt` into a virtual environment inside `~/OpenMontage` (`python3 -m venv .venv`), and Node packages inside `remotion-composer/` only when a pipeline renders with Remotion. Report missing system tools (ffmpeg, Node, Python) instead of installing system software.
4. **Paid services and keys.** Many tools call paid APIs (image/video generators, TTS, HeyGen, BFL and others). Ask the user before spending credits, and never ask for keys in chat. Prefer services already connected in this session (ElevenLabs for voice, Pexels and Pixabay for stock) where the guide allows a choice.
5. **Output.** Put the project and the final render in a folder in the user's working directory (e.g. `output/<name>/`), not inside `~/OpenMontage`, and tell the user where it is.

Licence: OpenMontage is AGPL-3.0. Using it to make videos is fine; redistributing modified OpenMontage code carries AGPL obligations.

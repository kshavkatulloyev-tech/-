# Barokamera — trial 2 · Under the Microscope

Vertical 1080×1920, 30 fps, 33.6 s. Voice: the approved take («Клиника Вобкент», eleven_v4), unchanged. Subtitles: Uzbek Latin, burned in, frosted strip. Opening 0–6.9 s made with video-shotcraft (`stroke-segment-build`); the rest in the Under the Microscope style.

## Three structures

1. **One dive.** Neon title → the slide on the bench → one continuous dive to a single cell nucleus → measure it → climb back to the glass, where the clinic's name is written. The scale change carries "oxygen reaches the tissue".
2. **Two circles.** Measure tissue near the surface and deep in the dermis, compare. Rejected: it would imply a before/after or treatment effect we did not measure.
3. **Climb first.** Start on a nucleus, climb out to the slide, then to the clinic. Rejected: the hook is already the neon reveal; starting on a cell after it would be two openings.

**Chosen: 1.** It matches the script's order (pressure/oxygen → into the tissue → benefits → doctor → contacts) and keeps one camera.

## Logline and arc

A word lights up in pieces until it reads BAROKAMERA; we fall through its O onto a real tissue slide and dive to one cell, then climb back to the glass where the clinic signs its name.
Setup: question + title (0–6.9) · Turn: the dive into tissue (11.6–14.9) · Ending: climb back, the name written on the glass (19.2–33.6).

## Benchmark

- *Powers of Ten* (grammar only): one continuous change of scale with a readout riding along. Learn: the log zoom, the readout. Don't take: layout, type, music.
- Premium microscope launch films: dark bench, glass catching light, restrained marks. Learn: restraint, one accent. Don't take: any interface or logo.

## Shot list

| # | Time | Framing / move | Why |
|---|---|---|---|
| 1 | 0–6.9 | Graphite wall, neon segments light out of order (mint); reveal BARO/KAMERA on the word «barokamera» (4.96 s); push through the O | Hook: the question is heard while the word is unreadable; the O becomes the microscope's field |
| 2 | 6.9–11.0 | The real slide on the bench, wide, slow creep and roll; frosted label panels: «Bosim biroz oshiriladi», «O2 bilan nafas» | Calm, evidence first; labels, not readings (nothing here is measured) |
| 3 | 11.0–14.9 | The dive: log zoom with a −90°→0° roll from the slide (66 µm/px photo) onto the 20× scan; focus breath + turret click where the plate changes | Signature shot: "oxygen goes into the tissue" as a change of scale |
| 4 | 14.9–16.9 | Locked frame, 3 % creep; focal-plane sweep, ring one nucleus, reading «6,4 µm» | The style's measured reading, honest (pixels × 0.499 µm) |
| 5 | 16.9–19.2 | Same frame, two frosted panels: «Tiklanish», «Qon aylanishi» | Benefits as words, not as measurements |
| 6 | 19.2–22.6 | The climb back to the slide, scale bar jumping back; doctor photo in a frosted panel | Consequence; back to human scale and a person |
| 7 | 22.6–33.6 | The glass: logo, name, phone written on it; slogan; «Mutaxassis bilan maslahatlashing» | Title written on the glass |

## Beat sheet (s)

0.0 hook question · 0.3–3.9 segments light (sparse→dense) · 3.9–4.4 breath · 4.4/4.6/4.8 key segments · 4.96 reveal · 5.7 kicker · 6.2–6.9 push through O · 6.9 bench · 7.0 panel 1 · 9.3 panel 2 · 11.0 dive starts · 12.6 plate change (click, «20×») · 14.9 landing, focal sweep · 15.3 ring · 15.8 reading lands · 16.9 panel «Tiklanish» · 17.9 panel «Qon aylanishi» · 19.2 climb · 20.3 doctor · 22.6 glass title · 24.3 Vobkent · 25.5 phone · 31.0 slogan.

## Cue map

No music (generating one would spend credits; the clinic's CC0 SFX library is used). The grid is the voice: every event sits on a word onset from `words.json`.

## Sound design

| Section | Bed | Foley |
|---|---|---|
| Opening | silence | neon ticks (typing, sparse→dense), breath = silence, reveal = sparkle + riser tail |
| Bench | — | whoosh through the O |
| Dive | — | riser under the zoom, turret click at the plate change |
| Reading | — | pen-like click on the ring, ding when the reading lands |
| Climb | — | swoosh reversed direction, click at the slide |
| Title | — | sparkle on the logo, ding on the phone |

Silences: the breath before the reveal; 0.4 s before the landing at 14.9.

## Type

Readings and scale bar: Barlow Condensed; instruments: IBM Plex Mono; labels and subtitles: Noto Sans; the clinic's title card: Montserrat (the clinic's own face). Accent: mint rgb(120,240,205) on stain/bench, rgb(0,122,99) on glass. Subtitles: frosted strip, bottom centre, one line, warm white.

## Not the demo again (DEMO.md check)

| Point | Demo *Measured Blue* | This film | Differs |
|---|---|---|---|
| Structure | slide → size → two counts → verdict → nucleus → climb | neon title → bench (how it works) → one dive → nucleus → benefits → doctor → card | yes |
| Opening | rack focus on the slide on the bench | shotcraft `stroke-segment-build`: «BAROKAMERA» built from neon segments, push through the O | yes |
| Signature shot | the dive | the dive (the style's native move) | no |
| Camera path | two dives, a truck, a pull-back, a dive, a climb | one bench drift, one dive, one hold, one climb | yes |
| Score shape | 90 BPM score with two silences | no music: voice-over and CC0 foley only | yes |
| Ending | title written on the glass | title written on the glass, contact panel | no |

Four of six differ.

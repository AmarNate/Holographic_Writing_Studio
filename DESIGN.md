# DESIGN - TranscriptuS: Verum Simulacrum (a2.2)

**What it is.** A place where Nate writes from underneath the thing that pulled him in. The song sits above him like a surface, and its light falls on the page. He transcribes the truth of it, and the transcript ends where he decides.

These rules come from that picture, not from tradition. Where a rule and the picture disagree, the picture wins and the rule gets rewritten.

## The world

1. **The surface.** The song lives at the top edge: its art, the play button, the waterline (the scrubber), and the line being sung right now. It is the only light source on the screen.
2. **The light falls.** One focused cone comes down from the surface onto the page, with a bright seam at the waterline and falloff below it. Nothing else glows unless it is lit by that light or is itself a lamp (play, a lit word, the active chamber).
3. **The light carries the art.** Light takes the properties of what it passes through, so the cone, the seam and every lamp take two colours sampled from the essay's own cover art (`--song1`, `--song2`). An essay without art falls back to the pink/teal pair. Studio can set one colour instead.
4. **The bookends.** A hollow **T** stands at the head of the page and a hollow **S** at its foot. They are outlines (held, not filled) and catch a little of the light. They never sit over text.
5. **The colon.** A transcript speaker label: every chamber in the margin and every chamber title ends in a lit colon. It's the only punctuation the UI draws in colour.
6. **Depth.** The field is deep and tinted by the song, never neutral. A floor lies far below the page where the light falls, and still motes sit at three distances. Every plate has a grained face, a light catch on the edge facing the surface, an inner bezel and a real shadow. Nothing in the depth moves.
7. **Calm.** Nothing moves unless he does something. The only optional motion is the light breathing while the song plays (Studio > The light > Moves). No loops at rest, except on the home (rule 8).
8. **The home (a2.1).** Before the page, you stand underneath the song: the surface lights, its cone falls, the hollow T catches it, "TranscriptuS" is written out and its colon lights last, "Verum Simulacrum" under it, the hollow S at the foot; the piece in use and **write:** below. While it waits, a quiet loop: the caret after the colon blinks and the light breathes (his ruling, 7 Dec 2026: the homes only). Shown when the app is opened, never when a piece is picked or made (his ruling, 23 Dec 2026).
9. **The icon (a2.1).** A, the bookends: a hollow T at the head, a hollow S at the foot, the lit colon between them, under the surface's light, in the pink/teal pair (there is no song yet). Home-screen name **TS:VS**.

10. **The vault (a2.2).** Sapphire's core in this world's look. The shelf's rows say when, why, and the words per essay; an empty essay says "empty". The load window is a plate like the others: one row per essay with the words on both sides, what comes in is mint, what Replace all would take away is said in pale red, and Merge is the lit button. The "not saved" line sits between the tools and the page, and the page steps down so it covers nothing.

## Layout (PC, 1904x901 is the judging window)

- **Surface band:** full width, 64 px, fixed at the top.
- **Margin (left, 300 px):** the piece, its words, Edit / Piece / + New, then the chamber list.
- **Desk line:** the tool row directly under the surface, centred over the page. It holds undo/redo, lists, + Cue, + Picture, + Insert, Unsaid, and Chamber / Full essay.
- **Page:** a 760 px column centred in the space right of the margin.
- **Foot:** word counts, save state and last snapshot on the left; Prev / Next, Focus, Studio, Export and **Take snapshot** on the right.
- **The floating bar** appears only over a selection and sits above it. It never covers the line being edited.

## Phone (iPhone 16 Pro, 402x874 CSS px)

The surface stays at the top, under the safe area, and the page fills the middle. The phone bar sits at the bottom: Chambers, the title, Tools. The floating bar docks above the phone bar while text is selected.

## Tokens

| Token | Value | Use |
|---|---|---|
| `--field` | `#03040a` | the room: deep, tinted by the song from above and below, never neutral |
| `--plate` | `#1c2140` to `#0d1022` | panels, buttons, the floating bar (grain, light catch, bezel, real shadow) |
| `--ink` | `#dfe3f2` | writing (cool pale, not white) |
| `--ink-hi` | `#f3eaf6` | headings |
| `--dim` | `#8d97b3` | secondary text (contrast at least 6:1 on the field) |
| `--hair` | `#1d2436` | hairlines |
| `--song1` / `--song2` | from the art | the light |
| `--hl1..4` | `#ff4fa3` `#43e0c8` `#ffd84a` `#9b7bff` | highlight / lit-word colours, names set in Studio |

No pure `#fff` anywhere. No black text, no paper-white fields.

## Expressive edits (all carried into the HTML and PDF editions)

- **Highlight** `mark.hl.hl-N`: the colour laid behind the words like light on a page.
- **Lit word** `span.lit.lit-N`: the words themselves carry light, with a pale core in their colour and a bloom around them.
- **Looks** `span.look-whisper | look-loud | look-machine | look-spoken`.
- **Breaks** `hr.brk-seam | brk-motes | brk-fissure`, `div.breath` (held empty space), `div.centred`.
- **Drop cap** `.dropcap` on a paragraph. **Pull line** `div.pull` (in the flow) or `div.pull.side` (a side light).
- **Pictures** `figure.holo-media-block[data-design=full|plate|left|right|half]` and `[data-cap=under|over|side]`.

## Measurable rules (checked by tools/check_a20.py)

- The home is up on open and stays closed when a piece is picked or made; write: and Enter take it away and its loop stops; it draws no pure white.

- At rest the main thread does no work (under 0.02 s per 3 s).
- The floating bar never overlaps the selected text and stays inside the window.
- No control is drawn outside the window at 1904x901, 1729x927 or 402x874.
- Text contrast: ink on field at least 12:1; dim on field at least 6:1.
- The bookends never overlap writing.

# Changelog

## a1.9b - 5 Dec 2026
Calm when idle, plus the cold review's data-safety fixes (asked: the page never goes idle; first an independent review, then fix what it finds).

What the test before touching showed: the spark canvas redrew 60 times a second forever, about 14% of the main thread with nobody touching the page (0.434 s of work per 3 s). That is why screenshots and text reads timed out.

- Calm: the sparks drift only while you are here (typing, pointer, scroll, touch) and for 4 s after; then the loop stops, one still frame stays, and nothing runs. Also rests in Focus, in a hidden tab, and with reduced motion on. Measured at rest: 0.000 s per 3 s.
- Saving: a save that fails (browser storage full) now shows a red "Not saved" line that stays until a save works again. Before, it failed in silence and writing could be lost.
- Unreadable vault: if the saved vault can't be read, its raw text is copied to a side key (..._unreadable_<date>) before anything else writes.
- Import: a damaged vault file changes nothing; if there's no room to keep the old vault, it asks first instead of saying "That file isn't a studio vault"; Undo Last Import warns that writing since the import goes.
- Two tabs: when another tab saves, this tab takes that vault instead of writing its old copy over it.
- The browser is asked to keep the studio's storage (no eviction when unused).
- Pictures: pasted PNG screenshots are stored as WebP (keeps transparency, a fraction of the size), so the store fills far slower.
- Word count: words at the end of one paragraph and the start of the next no longer fuse (totals, sentence stats and Echoes were short). Counting reads the text inertly: pictures don't load, nothing in the text can run.
- Titles, subtitles, author, handle and cue text are shown as written everywhere (studio, full essay, HTML and PDF editions): "Why <3" no longer breaks the page and no title can run code.
- Links: only web addresses; "instagram.com/x" becomes https://instagram.com/x; a "javascript:" link is refused.
- Export file names keep letters like Ć, Š and Cyrillic (was "utanje.md").
- Markdown export: no "> undefined" when an essay has no subtitle.
- The play button turns back to play when the song ends or is paused from outside.
- Bold/italic latch no longer re-formats a selection when the page gets focus.
- Not touched (on purpose): the look, every control and label, the vault key, skins, exports' design. The redesign is its own build (a2.0) after the sketch.
- Named, not fixed here (the redesign replaces these parts): Esc with nothing open enters Focus; Flow's scroll jitter; the art toggle on the cover; skin wells don't preview; custom skins don't travel in the vault; Markdown drops pictures and bold; saving still writes on every keystroke.
- Checks: tools/check_a19b.py, 26 PASS / 0 FAIL (tools/check_results_a19b.json); every visible control pressed on a1.9a and a1.9b, 25 each, zero page errors on both.

## a1.9a - 1 Dec 2026
Name change: the studio is now **TranscriptuS: Verum Simulacrum** (asked: push the TranscriptuS name everywhere it can go).
- Browser tab, document titles and the vault's project name now say TranscriptuS: Verum Simulacrum; version a1.9a.
- Phone share sheet for the vault backup says "TranscriptuS vault".
- readme brought up to date (was still a1.6 / Push&Pull): new name, per-essay songs, lyrics and art from a1.9.
- Not touched (on purpose): the saved vault key, so all writing stays put; the Holographic export names (Holographic HTML / PDF, "Holographic Edition"); the repo name, so the Pages link stays the same; everything else.

## a1.9 - 26 Nov 2026
Each essay its own song, art and link (asked: a new essay kept showing the 22hrs song, lyrics and reel link).
- Player: shows the active essay's song. A new essay says "No song yet"; Load MP3 names the song after the file. Switching essays stops the other essay's MP3.
- Lyrics: per essay. Lyrics ▴ > Edit: paste lines (with or without a 0:15-style time), Save. Tap to time: play the song, tap Mark as each line starts, Back to redo, Done.
- Cover art: an essay without its own art shows a quiet empty frame ("No cover art yet"); the art strip above chambers stays hidden until it has art.
- Link: Edit Link asks for the address and the words shown; empty address removes it. A new essay has none ("Add Link").
- Once on open: essays other than 22hrs drop the 22hrs reel link they inherited.
- Exports (HTML, PDF sheet, Markdown) and Full Essay view use the essay's own art and link.
- Renamed labels: "22hrs Art" button > "Art"; +Cue / Load MP3 / Lyrics tooltips no longer say 22hrs.
- Not touched: the 22hrs essay (its art, link, 35 timed lines, 2:45, the 0:23 resting line), caption presets, skins, everything else.
- Checks: tools/check_a19.py, 29 PASS / 0 FAIL (results in tools/check_results_a19.json).

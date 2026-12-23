# Changelog

## a2.3b - 23 Dec 2026 - Done means done, and messages stay off the buttons
Found by Claude on the retaken phone clip, both there in a2.3 and missed by its checks.

- **Done** closed the keyboard and left the words selected, so the word bar stayed standing over the page. It lets go of the words now; the caret stays at their end.
- **Messages** landed on what stood at the bottom: the word bar, the two buttons under the lyric sheet, a button in Studio. They stand above the word bar now, in the place of the sheet's own top line while it is open, or beside the title of an open window.
- **Bring the sheet back** says "The sheet is back"; until now "The sheet is empty" could still be showing over the full sheet. New words, not his.

**Checks:** check_a23 has a new part, message_part, on the phone and two PC windows, and a Done line in the phone part; run on a2.3 they fail. Not touched: anything he wrote, how it is kept, the pictures.

## a2.3 - 23 Dec 2026 - 22hrs on the phone, and the song without a player
Asked: his 22hrs has to fit on his phone (a Merge there answered "too big for this browser's storage"), and steps 0 to 5 of the handoff. During the build he gave the address for the feedback spot and the maker's name.

**What the test before touching showed:** a2.2 untouched, check_a19b 22, check_a20 89, check_a22 107, nothing failing. His Merge, repeated with his file: the same answer, word for word, on a test phone and on the iPhone's own engine (WebKit). Why, measured: the small store holds about 5.2 million plain letters, and one curly quote or dash in the text makes Safari count every letter twice. His 3.87 million counted as 7.7. No clean-up could have made room.

**0. The pictures**
- They live in the browser's big storage, each once; the essay keeps a short mark where a picture stands. His studio went from 3.87 million letters in the small store to about 20 thousand. The GIF is the same file, letter for letter.
- It moves by itself on the first open. A mark is written only after the big store has given the picture back.
- Snapshots, exports, the shelf, undo, two tabs and the crash copy carry the pictures. A snapshot is still one file with everything in it; files from before load as they did.
- No room for a picture: the words are kept and the picture is named. A picture that can't be read is named too, its place stays, and a snapshot that has it brings it back.
- Undo in a chapter with a heavy GIF goes back as far as anywhere else (it held about 3 steps).

**1. Clear the sheet, keep my quotes:** one button on the lyric sheet. It says how many lines go and how many quotes stay, keeps a snapshot first, and Bring the sheet back undoes it. A merge or another tab doesn't fill it again.

**2. The song file and its player are gone.** The song has a name, an artist and a link to where he listens. The waterline is the song's length, with a light where each quote stands (press one to go to it) and the line he holds at the surface. Tap to time is a stopwatch. Times written as [00:28.31] are understood; lines pasted that way before got theirs. + Cue opens the sheet beside the page.

**3. The phone:** undo, redo and + Insert are on the bar, Chamber / Full essay on the page, the rest of Tools in three groups. While he types the bar rides on the keyboard with Done first; any other field has its own Done. Lit, Aa and + Insert open inside the screen. No field makes the page zoom. **PC:** Lit and Aa open upward where there is no room below; a narrow window gives the tools a second row.

**4. Writing and pasting:** a list on a new line starts there. Pasted text takes the page's letters and colour; bold, italics, underline, strike, links, lists, empty lines and his own edits stay; nothing is fetched. Text wins over Word's picture of it. A picture that can't be read is named and not kept. A dropped file is caught. Cover text, titles and names are kept with every letter. Each chapter starts plain. An empty art box is quiet.

**5. The app explains itself:** Guide holds how it works (to be tried), what each version brought, and a line to the maker, InNate Corporus, at innate.app.builds@gmail.com. A name and a handle are written on the cover; his stay on his essays. A new browser starts on a clean first piece; a studio that holds 22hrs, written or empty, keeps it. A window holds the keyboard's focus and gives it back.

**Beyond the ask:** an error on the iPhone's engine while changing chapters (there in a2.2) is fixed; a crash in a brand new browser brings the words back onto the right page; the full essay has space between paragraphs, as the chamber does; an emptied cover text no longer shows 22hrs's.

**Words that changed:** "Font armed", "Echo Signal: Clean", "Chamber Echoes", "Visual media projected at cursor", "Exited quote", "Quote ON (click Q...)", "Frame width", "[Chamber awaiting projection]", "[Empty chamber]", the skin colours' names, the export messages and buttons, and the examples inside empty fields (they were his titles) say it in plain words now.

**Taken out:** the player, Load song, the scrubber, and Studio > Moves (the light breathed only while the file played).

**The cold review** (someone who didn't write it, running it) found 19 things the checks had passed: a snapshot taken while the pictures couldn't be read standing in for the real safety copy; a store that never answers stopping snapshots and deletes without a word; a title backspaced to one letter; a pasted line that could switch Studio off for good; poems losing their empty lines, and more. All 19 fixed, each with its own line ("review 1" to "review 19").

**Checks:** check_a23.py is new and runs on Chrome and on the iPhone's engine. check_a22 107 lines, check_a20 88, check_a19b 21. Retired by name with the player: "Moves: with the song" (a20), "song ends: the button shows play again" (a19b). "phone: Tools holds the desk line and the dock" became "phone: writing tools on the bar, the rest in Tools". The older checks begin on the 22hrs map (START_22), since a new browser no longer does.

**Browser guidance looked up:** form-factor-adaptation (44 px under a finger, safe areas, nothing hidden behind a fixed bar); viewport-aware-dropdowns and sanitize-untrusted-html read and not used: their new browser parts aren't everywhere yet, so menus are measured and pasted text goes through the studio's own list of what may come in. Nothing on big stores, keyboards or pasting from Word.

**Not touched:** the vault key, any essay's text (Gravituum's quotes that read 0:00 “[00:28.31]… are his to change), the look, the exports' look, the home, the icon.

**Not seen by the checks:** the real iPhone keyboard, the real Word and Google Docs clipboards, his mail app opening, the share window.

**Owed, next versions:** REAL LUX; the split of the single file, with the linters' rule files. The linter (ESLint) was run by hand: no errors, 8 warnings about unused names.

## a2.2 - 23 Dec 2026 - the vault
Asked, after a load on 6 December emptied an essay on the phone: snapshots that work like Sapphire's ("why make new stuff up when we already have something that works"). The essay was put back from an older export.

**What the test before touching showed:** a2.1 untouched, check_a20 89 pass, 0 fail. That load, replayed on a test phone: the essay went to 0 words, because loading replaced the whole studio and only said "2 essays".

**The vault (Sapphire's core)**
- Takes a snapshot of the whole studio by itself: every hour while he writes, and before a load, a roll back or a delete. Each says why it was taken and the words per essay; an empty one says "empty".
- Take snapshot is still one press and one dated file.
- Load snapshot opens a window first: the words here and in the file, essay by essay, what comes in, what stays. **Merge** adds what's new and fills what's empty, chapter by chapter. A chapter written on both sides asks: this one, the file's, or both. The same words with other highlights ask too. **Replace all** names what it would remove and asks again.
- Adapted for writing: the shelf never drops the fullest copy of an essay, whatever comes after it.
- After a load or a roll back it goes straight back to the page.

**The other ways to lose writing**
- A crash: every essay he touches is also written to disk by itself a second later, so words typed 2 seconds before a kill come back (a2.1 lost up to a minute), a brand new essay too.
- Full storage: a line says so between the tools and the page, with Take snapshot on it; closing asks first; the open essay still comes back after a reload.
- Blocked storage: the studio opens, writes and exports, and says that nothing is kept there.
- A saved studio that can't be read goes to the shelf as it was, and nothing is written over it before that copy is read back.
- Two tabs: their studios are joined, chapter by chapter, never swapped. Written in one tab only: that text. In both: both texts. Unsaid lines, topics and pictures the same way. Each save says whose saves it holds, so an old one can't take newer writing away, and each tab keeps its own place.
- Two deletes at once, or one pressed twice, take only what was pressed.
- A heavy studio (big pictures) no longer writes all of itself at every letter: it waits for a rest of half a second, and leaving saves at once.
- Undo keeps to its own chapter.
- A file from someone else can't run anything: its words, edits, tables and pictures come in, the rest is dropped.

**His ruling, 23 Dec:** the start animation plays when the app opens, not when a piece is picked or made.

**Also:** a picture's own buttons are no longer counted as words or written into Markdown. `.gitignore` is a real one now and keeps snapshots out; the README no longer asks for a LICENSE.

**Taken out:** "Send / Save vault", "Import vault" and "Undo last import". Take and Load snapshot do all three, and older vault files still open. A copy an old import left behind moves to the shelf.

**Not touched:** the vault key, every essay's text, the song, exports' own look, the floating bar, Insert, Studio.

**Two cold reviews** (someone who didn't write it, running it) found 26 ways it could still lose or misname something, before anyone used it. The first 15: a late signal from another tab bringing an older save back, unsaved words wiped while the storage was full, a double delete taking the neighbour, a new essay not coming back after a crash, and more. Then 11 in the joining itself: words typed in a tab still on a2.1 wiped, crash copies told apart by the clock (now by whose saves each one holds) and deleted too early (now kept two days), a topic deleted while words for it waited in another tab, highlights not counted as his, the caret on the wrong line after an undo. All fixed, each with its own check line.

**Checks:** check_a22.py is new (107 lines); check_a20.py follows the new rulings (89 lines); check_a19b.py closes the home first and runs again (22 lines). check_a19.py and check_a19a.mjs went: they needed files the repo never held.

**Browser guidance looked up:** nothing on full storage, two tabs or crashes; built from measurements.

**Owed, next versions:** the song file and player leave, lyrics with times stay; "clear the sheet, keep my quotes"; the phone's menus within reach and a way to close the keyboard; the Aa menu falling off the bottom on the PC; pasting from documents; the version and patch notes inside the app, the guide and the feedback spot; then the split of the single file.

## a2.1 - 7 Dec 2026
The icon round and the home (asked: "our own icons instead of the iOS/Safari template", and an idle home for each app that animates, small, with a little button to start). Icon A, the bookends, and the label TS:VS (his picks); storyboard approved (board 4); idle is a quiet loop on the homes only.

**The icon and the home-screen app**
- Its own icon (A, the bookends): a hollow T at the head and a hollow S at the foot, the lit colon between them, under the surface's light. Drawn by the app's own code (`TSHome.icon`, `tools/make_icon.cjs`), in icons/ (1024, 512, 192, 180).
- `manifest.webmanifest` and the home-screen tags: added to the home screen it opens as its own app, named **TS:VS** (no more cut-off title or letter "P").

**The home**
- You start from underneath the song: the surface (the waterline) lights across the top, its cone falls onto the page, the hollow T catches the light, "TranscriptuS" is written out and its colon lights last (the speaker label), "Verum Simulacrum" comes up under it and the hollow S closes the foot. Under them: the piece in use and **write:** (a plate like every button, its colon lit).
- While it waits: the caret after the colon blinks, the light breathes. The light is the essay's own (its art's colours), as everywhere in the studio.
- It shows when the studio opens and whenever a piece is opened or made. write: (or Enter) takes it away and opens the piece; the loop stops with it.

**Beyond the ask:** the checks serve the page to their browser straight from the repo (`tools/serve_here.py`) instead of starting a local server.

**The calm rule:** the studio itself is still calm at rest (check_a20's calm lines run with the home gone). The home is the one place that moves while nobody touches it, by his ruling of 7 Dec 2026.

**Not touched:** writing, the page, chambers, the floating bar, Studio, snapshots, exports, the vault key.

## a2.0 - 5 Dec 2026
TranscriptuS gets its own look (asked: a look designed from what it is, settings that make sense, highlights and editing options, snapshots in place of the rough vault). Built from the sketch he said yes to ("YES YES YES"); rules in DESIGN.md.

**The look: writing from underneath the song.**
- The song lives at the top edge (art, play, the waterline scrubber, the line being sung); its light falls onto the page.
- The light takes the colours of the essay's own cover art (22hrs glows its RGB blue-violet; an essay without art glows pink/teal; Studio can set one colour).
- A hollow T opens each chamber and a hollow S closes it (the bookends he holds). Every chamber in the margin and every chamber title speaks with a lit colon (the transcript's speaker label).
- Calm: nothing moves unless he does something. The a1.x sparks, grid, scanlines, arcs and pillars are retired.

**Editing**
- Select words and a floating bar appears above them: B, I, strike, quote, four highlight colours, Lit (the words carry light: a pale core with a bloom), Aa looks (Whisper, Loud, Machine, Spoken) and Clear. The same colour again takes a highlight off.
- + Insert: breaks (Seam, Motes, Fissure), Held breath, Centred line, Drop cap, Pull line, Side light, Back to plain.
- Pictures are designs: Design cycles plain > framed plate > full bleed > float left > float right > half (two side by side); Caption style cycles under > over the picture > beside. Removing a picture asks first.
- Undo/Redo (buttons and Ctrl+Z / Ctrl+Y) is now the studio's own history, per chamber: it steps through typing, highlights, inserts and picture designs alike. (The browser's own undo broke after a chamber redrew, and its insertHTML turned highlights into styled spans at a paragraph's end, so it was replaced, not tuned.)
- All of it travels into the HTML and PDF editions, in the essay's light.

**Studio (settings that say what they change)**
- The page: Letters (Serif / Sans / Mono), Size (S / M / L), Art strip.
- While you write: Typewriter (was "Flow"), Mark repeated words (was "Echoes").
- The light: from the art or a colour; Moves: Still, or breathing with the song (only while it plays).
- Glitch the title; name the four highlight colours (the name shows on the bar).
- The a1.x skins stay reachable as "Older skins"; picking one now colours the light.

**Snapshots**
- Take snapshot (footer and dock) saves the whole studio as one dated file, TranscriptuS_YYYY-MM-DD_HHMM.json: every essay, picture, song timing, Unsaid line and setting. On the iPhone it opens the share sheet (save to Files / iCloud / Drive).
- Load snapshot opens one on the other device; it also opens a1.8/a1.9 vault files.
- A shelf on each device keeps the last 12; Roll back and Load both keep a snapshot of "now" first, so nothing is lost either way. Damaged files change nothing.
- The footer says when the last snapshot was taken. The old Send / Import vault buttons live on the shelf under "Older vault files".

**Depth (his note on the sheets: "bring back depth", "make the background more deep, this one is really neutral")**
- The field is deeper and carries the song's colours (violet from above, the second colour from below) instead of a neutral blue-grey; the vignette is stronger.
- A floor lies far below the page on a real 3D stage, its lines in the light's two colours, receding toward a horizon at 40%; still motes sit at three distances (far and sharp, near and soft), kept faint over the page. Both are drawn once, never animated.
- Every plate has depth again: grain in the face, the edge facing the song catching its light, an inner bezel and a real shadow (buttons, floating bar, Studio, Snapshots, lyrics, art strip); the surface casts its shadow onto the page; the margin is a recessed channel with a lit edge.

**Words that changed:** "Load MP3" > "Load song"; "Change Cover Art" > "Change cover art"; "Table of Contents" > "Contents"; "VAULT HELD · N WORDS" > "N WORDS · N CHAMBERS"; "Unsaid & Stray Fragments" > "Unsaid"; modal titles shortened; "Armed", "Last Tether", "Craft & Hologram" gone.

**Not touched:** the vault key and every essay's text; 22hrs (art, link, timed lyrics); song, lyrics and Tap to time; Edit map; pieces; caption presets; exports' own layout; Esc still enters Focus when nothing is open (it closes Studio, Snapshots, Insert and the bar first now).

**Checks:** tools/check_a20.py 69 PASS / 0 FAIL; tools/check_a19b.py 25 PASS / 0 FAIL on a2.0 (the two spark lines became one: the retired canvas never draws); an a1.9 vault opened in a2.0: both essays, every chamber's text, Unsaid lines and the letter choice unchanged; at rest 0.000 s of work. **Needs his hands:** real MP3, the iPhone share sheet for snapshots, iCloud/Drive round trip phone to PC, how the light and the lit words feel on his screen.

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

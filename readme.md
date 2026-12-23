# TranscriptuS: Verum Simulacrum (`a2.3b`)

*Formerly the Push&Pull / Holographic Writing Studio. Designed and directed by Nate; built by Claude. Made by InNate Corporus.*

A writing studio for personal essays that grow out of a song. One file (`index.html`), nothing to install, nothing loaded from anywhere else. Created around **_The Push&Pull, Glitches, and the Shrouded Guardian_** by **Nate** ([@IZ.NENAD.AN](https://www.instagram.com/reel/DgB-TvyIf9D/?lqvp=MWF0cXRsNGN5emoxaQ==)).

---

## What it does

- **Essays in chambers:** a cover with its art, title, name and link; topics and subtopics you can rename, add, move and delete; a full view to read the whole.
- **The song above the page:** its name, artist and a link to where you listen. The lyric sheet: press a line and it stands in the essay as a quote, with its time. The waterline shows a light for every quote. Tap to time is a stopwatch you start together with the song. **Clear the sheet, keep my quotes** empties the lyrics and leaves what you quoted.
- **Editing the words:** bold, italics, strike, quotes, lists, four highlight colours you can name, lit words, looks, breaks, held breath, drop cap, pull lines. Undo goes back chapter by chapter.
- **Pictures as designs:** plain, framed, full bleed, beside the text, two side by side; GIFs stay whole. They live in the browser's big storage, so a heavy one fits on a phone too.
- **Pasting:** text from Word, Google Docs or a page takes the studio's letters and colour; bold, italics, links and lists stay. Nothing is fetched from the web.
- **Out of it:** PDF, a standalone HTML page, Markdown, and snapshots of the whole studio.
- **The guide,** what each version brought, and a line to the maker are inside the app: Guide.

---

## Running Locally

Because the studio has zero external dependencies, you can run it immediately:

1. Clone or download this repository.
2. Open `index.html` directly in any modern browser (Chrome, Edge, Firefox, Safari).

*(Optional)* To serve it locally over HTTP:

```bash
python -m http.server 8080
```

Then visit `http://localhost:8080`.

---

## Hosting on GitHub Pages

1. Push `index.html`, `README.md` and `.gitignore` to your GitHub repository.
2. Go to **Settings → Pages**.
3. Under **Build and deployment**, set **Source** to **Deploy from a branch**, select `main` (and `/ (root)`), and click **Save**.
4. TranscriptuS will go live at `https://<your-username>.github.io/<repo-name>/`.

---

## The home and the icon (a2.1)

Added to an iPhone's home screen it is its own app, **TS:VS**, with its own icon (the bookends). It opens on its home: the song's surface lights, its light falls, the name is written out and its colon lights; **write:** opens the piece. It belongs to opening the app: picking or making a piece goes straight to the page.

## The look (a2.0)

You write from underneath the song: it sits at the top edge and its light, coloured by the essay's own cover art, falls onto the page. A hollow T opens each chamber and an S closes it. Nothing moves unless you do something. Rules in `DESIGN.md`.

## Snapshots

A snapshot is the whole studio: every essay, picture, song, Unsaid line and setting, in one file. The core is the vault from Nate's own CRM, Sapphire.

- **By itself:** every hour while you write, and before anything is loaded, rolled back or deleted. Each one says why it was taken and how many words every essay had.
- **By you:** **Take snapshot** also hands you the file, `TranscriptuS_YYYY-MM-DD_HHMM.json`, for the other device.
- **Load snapshot** shows what would change first, essay by essay. **Merge** brings in what's new and fills what's empty; where both sides wrote in the same chapter you choose, or keep both. **Replace all** names what it would remove and asks again.
- The shelf keeps the newest 12 of each kind, and never drops the fullest copy of an essay.

## Data & Privacy Note

All writing, settings and pictures stay inside your browser (`localStorage` for the words, IndexedDB for the pictures and the snapshots). Nothing is sent to a server: a message to the maker opens in your own mail, and nothing of yours is in this repository. Phone and computer don't share a browser, so a snapshot file is how the studio travels.

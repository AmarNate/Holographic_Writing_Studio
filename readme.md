# TranscriptuS: Verum Simulacrum (`a2.2`)

*Formerly the Push&Pull / Holographic Writing Studio. Designed and directed by Nate; built by Claude.*

A zero-dependency, single-file holographic writing environment built for crafting multi-chamber personal essays and audio-synced reviews—created around **_The Push&Pull, Glitches, and the Shrouded Guardian_** by **Nate** ([@IZ.NENAD.AN](https://www.instagram.com/reel/DgB-TvyIf9D/?lqvp=MWF0cXRsNGN5emoxaQ==)).

---

## Architecture & Highlights

- **Single-File Portability (`index.html`):** All markup, styling, spatial particle canvas, SVG orbital geometry, and state logic live inside one self-contained HTML file—no build step, bundler, or external CDN required.
- **RGB Triple-Shield Hologram UI:** Custom CSS token matrix (`--rgb-r`, `--rgb-g`, `--rgb-b`, `--holo`, `--veil`) with mood-reactive chapter states, slice-glitch bursts, and a live skin switcher.
- **Multi-Chamber & Multi-Piece Vault:**
  - Dedicated **Cover & Title** chamber (`0. Cover & Title`) with customizable hero artwork, external reel links, and an interactive Table of Contents.
  - Structured chapters and sub-chambers with latched formatting relays (**Bold**, **Italic**, **Blockquote**, **Serif / Sans / Mono**), **Typewriter Flow**, **Echo Check**, and per-chamber **Unsaid Pockets**.
  - Separate **Piece** switcher and **+ New** piece creator backed by browser `localStorage`.
- **Per-Essay Audio Dome:** Each essay carries its own song, lyrics, cover art and link. Local MP3 loader with live timecode scrubbing, a synced lyric sheet you can paste and tap-to-time, and one-click timestamp cue chips (`Ctrl+Shift+K`) stamped straight into your draft. (KAIA — 22hrs keeps its own.)
- **Rich Media & Multi-Format Export:**
  - Drag-and-drop, clipboard paste, or `+Pic` insertion for visual frames with saved caption presets and width toggles (`100%` / `72%` / `48%`).
  - Export to **Standalone Holographic HTML** (with an interactive left-rail TOC and page-by-page navigation), **Holographic Print PDF**, **Markdown (`.md`)**; the whole studio travels as a **snapshot (`.json`)**.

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

A snapshot is the whole studio: every essay, picture, song timing, Unsaid line and setting. The core is the vault from Nate's own CRM, Sapphire.

- **By itself:** every hour while you write, and before anything is loaded, rolled back or deleted. Each one says why it was taken and how many words every essay had.
- **By you:** **Take snapshot** also hands you the file, `TranscriptuS_YYYY-MM-DD_HHMM.json`, for the other device.
- **Load snapshot** shows what would change first, essay by essay. **Merge** brings in what's new and fills what's empty; where both sides wrote in the same chapter you choose, or keep both. **Replace all** names what it would remove and asks again.
- The shelf keeps the newest 12 of each kind, and never drops the fullest copy of an essay.

## Data & Privacy Note

All writing, settings and pictures stay inside your browser (`localStorage`, plus an IndexedDB shelf for snapshots). Nothing is sent to a server, and nothing of yours is in this repository. Phone and computer don't share a browser, so a snapshot file is how the studio travels.
"""Serves this repo's folder to a Playwright context straight from disk at http://127.0.0.1:<port>/ (no server, no
port opened). Added a2.1 (7 Dec 2026): the checks no longer start a local http.server."""
import mimetypes, os

# since a2.3 a new browser starts on a clean first piece; the older checks were written on his 22hrs map, so they begin there
START_22 = """() => { if (KEEP.hold || ((document.getElementById('saveProblem') || {}).dataset || { why: '' }).why.startsWith('unread') || vault.docs['essay-22hrs'] || !Object.values(vault.docs).every(isStarter)) return false;
  vault.docs = { 'essay-22hrs': buildInitialEssayDoc() }; vault.activeDocId = 'essay-22hrs'; vault.activeSectionId = 'cover-main';
  const kept = saveVault(); if (!kept) { syncDocArtworkEverywhere(getActiveDoc()); renderChapterTree(); setViewMode('single'); } return kept; }"""

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

async def serve(ctx, port):
    async def handle(route):
        path = route.request.url.split("://", 1)[1].split("/", 1)[1].split("?")[0] if "/" in route.request.url.split("://", 1)[1] else ""
        f = os.path.join(ROOT, path or "index.html")
        if os.path.isdir(f): f = os.path.join(f, "index.html")
        if not os.path.isfile(f): return await route.fulfill(status=404, body="")
        ct = mimetypes.guess_type(f)[0] or "application/octet-stream"
        if f.endswith(".webmanifest"): ct = "application/manifest+json"
        with open(f, "rb") as fh: await route.fulfill(status=200, body=fh.read(), headers={"content-type": ct})
    await ctx.route(f"http://127.0.0.1:{port}/**", handle)

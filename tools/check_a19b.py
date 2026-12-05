"""a1.9b checks: calm when idle + the cold review's data-safety and correctness fixes.
Run from the repo root:  python3 tools/check_a19b.py
Every line proves a real result (a pixel moved, a key exists, text shown), never just "no error"."""
import asyncio, json, os, subprocess, sys, time, base64, struct, zlib
from playwright.async_api import async_playwright

PORT = 8771
BASE = f"http://127.0.0.1:{PORT}/index.html"
KEY = "nate_writing_studio_vault_v1"
results = []

def rec(name, ok, note=""):
    results.append({"check": name, "result": "PASS" if ok else "FAIL", "note": str(note)})
    print(("PASS " if ok else "FAIL ") + name + ("  - " + str(note) if note else ""))

def tiny_png(w=64, h=64):
    raw = b"".join(b"\x00" + bytes([(x * 4) % 256, (y * 4) % 256, 128, 255]) * 1 for y in range(h) for x in range(w) for _ in [0])
    rows = b"".join(b"\x00" + b"".join(bytes([(x * 4) % 256, (y * 4) % 256, 128, 255]) for x in range(w)) for y in range(h))
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")

async def idle_cost(page, ms=3000):
    cdp = await page.context.new_cdp_session(page)
    await cdp.send("Performance.enable")
    g = lambda d, k: [x["value"] for x in d["metrics"] if x["name"] == k][0]
    a = await cdp.send("Performance.getMetrics"); await page.wait_for_timeout(ms); b = await cdp.send("Performance.getMetrics")
    return round(g(b, "TaskDuration") - g(a, "TaskDuration"), 3)

async def main():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
            ctx = await br.new_context(viewport={"width": 1904, "height": 901}, accept_downloads=True)
            page = await ctx.new_page()
            errors = []; page.on("pageerror", lambda e: errors.append(str(e)))
            answers = []
            async def ans(dg):
                await (dg.accept(answers.pop(0)) if answers else dg.accept())
            page.on("dialog", lambda dg: asyncio.ensure_future(ans(dg)))

            await page.goto(BASE); await page.wait_for_timeout(1200)
            t = await page.title()
            import re as _re
            rec("version shows as the build's own", _re.search(r"TranscriptuS: Verum Simulacrum a\d+\.\d+[a-z]?", t) is not None, t)
            keys = await page.evaluate("Object.keys(localStorage)")
            rec("vault key unchanged", KEY in keys, ",".join(keys))

            # --- calm when idle
            await page.wait_for_timeout(4500)
            c = await idle_cost(page)
            rec("idle: no work at rest (main thread under 0.02 s per 3 s)", c < 0.02, f"{c} s (a1.9a measured 0.434 s)")
            retired = await page.evaluate("getComputedStyle(document.getElementById('spatialCanvas')).display === 'none'")
            if retired:
                rec("sparks retired (a2.0): their canvas is never drawn, so nothing loops", True)
            else:
                before = await page.evaluate("document.getElementById('spatialCanvas').toDataURL()")
                await page.wait_for_timeout(800)
                still = await page.evaluate("document.getElementById('spatialCanvas').toDataURL()")
                rec("idle: the field holds one still frame (not empty, not moving)", before == still and len(still) > 3000, len(still))
                for i in range(8):
                    await page.mouse.move(300 + i * 40, 300 + i * 10); await page.wait_for_timeout(60)
                moved = await page.evaluate("document.getElementById('spatialCanvas').toDataURL()")
                rec("touch the page: the sparks drift again", moved != still)
            await page.wait_for_timeout(5000)
            c2 = await idle_cost(page, 2000)
            rec("and rest again 4 s after the last touch", c2 < 0.02, f"{c2} s")

            # --- word count: paragraphs don't fuse
            n = await page.evaluate("countWordsFromHtml('<div>one</div><div>two</div><div>three<br>four</div>')")
            rec("word count: 4 words across paragraphs count as 4 (was 2)", n == 4, n)

            # --- inert parsing: text in the vault can't run while counting
            await page.evaluate("window.__ran = 0; countWordsFromHtml('<img src=x onerror=\"window.__ran=1\">hi')")
            await page.wait_for_timeout(300)
            rec("counting words never runs anything inside the text", await page.evaluate("window.__ran") == 0)

            # --- titles shown as text, not as code
            await page.evaluate("""() => { const d = getActiveDoc(); d.title = 'Q&A <b>bold</b> <img src=x onerror="window.__xss=1">';
                d.chapters[1].title = 'Why <3 me'; d.chapters[1].subs[0].title = 'Why <3 me'; saveVault(); }""")
            await page.reload(); await page.wait_for_timeout(1000)
            await page.click("#btnModeFull"); await page.wait_for_timeout(400)
            shown = await page.evaluate("document.querySelector('#fullEssayView .cover-main-title').textContent")
            rec("full essay view shows the title as written", shown.startswith("Q&A <b>bold</b>"), shown[:40])
            rec("a title can't run code", await page.evaluate("window.__xss") is None)
            await page.click("#btnModeSingle"); await page.wait_for_timeout(300)
            toc = await page.evaluate("[...document.querySelectorAll('#coverTocList *')].map(e=>e.textContent).join('|')")
            rec("contents list shows 'Why <3 me' whole", "Why <3 me" in toc, toc[:80])
            html = await page.evaluate("buildHolographicExportDocument(getActiveDoc(), false)")
            rec("export: title escaped in the HTML edition", "Q&amp;A &lt;b&gt;bold&lt;/b&gt;" in html and "onerror=\"window.__xss" not in html)

            # --- links: web addresses only
            answers[:] = ["javascript:alert(1)"]
            await page.click("#btnEditReelUrl"); await page.wait_for_timeout(300)
            url = await page.evaluate("getActiveDoc().reelUrl || ''")
            rec("a javascript: link is refused", not url.lower().startswith("javascript"), url)
            answers[:] = ["instagram.com/nate", "My reel"]
            await page.click("#btnEditReelUrl"); await page.wait_for_timeout(300)
            url = await page.evaluate("getActiveDoc().reelUrl")
            rec("a bare address becomes https://", url == "https://instagram.com/nate", url)
            href = await page.evaluate("document.getElementById('coverReelLink').getAttribute('href')")
            rec("the cover link points there", href == "https://instagram.com/nate", href)

            # --- a failed save is said out loud, and clears when saving works again
            await page.evaluate("""() => { window.__set = Storage.prototype.setItem;
                Storage.prototype.setItem = function(){ throw new DOMException('full','QuotaExceededError'); }; saveVault(); }""")
            banner = await page.evaluate("(document.getElementById('saveProblem')||{}).textContent || ''")
            rec("storage full: a 'Not saved' warning stays on screen", banner.startswith("Not saved"), banner[:50])
            await page.evaluate("() => { Storage.prototype.setItem = window.__set; saveVault(); }")
            rec("save works again: the warning goes", await page.evaluate("!document.getElementById('saveProblem')"))

            # --- pictures: PNG becomes WebP
            b64 = base64.b64encode(tiny_png()).decode()
            out = await page.evaluate("""async (b64) => { const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
                const f = new File([bin], 'shot.png', {type:'image/png'}); return await compressImageFile(f); }""", b64)
            rec("a pasted PNG is stored as WebP", out.startswith("data:image/webp"), out[:24])

            # --- file names keep their letters
            await page.evaluate("() => { getActiveDoc().title = 'Ćutanje i Šapat'; saveVault(); }")
            await page.click("#btnOpenExport"); await page.wait_for_timeout(300)
            async with page.expect_download() as dl:
                await page.click("#btnExpMd")
            name = (await dl.value).suggested_filename
            rec("export file name keeps Ć and Š", name == "Ćutanje-i-Šapat.md", name)
            md = await (await dl.value).path()
            rec("markdown has no '> undefined'", "> undefined" not in open(md, encoding="utf-8").read())
            if await page.is_visible("#btnCloseExport"): await page.click("#btnCloseExport")

            # --- play button follows the player
            await page.evaluate("""() => { const b = document.getElementById('btnDomePlay'); b.innerHTML = '&#10074;&#10074;';
                document.getElementById('trackPlayer').dispatchEvent(new Event('ended')); }""")
            icon = await page.evaluate("document.getElementById('btnDomePlay').textContent")
            rec("song ends: the button shows play again", icon == "▶", icon)

            # --- two tabs: the other tab's save shows here, not overwritten
            p2 = await ctx.new_page(); await p2.goto(BASE); await p2.wait_for_timeout(900)
            await p2.evaluate("() => { getActiveDoc().title = 'Written in tab two'; saveVault(); }")
            await page.wait_for_timeout(500)
            got = await page.evaluate("getActiveDoc().title")
            rec("tab one takes tab two's save", got == "Written in tab two", got)
            await p2.close()

            # --- import: damaged file changes nothing; good file replaces and keeps a copy for Undo
            before_v = await page.evaluate(f"localStorage.getItem('{KEY}')")
            bad = json.dumps({"docs": {"x": {"title": "no pages"}}})
            open("/tmp/bad_vault.json", "w").write(bad)
            await page.click("#btnOpenExport"); await page.wait_for_timeout(200)
            await page.set_input_files("#importVaultInput", "/tmp/bad_vault.json"); await page.wait_for_timeout(500)
            rec("damaged vault file: nothing changed", await page.evaluate(f"localStorage.getItem('{KEY}')") == before_v)
            good = json.loads(before_v); good["docs"][list(good["docs"])[0]]["title"] = "Imported from phone"
            open("/tmp/good_vault.json", "w").write(json.dumps(good))
            answers[:] = []
            await page.set_input_files("#importVaultInput", "/tmp/good_vault.json"); await page.wait_for_timeout(1500)
            v = await page.evaluate(f"JSON.parse(localStorage.getItem('{KEY}'))")
            kept = await page.evaluate(f"!!localStorage.getItem('{KEY}_before_import')")
            rec("good vault file: imported, the old one kept for Undo", "Imported from phone" in json.dumps(v) and kept)

            # --- an unreadable vault is kept aside before anything writes
            await page.evaluate(f"localStorage.setItem('{KEY}', '{{broken json')")
            await page.reload(); await page.wait_for_timeout(1200)
            side = await page.evaluate(f"Object.keys(localStorage).filter(k => k.startsWith('{KEY}_unreadable_'))")
            val = await page.evaluate(f"side => localStorage.getItem(side)", side[0]) if side else None
            rec("unreadable vault: its text is kept aside, untouched", val == "{broken json", side)

            rec("zero page errors", not errors, " | ".join(errors))
            await page.screenshot(path="/tmp/a19b_window.png")
            await br.close()
    finally:
        srv.terminate()
    passed = sum(r["result"] == "PASS" for r in results)
    print(f"\n{passed} PASS / {len(results) - passed} FAIL")
    json.dump(results, open("tools/check_results_a19b.json", "w"), indent=1, ensure_ascii=False)

asyncio.run(main())

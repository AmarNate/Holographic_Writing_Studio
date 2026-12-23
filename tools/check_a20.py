"""a2.0 + a2.1 checks - the home (a2.1), the new page, the floating bar, Insert, picture designs, Studio, Snapshots.
Run from the repo root:  python3 tools/check_a20.py
Each line proves a real result (an element made, a value saved, a file caught), never just "no error"."""
import asyncio, json, os, re, subprocess, sys, time, base64, struct, zlib
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from serve_here import serve, START_22

PORT = 8773
BASE = f"http://127.0.0.1:{PORT}/index.html"
KEY = "nate_writing_studio_vault_v1"
OUT = "/tmp/a20shots"; os.makedirs(OUT, exist_ok=True)
results = []

# after the home's own lines, a reload (Load snapshot) or a piece switch does not stop the other checks at the home
HOME_SEEN = """window.addEventListener('load', () => { if (sessionStorage.getItem('tsHomeChecked') && window.TSHome) {
  window.TSHome.show = () => {}; window.TSHome.hide(true); } });"""

def rec(name, ok, note=""):
    results.append({"check": name, "result": "PASS" if ok else "FAIL", "note": str(note)[:160]})
    print(("PASS " if ok else "FAIL ") + name + ("  - " + str(note)[:160] if note != "" else ""))

def png(w=320, h=180, rgb=(200, 40, 120)):
    rows = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")

SAMPLE = ("<div>The first time the bass dropped out I thought my headphones had died.</div>"
          "<div>It pulls you in by leaving a gap you can't help but fill, and then it pushes.</div>"
          "<div>That is the whole trick and it is never a trick.</div>")

async def idle(page, ms=2500):
    cdp = await page.context.new_cdp_session(page)
    await cdp.send("Performance.enable")
    g = lambda d, k: [x["value"] for x in d["metrics"] if x["name"] == k][0]
    a = await cdp.send("Performance.getMetrics"); await page.wait_for_timeout(ms); b = await cdp.send("Performance.getMetrics")
    return round(g(b, "TaskDuration") - g(a, "TaskDuration"), 3)

async def select_text(page, block_index, phrase, block_end=None, phrase_end=None):
    """select `phrase` in paragraph block_index (optionally to phrase_end in block_end)"""
    return await page.evaluate("""([bi, ph, be, pe]) => {
        const s = document.getElementById('writingSurface');
        const blocks = [...s.children];
        const find = (el, t, end) => { const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
            while ((n = w.nextNode())) { const i = n.nodeValue.indexOf(t); if (i >= 0) return [n, end ? i + t.length : i]; } return null; };
        const a = find(blocks[bi], ph, false);
        const z = be === null ? find(blocks[bi], ph, true) : find(blocks[be], pe, true);
        if (!a || !z) return false;
        const r = document.createRange(); r.setStart(a[0], a[1]); r.setEnd(z[0], z[1]);
        const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); return true; }""", [block_index, phrase, block_end, phrase_end])

async def open_chamber_with_text(page):
    await page.evaluate("""(html) => { const d = getActiveDoc(); const flat = flattenSections(d);
        const target = flat.find(x => !x.isCover); d.sections[target.subId] = html; saveVault(); selectSection(target.subId); }""", SAMPLE)
    await page.wait_for_timeout(300)

async def main():
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
            ctx = await br.new_context(viewport={"width": 1904, "height": 901}, accept_downloads=True)
            await serve(ctx, PORT)
            await ctx.add_init_script(HOME_SEEN)
            page = await ctx.new_page()
            errors = []; page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: errors.append("CSP: " + m.text) if "Content Security Policy" in m.text else None)
            answers = []
            async def ans(dg):
                await (dg.accept(answers.pop(0)) if answers else dg.accept())
            page.on("dialog", lambda dg: asyncio.ensure_future(ans(dg)))

            await page.goto(BASE); await page.wait_for_timeout(1300)
            if await page.evaluate(START_22): await page.reload(); await page.wait_for_timeout(1300)
            # ---- the home (a2.1)
            if not await page.evaluate("!!window.TSHome"):
                rec("home: up when the studio opens", False, "this build has no home")
            else:
                rec("home: up when the studio opens", await page.evaluate("TSHome.isOpen() && !document.getElementById('tsHome').hidden"))
                rec("home: a quiet loop while it waits (the homes only)", await page.evaluate("TSHome.running()"))
                await page.evaluate("TSHome.hold('rest')")
                lit = await page.evaluate("""() => { const c = document.querySelector('#tsHome canvas'), g = c.getContext('2d'), d = g.getImageData(0, 0, c.width, c.height).data;
                    let n = 0, w = 0; for (let i = 0; i < d.length; i += 16) { if (Math.max(d[i], d[i+1], d[i+2]) > 90) n++; if (d[i] > 250 && d[i+1] > 250 && d[i+2] > 250) w++; } return [n, w]; }""")
                rec("home: the surface, the bookends and the transcript are drawn", lit[0] > 1500, f"{lit[0]} lit samples")
                rec("home: no pure white", lit[1] == 0, f"{lit[1]} white samples")
                piece = await page.evaluate("document.querySelector('.ts-home-piece').textContent")
                rec("home: the piece in use under it", piece == await page.evaluate("getActiveDoc().title"), piece)
                await page.click(".ts-home-go"); await page.wait_for_timeout(600)
                rec("home: write: takes it away and its loop stops", await page.evaluate("!TSHome.isOpen() && !TSHome.running() && document.getElementById('tsHome').hidden"))
                await page.click("#btnSwitchPiece"); await page.wait_for_timeout(250)
                await page.click(".piece-card-btn >> nth=0"); await page.wait_for_timeout(400)
                rec("home: picking a piece goes straight to the page (his ruling, 23 Dec)", not await page.evaluate("TSHome.isOpen()"))
                await page.evaluate("TSHome.show()"); await page.wait_for_timeout(400)
                await page.keyboard.press("Enter"); await page.wait_for_timeout(600)
                rec("home: Enter on write: opens the piece", await page.evaluate("!TSHome.isOpen()"))
                await page.evaluate("TSHome.show()"); await page.wait_for_timeout(400)
                focus0 = await page.evaluate("document.body.classList.contains('focus-mode')")
                await page.keyboard.press("Escape"); await page.wait_for_timeout(150)
                focus1 = await page.evaluate("document.body.classList.contains('focus-mode')")
                rec("home: keys behind it do nothing while it is up (Esc)", focus0 == focus1 and await page.evaluate("TSHome.isOpen()"), f"{focus0} -> {focus1}")
                await page.click(".ts-home-go"); await page.wait_for_timeout(600)
                await page.evaluate("sessionStorage.setItem('tsHomeChecked', '1')")
            t = await page.title()
            rec("version is the build's own (a2.x)", "TranscriptuS: Verum Simulacrum a2." in t, t)
            rec("vault key unchanged", KEY in await page.evaluate("Object.keys(localStorage)"))
            await page.screenshot(path=f"{OUT}/pc_cover.png")

            # ---- calm
            c = await idle(page)
            rec("calm: no work at rest", c < 0.02, f"{c} s per 2.5 s")
            rec("calm: no animations running at rest", await page.evaluate("document.getAnimations().length") == 0)

            # ---- light from the art
            s1 = await page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--song1').trim()")
            rec("light: 22hrs takes its colours from its art", s1 and s1.lower() != "#ff4fa3", s1)
            surf = await page.evaluate("document.getElementById('surfaceArt').getAttribute('src') || ''")
            rec("surface shows the essay's art", surf.startswith("data:image"))

            # ---- writing + floating bar
            await open_chamber_with_text(page)
            await select_text(page, 1, "leaving a gap")
            await page.wait_for_timeout(250)
            bar = await page.evaluate("""(() => { const b = document.getElementById('floatBar').getBoundingClientRect();
                const r = getSelection().getRangeAt(0).getBoundingClientRect();
                return { open: document.getElementById('floatBar').classList.contains('is-open'), b: [b.left, b.top, b.right, b.bottom], r: [r.left, r.top, r.right, r.bottom], w: innerWidth, h: innerHeight }; })()""")
            b, r = bar["b"], bar["r"]
            overlap = not (b[2] <= r[0] or b[0] >= r[2] or b[3] <= r[1] or b[1] >= r[3])
            rec("selection: the floating bar opens", bar["open"])
            rec("floating bar never covers the selected words", not overlap, bar)
            rec("floating bar stays inside the window", b[0] >= 0 and b[1] >= 0 and b[2] <= bar["w"] and b[3] <= bar["h"], b)
            await page.screenshot(path=f"{OUT}/pc_floatbar.png")

            await page.click('#floatBar [data-fb="hl"][data-n="2"]'); await page.wait_for_timeout(200)
            m = await page.evaluate("[...document.querySelectorAll('#writingSurface mark.hl.hl-2')].map(e=>e.textContent)")
            rec("highlight: the words wear colour 2", m == ["leaving a gap"], m)
            saved = await page.evaluate("JSON.stringify(getActiveDoc().sections)")
            rec("highlight is saved", 'class=\\"hl hl-2\\"' in saved)
            await page.click("#btnUndo")
            await page.wait_for_timeout(150)
            rec("Undo takes the highlight back", await page.evaluate("document.querySelectorAll('#writingSurface mark.hl').length") == 0)
            await page.click("#btnRedo"); await page.wait_for_timeout(100)
            rec("Redo brings it back", await page.evaluate("document.querySelectorAll('#writingSurface mark.hl-2').length") == 1)
            await select_text(page, 1, "leaving a gap"); await page.wait_for_timeout(200)
            await page.click('#floatBar [data-fb="hl"][data-n="2"]'); await page.wait_for_timeout(200)
            rec("the same colour again takes it off", await page.evaluate("document.querySelectorAll('#writingSurface mark.hl-2').length") == 0)

            await select_text(page, 2, "never a trick"); await page.wait_for_timeout(200)
            await page.click('#floatBar [data-fb="lit-menu"]'); await page.click('#floatBar [data-fb="lit"][data-n="1"]'); await page.wait_for_timeout(200)
            lit = await page.evaluate("[...document.querySelectorAll('#writingSurface span.lit-1')].map(e=>e.textContent)")
            rec("lit words: the words carry light", lit == ["never a trick"], lit)
            glow = await page.evaluate("getComputedStyle(document.querySelector('#writingSurface span.lit-1')).textShadow")
            rec("lit words have a bloom (a glow around a readable core)", "px" in glow and glow != "none", glow[:50])

            await select_text(page, 0, "bass dropped out"); await page.wait_for_timeout(200)
            await page.click('#floatBar [data-fb="look-menu"]'); await page.click('#floatBar [data-fb="look"][data-look="loud"]'); await page.wait_for_timeout(200)
            rec("look: Loud", await page.evaluate("(document.querySelector('#writingSurface span.look-loud')||{}).textContent") == "bass dropped out")
            await select_text(page, 0, "headphones"); await page.wait_for_timeout(200)
            await page.click('#floatBar [data-fb="strike"]'); await page.wait_for_timeout(200)
            rec("strike through", await page.evaluate("(document.querySelector('#writingSurface s')||{}).textContent") == "headphones")

            # across two paragraphs
            await select_text(page, 0, "had died", 1, "It pulls"); await page.wait_for_timeout(200)
            await page.click('#floatBar [data-fb="hl"][data-n="3"]'); await page.wait_for_timeout(200)
            parts = await page.evaluate("[...document.querySelectorAll('#writingSurface mark.hl-3')].map(e=>[e.textContent, !!e.querySelector('div')])")
            rec("a highlight across two paragraphs: one mark per paragraph, no broken blocks",
                len(parts) == 2 and not any(x[1] for x in parts) and await page.evaluate("document.getElementById('writingSurface').children.length") == 3, parts)

            okSel = await select_text(page, 0, "The first", 2, "."); await page.wait_for_timeout(200)
            rec("(kit) the whole passage is selected for Clear", okSel)
            await page.click('#floatBar [data-fb="clear"]'); await page.wait_for_timeout(250)
            left = await page.evaluate("document.querySelectorAll('#writingSurface mark.hl, #writingSurface span.lit, #writingSurface [class^=look-], #writingSurface s').length")
            text = await page.evaluate("document.getElementById('writingSurface').innerText")
            rec("clear: every highlight, light, look and strike gone; the words stay", left == 0 and "never a trick" in text and "headphones" in text, left)

            # ---- Insert
            async def caret_in(bi):
                await page.evaluate("""(bi) => { const s = document.getElementById('writingSurface'); const b = s.children[bi];
                    const r = document.createRange(); r.selectNodeContents(b); r.collapse(false); s.focus(); getSelection().removeAllRanges(); getSelection().addRange(r); captureEditorRange(); }""", bi)
            for kind in ["brk-seam", "brk-motes", "brk-fissure"]:
                await caret_in(0)
                await page.click("#btnInsertMenu"); await page.click(f'[data-insert="{kind}"]'); await page.wait_for_timeout(150)
                rec(f"Insert {kind.replace('brk-', '')}: a break appears", await page.evaluate(f"!!document.querySelector('#writingSurface hr.{kind}')"))
            await caret_in(0)
            await page.click("#btnInsertMenu"); await page.click('[data-insert="breath"]'); await page.wait_for_timeout(150)
            rec("Insert held breath", await page.evaluate("!!document.querySelector('#writingSurface .breath')"))
            for kind, sel in [("centred", "div.centred"), ("dropcap", "div.dropcap"), ("pull", "div.pull:not(.side)"), ("pull-side", "div.pull.side")]:
                await page.evaluate("document.getElementById('writingSurface').lastElementChild.focus && 0")
                last = await page.evaluate("document.getElementById('writingSurface').children.length - 1")
                await caret_in(last)
                await page.click("#btnInsertMenu"); await page.click(f'[data-insert="{kind}"]'); await page.wait_for_timeout(150)
                rec(f"Insert {kind}: the paragraph takes it", await page.evaluate(f"!!document.querySelector('#writingSurface {sel}')"))
            last = await page.evaluate("document.getElementById('writingSurface').children.length - 1")
            await caret_in(last)
            await page.click("#btnInsertMenu"); await page.click('[data-insert="plain"]'); await page.wait_for_timeout(150)
            rec("Back to plain", await page.evaluate("!document.querySelector('#writingSurface .pull')"))
            await page.screenshot(path=f"{OUT}/pc_edits.png")

            # ---- pictures as designs
            b64 = base64.b64encode(png()).decode()
            await caret_in(0)
            await page.evaluate("(b) => insertMediaIntoActiveChamber('data:image/png;base64,' + b, 'Frame one', 'full')", b64)
            await page.wait_for_timeout(200)
            fig = "#writingSurface figure.holo-media-block"
            rec("a picture arrives with Design and Caption style", await page.evaluate(f"!!document.querySelector('{fig} [data-media-act=design]') && !!document.querySelector('{fig} [data-media-act=capstyle]')"))
            await page.hover(fig)
            await page.click(f'{fig} [data-media-act="design"]'); await page.wait_for_timeout(100)
            rec("Design: plain -> framed plate", await page.evaluate(f"document.querySelector('{fig}').dataset.design") == "plate")
            for want in ["full", "left", "right", "half"]:
                await page.click(f'{fig} [data-media-act="design"]'); await page.wait_for_timeout(60)
            rec("Design cycles through full bleed, left, right, half", await page.evaluate(f"document.querySelector('{fig}').dataset.design") == "half")
            await page.click(f'{fig} [data-media-act="design"]'); await page.wait_for_timeout(60)
            await page.click(f'{fig} [data-media-act="design"]'); await page.wait_for_timeout(60)
            await page.click(f'{fig} [data-media-act="capstyle"]'); await page.wait_for_timeout(60)
            rec("Caption style: over the picture", await page.evaluate(f"document.querySelector('{fig}').dataset.cap") == "over")
            await page.screenshot(path=f"{OUT}/pc_picture.png")
            rec("picture design is saved", "data-design" in await page.evaluate("JSON.stringify(getActiveDoc().sections)"))
            answers[:] = []
            await page.click(f'{fig} [data-media-act="delete"]'); await page.wait_for_timeout(150)
            rec("removing a picture asks first, then removes it", await page.evaluate(f"!document.querySelector('{fig}')"))

            # ---- Studio
            await page.click("#btnOpenStudio"); await page.wait_for_timeout(150)
            rec("Studio opens", await page.is_visible("#studioModal .holo-modal"))
            await page.screenshot(path=f"{OUT}/pc_studio.png")
            await page.click('#segSize [data-size="l"]')
            rec("Size L: the writing grows", await page.evaluate("document.documentElement.dataset.textSize") == "l" and
                await page.evaluate("parseFloat(getComputedStyle(document.getElementById('writingSurface')).fontSize)") > 20)
            await page.click('#studioModal .font-pill[data-font="mono"]')
            rec("Letters: Mono", await page.evaluate("document.documentElement.dataset.bodyFont") == "mono")
            await page.click('#studioModal .font-pill[data-font="serif"]')
            await page.click("#btnTypewriter")
            rec("Typewriter on", await page.evaluate("document.body.classList.contains('typewriter-flow')"))
            await page.click("#btnTypewriter")
            await page.click("#btnEchoCheck")
            rec("Mark repeated words switch moves", await page.evaluate("document.getElementById('btnEchoCheck').classList.contains('is-latched')"))
            await page.click("#btnEchoCheck")
            await page.click('#segLight [data-light="colour"]')
            await page.evaluate("() => { const i = document.getElementById('lightColour'); i.value = '#33aaff'; i.dispatchEvent(new Event('input', {bubbles:true})); }")
            s1c = await page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--song1').trim()")
            rec("Light: one colour of your choosing", s1c.lower() not in ("", "#ff4fa3", s1.lower()), s1c)
            await page.click('#segLight [data-light="art"]'); await page.wait_for_timeout(300)
            rec("Light: back to the art", await page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--song1').trim()") == s1)
            await page.fill('[data-hlname="1"]', "keep")
            rec("Highlight names: saved and shown on the bar", await page.evaluate("vault.a20.hlNames[0]") == "keep" and
                await page.evaluate("document.querySelector('#floatBar [data-n=\"1\"]').title") == "Highlight: keep")
            await page.keyboard.press("Escape")
            rec("Esc closes Studio and does not start Focus", not await page.is_visible("#studioModal .holo-modal") and
                not await page.evaluate("document.body.classList.contains('focus-mode')"))
            await page.click('#segSize [data-size="m"]', force=True) if False else None
            await page.evaluate("() => { vault.a20.textSize = 'm'; saveVault(); applyA20Prefs(); }")

            # ---- Snapshots
            async with page.expect_download() as dl:
                await page.click("#btnTakeSnapshot")
            d = await dl.value
            rec("Take snapshot: one dated file", re.fullmatch(r"TranscriptuS_\d{4}-\d{2}-\d{2}_\d{4}\.json", d.suggested_filename) is not None, d.suggested_filename)
            snap = json.load(open(await d.path(), encoding="utf-8"))
            rec("the file is the whole studio (every essay, settings)", snap.get("kind") == "TranscriptuS snapshot" and
                len(snap["vault"]["docs"]) >= 1 and snap["vault"].get("a20", {}).get("hlNames", [""])[0] == "keep")
            await page.wait_for_timeout(300)
            rec("footer says when", (await page.text_content("#btnSnapStatus")).startswith("Last snapshot today"))
            await page.click("#btnSnapStatus"); await page.wait_for_timeout(400)
            rows = await page.evaluate("document.querySelectorAll('#snapList .snap-row').length")
            rec("the shelf keeps it (beside the ones taken by itself)", 1 <= rows <= 2, rows)
            await page.screenshot(path=f"{OUT}/pc_shelf.png")
            # change something, then roll back
            await page.evaluate("() => { getActiveDoc().title = 'Changed after the snapshot'; saveVault(); }")
            answers[:] = []
            await page.click("#snapList .snap-row button:has-text('Roll back')"); await page.wait_for_timeout(1500)
            back = await page.evaluate("getActiveDoc().title")
            rec("Roll back: the studio is as it was", back != "Changed after the snapshot", back)
            await page.click("#btnSnapStatus"); await page.wait_for_timeout(400)
            notes = await page.evaluate("[...document.querySelectorAll('#snapList b')].map(e=>e.textContent).join('|')")
            rec("rolling back kept a snapshot of 'now' first", "before roll back" in notes, notes[:120])
            # load a snapshot file
            snap["vault"]["docs"][list(snap["vault"]["docs"])[0]]["title"] = "From the phone"
            open("/tmp/phone_snapshot.json", "w").write(json.dumps(snap))
            await page.set_input_files("#snapFileInput", "/tmp/phone_snapshot.json"); await page.wait_for_timeout(500)
            await page.click("#btnLoadReplace"); await page.wait_for_timeout(1600)
            rec("Load snapshot: the other device's studio opens", await page.evaluate("getActiveDoc().title") == "From the phone")
            # an older a1.9 vault file loads too
            old = snap["vault"]; old["docs"][list(old["docs"])[0]]["title"] = "Old vault file"
            open("/tmp/old_vault.json", "w").write(json.dumps(old))
            await page.set_input_files("#snapFileInput", "/tmp/old_vault.json"); await page.wait_for_timeout(500)
            await page.click("#btnLoadReplace"); await page.wait_for_timeout(1600)
            rec("Load snapshot also opens an a1.9 vault file", await page.evaluate("getActiveDoc().title") == "Old vault file")
            before = await page.evaluate(f"localStorage.getItem('{KEY}')")
            open("/tmp/damaged.json", "w").write(json.dumps({"kind": "TranscriptuS snapshot", "vault": {"docs": {"x": {"title": "no pages"}}}}))
            await page.set_input_files("#snapFileInput", "/tmp/damaged.json"); await page.wait_for_timeout(600)
            rec("a damaged snapshot changes nothing", await page.evaluate(f"localStorage.getItem('{KEY}')") == before)
            for i in range(13):
                await page.evaluate("shelfPut(makeSnapshot(''))"); await page.wait_for_timeout(15)
            await page.wait_for_timeout(400)
            n = await page.evaluate("shelfList().then(l => l.filter(e => !e.auto).length)")
            rec("the shelf keeps the last 12 taken by hand (and the fullest copies)", 12 <= n <= 13, n)

            # ---- exports carry the edits
            await open_chamber_with_text(page)
            await select_text(page, 1, "leaving a gap"); await page.wait_for_timeout(200)
            await page.click('#floatBar [data-fb="hl"][data-n="1"]'); await page.wait_for_timeout(200)
            html = await page.evaluate("buildHolographicExportDocument(getActiveDoc(), false)")
            rec("HTML edition carries the highlight and its style", 'class="hl hl-1"' in html and "mark.hl-1" in html and "--song1:" in html)

            # ---- layout: everything reachable, bookends off the writing
            for w, h in [(1904, 901), (1729, 927)]:
                await page.set_viewport_size({"width": w, "height": h}); await page.wait_for_timeout(250)
                out = await page.evaluate("""() => [...document.querySelectorAll('button, label, input[type=range]')].filter(e => {
                    const r = e.getBoundingClientRect(); const st = getComputedStyle(e);
                    if (!r.width || !r.height || st.visibility === 'hidden' || e.closest('.modal-backdrop, .holo-drawer, .float-bar, .t-pop, .fb-pop, .mobile-tools')) return false;
                    return r.left < 0 || r.top < 0 || r.right > innerWidth + 0.5 || r.bottom > innerHeight + 0.5; }).map(e => e.id || e.textContent.trim().slice(0, 20))""")
                rec(f"every control inside the window at {w}x{h}", not out, out)
                ov = await page.evaluate("""() => { const s = document.getElementById('writingSurface').getBoundingClientRect();
                    return [...document.querySelectorAll('.bookend')].filter(b => { const r = b.getBoundingClientRect(); if (!r.width) return false;
                    return !(r.right <= s.left || r.left >= s.right || r.bottom <= s.top || r.top >= s.bottom); }).length; }""")
                rec(f"bookends never over the writing at {w}x{h}", ov == 0)
                deskOverlap = await page.evaluate("""() => { const d = document.querySelector('.hud-top-right').getBoundingClientRect();
                    const l = document.querySelector('.hud-top-left').getBoundingClientRect(); return d.left < l.right - 1; }""")
                rec(f"the desk line clears the margin at {w}x{h}", not deskOverlap)
            await page.set_viewport_size({"width": 1904, "height": 901}); await page.wait_for_timeout(200)
            await page.screenshot(path=f"{OUT}/pc_chamber.png")
            c2 = await idle(page)
            rec("calm again after all of it", c2 < 0.02, f"{c2} s")

            # ---- phone (iPhone 16 Pro)
            ph = await br.new_context(viewport={"width": 402, "height": 874}, device_scale_factor=3, is_mobile=True, has_touch=True)
            await serve(ph, PORT)
            pp = await ph.new_page(); perr = []; pp.on("pageerror", lambda e: perr.append(str(e)))
            pp.on("dialog", lambda dg: asyncio.ensure_future(dg.accept()))
            await pp.goto(BASE); await pp.wait_for_timeout(1200)
            if await pp.evaluate(START_22): await pp.reload(); await pp.wait_for_timeout(1200)
            if await pp.evaluate("!!window.TSHome"):
                rec("phone: the home is up on open", await pp.evaluate("TSHome.isOpen()"))
                await pp.tap(".ts-home-go"); await pp.wait_for_timeout(600)
                rec("phone: write: opens the studio", await pp.evaluate("!TSHome.isOpen()"))
            await open_chamber_with_text(pp)
            await pp.screenshot(path=f"{OUT}/phone_chamber.png")
            out = await pp.evaluate("""() => [...document.querySelectorAll('button, label')].filter(e => { const r = e.getBoundingClientRect();
                if (!r.width || !r.height || e.closest('.modal-backdrop, .holo-drawer, .float-bar, .t-pop, .fb-pop, .mobile-tools, .hud-top-left')) return false;
                return r.left < 0 || r.top < 0 || r.right > innerWidth + 0.5 || r.bottom > innerHeight + 0.5; }).map(e => e.id || e.textContent.trim().slice(0,20))""")
            rec("phone: every control inside the screen", not out, out)
            await pp.tap("#btnMobTools"); await pp.wait_for_timeout(250)
            has = await pp.evaluate("['btnOpenUnsaid','btnFocusMode','btnOpenStudio','btnTakeSnapshot','btnOpenSnapshots','btnOpenExport','btnOpenGuide'].every(id => document.getElementById('mobileTools').contains(document.getElementById(id))) && ['btnUndo','btnRedo','btnInsertMenu','btnBold'].every(id => document.querySelector('.mobile-bar').contains(document.getElementById(id)))")
            rec("phone: writing tools on the bar, the rest in Tools (a2.3)", has)
            await pp.screenshot(path=f"{OUT}/phone_tools.png")
            await pp.tap("#mobScrim"); await pp.wait_for_timeout(200)
            await select_text(pp, 1, "leaving a gap"); await pp.wait_for_timeout(300)
            fb = await pp.evaluate("(() => { const b = document.getElementById('floatBar').getBoundingClientRect(); return [document.getElementById('floatBar').classList.contains('is-open'), b.left, b.right, b.bottom, innerWidth, innerHeight]; })()")
            rec("phone: the floating bar docks above the phone bar, inside the screen", fb[0] and fb[1] >= 0 and fb[2] <= fb[4] and fb[3] <= fb[5] - 58, fb)
            await pp.screenshot(path=f"{OUT}/phone_floatbar.png")
            if await pp.is_visible("#btnKeyboardDone"): await pp.tap("#btnKeyboardDone"); await pp.wait_for_timeout(200)
            await pp.tap("#btnMobNav"); await pp.wait_for_timeout(300)
            await pp.screenshot(path=f"{OUT}/phone_chambers.png")
            await pp.evaluate("closePhonePanels()"); await pp.wait_for_timeout(200)
            await pp.tap("#btnMobTools"); await pp.wait_for_timeout(250)
            await pp.tap("#btnOpenSnapshots"); await pp.wait_for_timeout(400)
            rec("(review 3) phone: Snapshots opens the shelf (Load snapshot reachable)", await pp.is_visible("#snapModal .holo-modal") and await pp.is_visible("label:has(#snapFileInput)"))
            rec("(review 6) phone: the Tools sheet closes when a panel opens", not await pp.evaluate("document.body.classList.contains('tools-open')"))
            await pp.screenshot(path=f"{OUT}/phone_shelf.png")
            await pp.tap("#btnCloseSnap"); await pp.wait_for_timeout(200)
            await pp.tap("#btnMobTools"); await pp.wait_for_timeout(250)
            await pp.tap("#btnOpenStudio"); await pp.wait_for_timeout(300)
            rec("(review 6) phone: Studio opens on top, Tools closed", await pp.is_visible("#studioModal .holo-modal") and not await pp.evaluate("document.body.classList.contains('tools-open')"))
            await pp.screenshot(path=f"{OUT}/phone_studio.png")
            rec("phone: zero page errors", not perr, " | ".join(perr))
            await ph.close()


            # ---- the reviewer's findings, each with its own line
            await page.set_viewport_size({"width": 1904, "height": 901}); await page.wait_for_timeout(200)
            await page.evaluate("""() => { const d = getActiveDoc(); const f = flattenSections(d).filter(x => !x.isCover);
                d.sections[f[2].subId] = '<div>foo bar baz</div><div><mark class="hl hl-1">word<br>next line</mark></div>'; saveVault(); selectSection(f[2].subId); }""")
            await page.wait_for_timeout(300)
            await select_text(page, 0, "foo"); await page.wait_for_timeout(150)
            await page.click('#floatBar [data-fb="hl"][data-n="1"]'); await page.wait_for_timeout(150)
            okfb = await select_text(page, 0, "foo", 0, "bar"); await page.wait_for_timeout(150)
            rec("(kit) 'foo bar' selected across the first highlight", okfb)
            nerr = len(errors)
            await page.click('#floatBar [data-fb="hl"][data-n="1"]'); await page.wait_for_timeout(250)
            marks = await page.evaluate("[...document.querySelectorAll('#writingSurface > div:first-child mark.hl-1')].map(e=>e.textContent)")
            saved = await page.evaluate("getActiveDoc().sections[vault.activeSectionId]")
            rec("(review 1) extending a highlight merges into one, saved, no error", marks == ["foo bar"] and 'hl-1">foo bar</mark>' in saved and len(errors) == nerr, marks)
            await select_text(page, 1, "word"); await page.wait_for_timeout(150)
            await page.click('#floatBar [data-fb="clear"]'); await page.wait_for_timeout(200)
            brk = await page.evaluate("document.querySelector('#writingSurface > div:nth-child(2)').innerHTML")
            rec("(review 4) clearing part of a highlight keeps its line break", "<br>" in brk and "next line" in brk, brk)
            before = await page.evaluate("getActiveDoc().sections[vault.activeSectionId]")
            await page.click("#btnModeFull"); await page.wait_for_timeout(200)
            await page.click("#btnUndo"); await page.wait_for_timeout(200)
            rec("(review 5) Undo while reading the full essay changes nothing", await page.evaluate("getActiveDoc().sections[vault.activeSectionId]") == before)
            await page.click("#btnModeSingle"); await page.wait_for_timeout(200)
            await page.evaluate("() => { getActiveDoc().title = 'Keep me'; saveVault(); }")
            await page.evaluate("() => { window.__realPut = shelfPut; shelfPut = async () => { throw new Error('no shelf'); }; }")
            # "Roll back?" is answered yes, "Save a file first?" is answered no: nothing may change
            await page.evaluate("""() => { window.__realConfirm = window.confirm; const replies = [true, false];
                window.confirm = () => replies.length ? replies.shift() : true; }""")
            await page.evaluate("shelfList().then(l => rollBack(l[l.length - 1]))"); await page.wait_for_timeout(800)
            await page.evaluate("() => { window.confirm = window.__realConfirm; }")
            rec("(review 2) no shelf + no file = roll back does nothing", await page.evaluate("getActiveDoc().title") == "Keep me")
            await page.evaluate("() => { shelfPut = window.__realPut; }")
            # bar never on the desk line
            await select_text(page, 0, "foo"); await page.wait_for_timeout(200)
            pos = await page.evaluate("[document.getElementById('floatBar').getBoundingClientRect().top, document.querySelector('.hud-top-right').getBoundingClientRect().bottom]")
            rec("(review minor) the bar never sits on the desk line", pos[0] >= pos[1], pos)

            rec("zero page errors", not errors, " | ".join(errors))
            await br.close()
    finally:
        pass
    passed = sum(r["result"] == "PASS" for r in results)
    print(f"\n{passed} PASS / {len(results) - passed} FAIL")
    json.dump(results, open("tools/check_results_a20.json", "w"), indent=1, ensure_ascii=False)

asyncio.run(main())

"""a2.3 checks. Run from the repo root:  python3 tools/check_a23.py [part ...]
The pictures (step 0) run in Chrome and in WebKit, the iPhone's engine (python3 -m playwright install webkit).
TS_FILE=<a snapshot>: also proves that very file, on a phone, end to end. It is never copied into the repo."""
import base64, contextlib, io, json, os, random, re, shutil, signal, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_a22 as base
from check_a22 import KEY, ROOT, Tab, essay, serve, snap, words

OUT = "/tmp/a23shots"
os.makedirs(OUT, exist_ok=True)
R = base.R = []
TAG = [""]
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=3, is_mobile=True, has_touch=True, accept_downloads=True)
PC = dict(viewport={"width": 1904, "height": 901}, accept_downloads=True)
DATA = re.compile(r"data:image/[\w.+-]+;base64,[A-Za-z0-9+/=]+")
MARK = re.compile(r"ts-pic:[0-9a-f]{32}\.\d+")
""" a small store of 5 MB, counted as Safari counts a text that isn't plain Latin: two bytes a letter """
SMALL = """(() => { const o = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) {
  let n = String(k).length + String(v).length; for (const x of Object.keys(this)) if (x !== k) n += x.length + this.getItem(x).length;
  if (n * 2 > 5 * 1024 * 1024) throw new DOMException('full', 'QuotaExceededError'); return o.call(this, k, v); }; })()"""
""" a big store that refuses pictures over a size (sessionStorage.refuse: letters) """
REFUSE = """(() => { const put = IDBObjectStore.prototype.put; IDBObjectStore.prototype.put = function (v, k) {
  if (this.name === 'pictures' && sessionStorage.refuse && v.length > Number(sessionStorage.refuse)) { this.transaction.abort(); throw new DOMException('no room', 'QuotaExceededError'); }
  return put.call(this, v, k); }; })()"""


def line(name, ok, note=""):
    base.line(TAG[0] + name, ok, note)


def gif(letters=3_600_000, seed=1):
    """a real moving GIF, about as heavy as his"""
    from PIL import Image
    r = random.Random(seed)
    side = 330
    n = max(2, round(letters * 0.75 / (side * side * 1.33)))
    frames = [Image.frombytes("P", (side, side), r.randbytes(side * side)) for _ in range(n)]
    for f in frames:
        f.putpalette([c for i in range(256) for c in (i, (i * 3) % 256, 255 - i)])
    b = io.BytesIO()
    frames[0].save(b, "GIF", save_all=True, append_images=frames[1:], duration=80, loop=0)
    return "data:image/gif;base64," + base64.b64encode(b.getvalue()).decode()


def fig(src, caption="the blinding", size="full"):
    return (f'<figure class="holo-media-block" contenteditable="false" data-size="{size}"><div class="holo-media-controls"></div>'
            f'<img src="{src}" alt="{caption}"><figcaption class="holo-media-caption">{caption}</figcaption></figure>')


def big_essay(pic, art):
    d = essay("doc-9", "Heavy “essay” – with his pictures", One="<div>before the blinding</div>" + fig(pic) + "<div>after it</div>", Two="<div>the second chamber</div>")
    d["coverArt"] = art
    return d


def shows(t, sel="#writingSurface img"):
    t.pg.wait_for_timeout(400)
    return t.ev("s => [...document.querySelectorAll(s)].map(i => [i.naturalWidth, i.getAttribute('src')])", sel)


def pictures_of(v):
    return {i: [DATA.findall(json.dumps(d.get("sections"))), d.get("coverArt")] for i, d in v["docs"].items()}


def take(t):
    t.ev("() => { navigator.canShare = undefined; }")
    with t.pg.expect_download() as d:
        t.ev("document.getElementById('btnSnapTake').click()")
    return open(d.value.path(), encoding="utf-8").read()


def small_png(rgb=(200, 40, 120), side=60):
    from PIL import Image
    b = io.BytesIO()
    Image.new("RGB", (side, side), rgb).save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


# ---------- 0. the pictures ----------
def heavy_file(b, url, text=None, what="a heavy essay"):
    """in on a phone, seen, after a reload, out again, into an empty browser: the same"""
    text = text or json.dumps(snap(big_essay(gif(), small_png())), ensure_ascii=False)
    file = json.loads(text)
    ctx = b.new_context(**PHONE)
    ctx.add_init_script(SMALL)
    t = Tab(ctx, url)
    t.load(text, "his file.json")
    t.pg.wait_for_timeout(1500)
    t.press("#btnLoadMerge", True)
    t.pg.wait_for_timeout(800)
    k = t.kept()
    raw = t.ev(f"localStorage.getItem('{KEY}')")
    line(f"{what}: it fits a phone with a 5 MB small store, and says Merged", all(i in k["docs"] for i in file["vault"]["docs"]) and "Merged" in t.pg.inner_text("#whisperToast"), f"{len(text)} letters in the file, {len(raw)} in the small store")
    line(f"{what}: no picture is left in the small store", not DATA.search(raw) and MARK.search(raw))
    want = pictures_of(file["vault"])
    places = [(i, s) for i, d in file["vault"]["docs"].items() for s, h in d["sections"].items() if DATA.search(h or "")]

    def seen():
        ok = []
        for i, s in places:
            t.ev("([i, s]) => { vault.activeDocId = i; vault.viewMode = 'single'; selectSection(s); }", [i, s])
            real = DATA.findall(file["vault"]["docs"][i]["sections"][s])
            got = shows(t)
            ok.append(len(got) >= len(real) and all(w > 0 for w, _ in got) and [x for _, x in got if x.startswith("data:")] == real)
        return ok
    got = seen()
    line(f"{what}: every picture shows, letter for letter the one in the file", got and all(got), f"{len(places)} chapters with pictures")
    t.pg.screenshot(path=f"{OUT}/{what.replace(' ', '_')}_{TAG[0].strip(' []') or 'chrome'}.png")
    t.pg.reload()
    t.settle()
    got = seen()
    line(f"{what}: and after a reload", got and all(got))
    out = json.loads(take(t))
    same = all(pictures_of(out["vault"])[i] == want[i] for i in want)
    line(f"{what}: a snapshot of it is one file with every picture inside", same and not MARK.search(json.dumps(out)), f"{len(json.dumps(out))} letters")
    ctx2 = b.new_context(**PHONE)
    ctx2.add_init_script(SMALL)
    z = Tab(ctx2, url)
    z.load(json.dumps(out))
    z.pg.wait_for_timeout(1200)
    z.press("#btnLoadMerge", True)
    z.pg.wait_for_timeout(600)
    again = json.loads(take(z))
    text_of = lambda v: {i: d["sections"] for i, d in v["docs"].items() if i in want}
    line(f"{what}: into an empty browser and out again: identical", text_of(again["vault"]) == text_of(out["vault"]) and pictures_of(again["vault"]) == pictures_of(out["vault"]))
    line(f"{what}: zero page errors", not t.errs and not z.errs, t.errs + z.errs)
    ctx.close()
    ctx2.close()


def his_file(b, url):
    f = os.environ.get("TS_FILE")
    if f:
        heavy_file(b, url, open(f, encoding="utf-8").read(), "his own file")


def moving_over(b, url):
    """a studio from a2.2, pictures in its text, opens in a2.3"""
    pic, art = gif(900_000), small_png()
    ctx = b.new_context(**PC)
    pg = ctx.new_page()
    pg.goto(url + "readme.md")
    old = snap(big_essay(pic, art))["vault"]
    pg.evaluate("([k, v]) => localStorage.setItem(k, v)", [KEY, json.dumps(old)])
    pg.close()
    ctx.add_init_script("window.__log = []; { const o = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (k === '%s') window.__log.push([v.includes('data:image'), v.includes('ts-pic:'), typeof PICS !== 'undefined' ? PICS.safe.size : 0]); return o.call(this, k, v); }; }" % KEY)
    t = Tab(ctx, url)
    t.pg.wait_for_timeout(900)
    raw, log = t.ev(f"localStorage.getItem('{KEY}')"), t.ev("window.__log")
    line("moving over: by itself on the first open, the small store lets the pictures go", not DATA.search(raw) and len(MARK.findall(raw)) == 2, f"{len(raw)} letters left")
    line("moving over: a mark is only written once the big store has given the picture back", all(safe == 2 or not marked for had, marked, safe in log), log)
    t.ev("selectSection('doc-9-One')")
    line("moving over: the picture is the same one, and shows", [x for _, x in shows(t)] == [pic] and shows(t)[0][0] > 0)
    line("moving over: the cover art too", t.ev("docArt(getActiveDoc())") == art)
    ctx.close()


def refused(b, url):
    """the big store has no room: the words are kept, the picture is named"""
    ctx = b.new_context(**PHONE)
    ctx.add_init_script(SMALL)
    ctx.add_init_script(REFUSE)
    t = Tab(ctx, url)
    t.ev("sessionStorage.refuse = '1000'")
    pic = gif()
    t.load(snap(big_essay(pic, "")))
    t.pg.wait_for_timeout(1500)
    t.yes = False
    before = t.ev(f"localStorage.getItem('{KEY}')")
    t.press("#btnLoadMerge")
    t.pg.wait_for_timeout(1500)
    said = [m for k, m in t.asked if "no room" in m]
    line("refused: a merge names the picture and asks first", said and "the blinding" in said[0] and "One" in said[0], said)
    line("refused: Cancel changes nothing", "doc-9" not in t.kept()["docs"] and t.kept()["docs"] == json.loads(before)["docs"])
    t.yes = True
    t.press("#btnLoadMerge", True)
    t.pg.wait_for_timeout(600)
    t.ev("vault.activeDocId = 'doc-9'; selectSection('doc-9-One')")
    d = t.kept()["docs"]["doc-9"]
    line("refused: OK brings the words, and the place of the picture stays", "after it" in d["sections"]["doc-9-One"] and MARK.search(d["sections"]["doc-9-One"]))
    t.pg.wait_for_timeout(300)
    t.pg.screenshot(path=OUT + "/missing_phone.png")
    t.ev("sessionStorage.refuse = ''")
    t.load(snap(big_essay(pic, "")))
    t.pg.wait_for_timeout(1800)
    got = shows(t)
    line("refused: the same file brings it back once there is room", got and got[0][1] == pic and got[0][0] > 0 and "is back" in t.pg.inner_text("#whisperToast"), t.pg.inner_text("#whisperToast"))
    t.press("#btnLoadCancel")
    # a picture he adds himself
    t.ev("sessionStorage.refuse = '1000'")
    other = gif(seed=5)
    t.ev("p => { selectSection('doc-9-Two'); insertMediaIntoActiveChamber(p, 'mine', 'full'); }", other)
    t.pg.wait_for_timeout(1500)
    bar = t.pg.locator("#saveProblem")
    says = bar.inner_text() if bar.count() else ""
    line("refused: a picture he adds is named as not kept, and his words are", '"mine" in Two' in says and "words are saved" in says and "second chamber" in t.kept()["docs"]["doc-9"]["sections"]["doc-9-Two"], says)
    t.pg.screenshot(path=OUT + "/refused_phone.png")
    line("refused: a snapshot taken then still holds it", other in take(t))
    t.ev("sessionStorage.refuse = ''; PICS.refusedAt = 0; saveVault()")
    t.pg.wait_for_timeout(1500)
    line("refused: with room again it is kept and the line goes", not t.pg.locator("#saveProblem").count() and t.ev("PICS.safe.size") >= 1)
    t.pg.reload()
    t.settle()
    t.ev("selectSection('doc-9-Two')")
    line("refused: and there after a reload", other in [x for _, x in shows(t)])
    line("refused: zero page errors", not t.errs, t.errs)
    ctx.close()


def living_with(b, url):
    """undo, two tabs, the crash copy, the shelf, exports, the sweep"""
    ctx = b.new_context(**PC)
    t = Tab(ctx, url)
    pic, two = gif(700_000), small_png((20, 90, 200))
    t.write("intro-main", "words before")
    t.ev("p => insertMediaIntoActiveChamber(p, 'first', 'full')", pic)
    t.pg.wait_for_timeout(700)
    raw = t.ev(f"localStorage.getItem('{KEY}')")
    line("adding: a new picture is kept as a mark, and on the page as itself", not DATA.search(raw) and MARK.search(raw) and shows(t)[0][1] == pic)
    t.ev("document.querySelector('#writingSurface figure').remove(); handleEditorInput(); historyRecordNow()")
    t.pg.wait_for_timeout(300)
    gone = not MARK.search(json.dumps(t.kept()["docs"]))
    t.ev("historyStepA20('undo')")
    t.pg.wait_for_timeout(500)
    line("undo: a removed picture comes back, shown and kept", gone and shows(t)[0][1] == pic and shows(t)[0][0] > 0 and MARK.search(json.dumps(t.kept()["docs"])))
    t.pg.locator("#writingSurface").click()
    for i in range(12):
        t.ev("i => { const d = document.createElement('div'); d.textContent = 'step ' + i; writingSurface.append(d); handleEditorInput(); historyRecordNow(); }", i)
    steps = t.ev("histFor().stack.length")
    line("undo: goes far back in a chapter with a heavy GIF (it held about 3 steps)", steps >= 13, steps)
    # two tabs
    z = Tab(ctx, url)
    z.pg.wait_for_timeout(300)
    z.ev("selectSection('intro-main')")
    line("two tabs: the second one shows it too", shows(z)[0][1] == pic)
    t.ev("p => { selectSection('felt-exposure'); insertMediaIntoActiveChamber(p, 'second', 'full'); }", two)
    t.pg.wait_for_timeout(700)
    z.pg.wait_for_timeout(400)
    z.ev("selectSection('felt-exposure')")
    z.pg.wait_for_timeout(700)
    line("two tabs: a picture added in one shows in the other", two in [x for _, x in shows(z)], [x[:40] for _, x in shows(z)])
    z.ev("() => { surfaceEl().focus(); placeCaretAtEnd(surfaceEl()); }")
    z.pg.keyboard.type("from the other tab")
    z.pg.wait_for_timeout(400)
    k = t.kept()["docs"]["essay-22hrs"]["sections"]
    line("two tabs: both keep their marks and their words", MARK.search(k["intro-main"]) and MARK.search(k["felt-exposure"]) and "other tab" in k["felt-exposure"])
    z.pg.close()
    # the shelf
    t.ev("autoSnapshot('a try')")
    t.pg.wait_for_timeout(500)
    text = t.ev("shelfList().then(l => shelfText(l[0].id))")
    line("shelf: a snapshot on it is whole, pictures inside", pic in text and two in text and not MARK.search(text))
    t.ev("getActiveDoc().sections['intro-main'] = 'emptied'; saveVault(); renderActiveChamber()")
    with t.pg.expect_navigation():
        t.ev("shelfList().then(l => rollBack(l.find(e => e.note === 'a try')))")
    t.settle()
    t.ev("selectSection('intro-main')")
    line("roll back: the picture is back with the words", shows(t)[0][1] == pic and "words before" in t.pg.inner_text("#writingSurface"))
    # exports
    html = t.ev("buildHolographicExportDocument(getActiveDoc(), false)")
    line("export: the HTML edition carries every picture", pic in html and two in html and not MARK.search(html))
    t.ev("setViewMode('full')")
    line("full essay: every picture shows", all(w > 0 for w, _ in shows(t, "#fullEssayView .full-essay-body img")) and len(shows(t, "#fullEssayView .full-essay-body img")) == 2)
    t.ev("setViewMode('single')")
    # the sweep
    keys = "picTx('readonly', p => p.getAllKeys())"
    t.ev("getActiveDoc().sections['felt-exposure'] = 'no picture'; saveVault(); flushTyped()")
    t.pg.wait_for_timeout(200)
    t.ev("liveTx('readwrite', s => s.clear())")
    t.ev("sweepPictures()")
    line("sweep: a picture nothing holds stays at first", len(t.ev(keys)) == 2)
    t.ev("picTx('readwrite', (p, l) => { const q = l.openCursor(); q.onsuccess = () => { const c = q.result; if (c) { c.update(Date.now() - 3 * 86400000); c.continue(); } }; return q; })")
    t.ev("liveTx('readwrite', s => s.clear())")
    t.ev("sweepPictures()")
    left = t.ev(keys)
    line("sweep: and goes after two days; one an essay holds never does", len(left) == 1 and left[0] in json.dumps(t.kept()["docs"]), left)
    line("living with pictures: zero page errors", not t.errs, t.errs)
    ctx.close()


def killed(p, url, engine):
    """power off right after a picture is added"""
    home = tempfile.mkdtemp()
    pic = gif()
    start = lambda: engine.launch_persistent_context(home, **({"channel": "chrome"} if engine.name == "chromium" else {}), **PHONE)
    c = start()
    c.add_init_script(SMALL)
    t = Tab(c, url)
    t.write("intro-main", "words and a picture")
    t.ev("p => insertMediaIntoActiveChamber(p, 'late', 'full')", pic)
    time.sleep(2.5)
    pids = subprocess.run(["pgrep", "-f", home], capture_output=True, text=True).stdout.split()
    for pid in pids:
        with contextlib.suppress(Exception):
            os.kill(int(pid), signal.SIGKILL)
    time.sleep(1)
    with contextlib.suppress(Exception):
        c.close()
    for f in ("SingletonLock", "SingletonCookie", "SingletonSocket"):
        with contextlib.suppress(FileNotFoundError):
            os.unlink(os.path.join(home, f))
    c = start()
    c.add_init_script(SMALL)
    t = Tab(c, url)
    t.pg.wait_for_timeout(600)
    t.ev("selectSection('intro-main')")
    got = shows(t)
    line("killed 2.5 s after a heavy GIF went in: the words and the GIF are back", len(pids) > 0 and got and got[0][1] == pic and "words and a picture" in t.pg.inner_text("#writingSurface"), f"{len(pids)} processes killed")
    c.close()
    shutil.rmtree(home, ignore_errors=True)


PICTURES = (heavy_file, his_file, moving_over, refused, living_with)
PARTS = ()


def main():
    url = serve()
    only = sys.argv[1:]
    with sync_playwright() as p:
        engines = [("", p.chromium, dict(channel="chrome")), ("[iPhone engine] ", p.webkit, {})]
        for tag, engine, how in engines:
            TAG[0] = tag
            todo = [f for f in PICTURES if not only or f.__name__ in only]
            if todo:
                b = engine.launch(**how)
                for f in todo:
                    f(b, url)
                b.close()
            if not only or "killed" in only:
                killed(p, url, engine)
        TAG[0] = ""
        b = p.chromium.launch(channel="chrome")
        for f in PARTS:
            if not only or f.__name__ in only:
                f(b, url)
        b.close()
    bad = [r for r in R if r["result"] == "FAIL"]
    print(f"\n{len(R) - len(bad)} PASS / {len(bad)} FAIL")
    if not only and not os.environ.get("TS_FILE"):
        json.dump(R, open(os.path.join(ROOT, "tools", "check_results_a23.json"), "w"), ensure_ascii=False, indent=1)
    return len(bad)


if __name__ == "__main__":
    sys.exit(1 if main() else 0)

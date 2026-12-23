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

# ---------- 1 and 2. the song, its sheet, its times ----------
def song_part(b, url):
    ctx = b.new_context(**PC)
    t = Tab(ctx, url)
    left = t.ev("[...document.querySelectorAll('audio, #domeScrubber, #btnDomePlay, #audioFileInput, #segMotion')].map(e => e.id)")
    line("song: the file, its player and everything that waited for it are gone", not left, left)
    t.write("intro-main", "First ")
    t.press("#btnCue")
    line("+ Cue opens the sheet, the caret keeps its place", t.pg.locator("#lyricsDrawer.is-open").count() == 1)
    t.press(".lyric-row:nth-child(12) .lyric-line-btn")
    t.press(".lyric-row:nth-child(3) .lyric-line-btn")
    q = t.ev("quotesIn(getActiveDoc())")
    line("quotes: a press on a line puts it in the essay with its time", len(q) == 2 and all(x["t"] and x["line"] for x in q), q)
    line("waterline: a light for every quote, and the held line", t.pg.locator(".water-light").count() == 2 and t.pg.locator(".water-held").count() == 1)
    t.ev("selectSection('felt-pulse')")
    t.press(".water-light >> nth=0")
    line("waterline: a press on a light goes to its quote", t.ev("vault.activeSectionId") == "intro-main")
    before, n = t.ev("getActiveDoc().sections['intro-main']"), t.ev("docSong(getActiveDoc()).lyrics.length")
    t.ev("document.querySelector('.lyric-row:nth-child(5) .lyric-hold').click()")
    held = t.ev("docSong(getActiveDoc()).held")
    line("held: the dot holds that line at the surface", held and held["line"] in t.pg.inner_text("#domeLiveLyric"), held)
    t.yes = False
    t.press("#btnClearSheet")
    line("clear: it says what goes and what stays; Cancel changes nothing", f"{n} lines go" in t.asked[-1][1] and "2 quotes stay" in t.asked[-1][1] and t.ev("docSong(getActiveDoc()).lyrics.length") == n, t.asked[-1][1])
    t.yes = True
    t.press("#btnClearSheet")
    t.pg.wait_for_timeout(600)
    k = t.kept()["docs"]["essay-22hrs"]
    line("clear: the sheet is empty, every quote is still in the essay", k["song"]["lyrics"] == [] and k["sections"]["intro-main"] == before)
    line("clear: the held line stays at the surface", held["line"] in t.pg.inner_text("#domeLiveLyric"))
    line("clear: a snapshot of before is on the shelf", any("before clearing" in e["note"] for e in t.shelf()))
    t.pg.locator("#lyricsContainer .holo-mini-btn").click()
    line("clear: Bring the sheet back does, whole", t.ev("docSong(getActiveDoc()).lyrics.length") == n and not t.ev("docSong(getActiveDoc()).cleared"))
    whole = t.kept()["docs"]["essay-22hrs"]
    t.press("#btnClearSheet")
    t.pg.wait_for_timeout(500)
    t.pg.reload()
    t.settle()
    line("clear: still empty after a reload, the quotes too", t.ev("docSong(getActiveDoc()).lyrics.length") == 0 and len(t.ev("quotesIn(getActiveDoc())")) == 2)
    whole["sections"]["felt-pulse"] = "from the other device"
    t.load(snap(whole))
    t.press("#btnLoadMerge", True)
    line("clear: a merge doesn't fill a sheet he emptied", t.ev("docSong(getActiveDoc()).lyrics.length") == 0 and "other device" in json.dumps(t.kept()))
    # the fields and the times
    t.press("#btnSongName")
    t.pg.fill("#songTitleInput", "Alien")
    t.pg.fill("#songArtistInput", "Somebody")
    t.pg.fill("#songLinkInput", "music.example.com/alien")
    t.pg.fill("#lyricsEditText", "[00:28.31]no space after it\n0:31 plain\n[1:03] bracketed\nno time at all")
    t.press("#btnLyricsSave")
    got = t.kept()["docs"]["essay-22hrs"]["song"]
    line("fields: name, artist and link are kept, and the link shows", got["title"] == "Alien" and got["artist"] == "Somebody" and t.pg.get_attribute("#songLink", "href") == "https://music.example.com/alien" and t.pg.locator("#songLink").is_visible())
    line("times: 0:15, [0:15] and [00:15.20] are all understood", [(x["t"], x["line"]) for x in got["lyrics"]] == [("0:28", "no space after it"), ("0:31", "plain"), ("1:03", "bracketed"), ("", "no time at all")], got["lyrics"])
    t.press("#btnSongName")
    t.pg.fill("#songLinkInput", "javascript:alert(1)")
    t.press("#btnLyricsSave")
    line("fields: something that isn't a web address is refused", t.kept()["docs"]["essay-22hrs"]["song"]["link"].startswith("https://music"))
    t.press("#btnLyricsCancel")
    t.press("#btnTimeLyrics")
    line("stopwatch: it waits for him to start it", t.pg.inner_text("#tapClock") == "0:00.0" and "Start" in t.pg.inner_text("#btnTapMark"))
    t.press("#btnTapMark")
    t.pg.wait_for_timeout(1900)
    t.press("#btnTapMark")
    t.press("#btnTapPause")
    a = t.pg.inner_text("#tapClock")
    t.pg.wait_for_timeout(700)
    b2 = t.pg.inner_text("#tapClock")
    t.press("#btnTapMark")
    for _ in range(3):
        t.pg.wait_for_timeout(500)
        t.press("#btnTapMark")
    ts = t.ev("docSong(getActiveDoc()).lyrics.map(l => l.t)")
    line("stopwatch: each Mark is that line's time, Pause stops the clock", ts[0] == "0:02" and a == b2 and all(ts) and ts == sorted(ts), [ts, a, b2])
    t.press("#btnTapDone")
    line("stopwatch: nothing runs once it is closed", not t.ev("TAP.on"))
    old = essay("doc-old", "From before", One="x")
    old["song"] = {"title": "An old song", "len": 200, "lyrics": [{"t": "", "line": "[01:03.65]Tryna peek in"}, {"t": "0:10", "line": "fine"}]}
    t.press("#btnCloseLyrics")
    t.load(snap(old))
    t.press("#btnLoadMerge", True)
    got = t.kept()["docs"]["doc-old"]["song"]
    line("an essay from before with a song opens clean, name and lyrics whole, and its times are read", got["title"] == "An old song" and got["lyrics"] == [{"t": "1:03", "line": "Tryna peek in"}, {"t": "0:10", "line": "fine"}], got)
    line("song: zero page errors", not t.errs, t.errs)
    ctx.close()


# ---------- 3. the phone ----------
OFF = """(sel) => [...document.querySelectorAll(sel)].filter(e => { const r = e.getBoundingClientRect(); if (!r.width || !e.offsetParent && getComputedStyle(e).position !== 'fixed') return false;
  e.scrollIntoView({ block: 'nearest' }); const q = e.getBoundingClientRect(), h = document.elementFromPoint(q.x + q.width / 2, q.y + q.height / 2);
  return q.left < -0.5 || q.top < 0 || q.right > innerWidth + 0.5 || q.bottom > (window.visualViewport.height + 0.5) || !h || !(e === h || e.contains(h)); }).map(e => e.id || e.dataset.insert || e.dataset.press || e.textContent.trim().slice(0, 20))"""
SMALLER = """(sel) => [...document.querySelectorAll(sel)].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.height && r.height < 43.5; }).map(e => [e.id || e.textContent.trim().slice(0, 20), Math.round(e.getBoundingClientRect().height)])"""
KEYBOARD = """(h) => { const v = window.visualViewport; if (h) Object.defineProperty(v, 'height', { get: () => innerHeight - h, configurable: true }); else delete v.height; v.dispatchEvent(new Event('resize')); }"""


def select(t, block, start, end):
    t.ev("""([b, s, e]) => { const w = document.createTreeWalker(writingSurface.children[b], 4), n = w.nextNode(), r = document.createRange(); r.setStart(n, s); r.setEnd(n, e);
      const g = getSelection(); g.removeAllRanges(); g.addRange(r); }""", [block, start, end])
    t.pg.wait_for_timeout(250)


def phone_part(b, url):
    """three times: the home-screen app, Chrome with its bottom row, Chrome without it"""
    for name, h in (("home-screen app", 874), ("Chrome with its row", 664), ("Chrome without its row", 734)):
        ctx = b.new_context(**{**PHONE, "viewport": {"width": 402, "height": h}})
        t = Tab(ctx, url)
        t.ev("getActiveDoc().sections['intro-main'] = Array.from({ length: 30 }, (_, i) => `<div>line ${i} with words to select in it</div>`).join(''); saveVault(); selectSection('intro-main')")
        bad = t.ev(OFF, ".mobile-bar button, .phone-top button, .audio-dome-wrap button")
        line(f"phone, {name}: the bar, the view switch and the surface are in reach", not bad, bad)
        t.pg.tap("#btnMobTools")
        t.pg.wait_for_timeout(200)
        bad = t.ev(OFF, "#mobileTools button")
        line(f"phone, {name}: Tools, in groups, all in reach", not bad and t.pg.locator(".tool-head").count() == 3, bad)
        t.pg.tap("#btnMobTools")
        t.pg.tap("#btnInsertMenu")
        t.pg.wait_for_timeout(200)
        bad = t.ev(OFF, "#insertMenu .t-pop button")
        line(f"phone, {name}: + Insert is one list, on top, all in reach", not bad, bad)
        t.pg.evaluate("document.getElementById('insertMenu').classList.remove('is-open')")
        t.pg.locator("#writingSurface > div").nth(2).tap()
        t.pg.wait_for_timeout(200)
        t.ev(KEYBOARD, 336)
        t.pg.wait_for_timeout(250)
        bad = t.ev(OFF, ".mobile-bar button")
        line(f"phone, {name}: with the keyboard up the bar stands on it, Done first", not bad and t.pg.locator("#btnKeyboardDone").is_visible() and t.ev("Math.round(document.querySelector('.mobile-bar').getBoundingClientRect().bottom)") == h - 336, bad)
        t.ev("() => { surfaceEl().focus(); placeCaretAtEnd(writingSurface.children[12]); }")
        t.ev(KEYBOARD, 0)
        t.ev(KEYBOARD, 336)
        t.pg.wait_for_timeout(150)
        low = t.ev("(() => { const r = getSelection().getRangeAt(0).getClientRects()[0] || getSelection().anchorNode.getBoundingClientRect(); return [Math.round(r.bottom), Math.round(document.querySelector('.mobile-bar').getBoundingClientRect().top)]; })()")
        line(f"phone, {name}: the line he is on is never behind the keyboard or the bar", low[0] <= low[1], low)
        select(t, 12, 0, 8)
        for menu in ("lit-menu", "look-menu"):
            t.pg.tap(f'[data-fb="{menu}"]')
            t.pg.wait_for_timeout(150)
            bad = t.ev(OFF, ".fb-menu.is-open .fb-pop button")
            line(f"phone, {name}: {'Lit' if menu == 'lit-menu' else 'Aa'} opens upward, all four in reach with the keyboard up", not bad and t.pg.locator(".fb-menu.is-open .fb-pop button").count() == 4, bad)
        if h == 874:
            t.pg.screenshot(path=f"{OUT}/phone_keyboard_{TAG[0].strip(' []') or 'chrome'}.png")
        t.pg.tap('[data-look="loud"]')
        line(f"phone, {name}: and it does it", "look-loud" in json.dumps(t.kept()["docs"]["essay-22hrs"]["sections"]["intro-main"]))
        t.pg.tap("#btnKeyboardDone")
        t.ev(KEYBOARD, 0)
        t.pg.wait_for_timeout(200)
        line(f"phone, {name}: Done lets go of the selected words, and the word bar leaves with the keyboard (a2.3b)", t.ev("getSelection().isCollapsed && !floatBar.classList.contains('is-open')"))
        line(f"phone, {name}: Done puts the keyboard away", t.ev("document.activeElement !== writingSurface") and not t.ev("document.body.classList.contains('is-typing')"))
        t.pg.set_viewport_size({"width": 402, "height": h - 70 if h > 700 else h + 70})
        t.pg.wait_for_timeout(200)
        bad = t.ev(OFF, ".mobile-bar button")
        line(f"phone, {name}: the page growing or shrinking under his thumb hides nothing", not bad, bad)
        t.pg.set_viewport_size({"width": 402, "height": h})
        for opener, win in (("btnOpenStudio", "studioModal"), ("btnOpenGuide", "guideModal"), ("btnOpenExport", "exportModal"), ("btnAddMedia", "mediaModal"), ("btnNewDoc", "newPieceModal"), ("btnSwitchPiece", "switchPieceModal"), ("btnOpenUnsaid", "unsaidModal")):
            t.ev("i => document.getElementById(i).click()", opener)
            t.pg.wait_for_timeout(120)
            bad = t.ev(base.REACH, "#" + win)
            small = t.ev("w => [...document.querySelectorAll(`#${w} input:not([type=file]):not([type=color]):not([type=radio]), #${w} textarea, #${w} select`)].filter(e => e.offsetParent && parseFloat(getComputedStyle(e).fontSize) < 16).map(e => e.id)", win)
            line(f"phone, {name}: {win} is whole, and no field makes the page zoom", not bad and not small, [bad, small])
            t.ev("w => document.getElementById(w).classList.remove('is-open')", win)
            t.pg.wait_for_timeout(60)
        t.pg.tap("#btnToggleLyrics")
        t.pg.wait_for_timeout(150)
        bad = t.ev(OFF, "#lyricsDrawer .drawer-head-tools button, #lyricsDrawer .sheet-foot button")
        line(f"phone, {name}: the lyric sheet's buttons are in reach", not bad, bad)
        t.ev("document.getElementById('btnEditLyrics').click()")
        t.pg.locator("#lyricsEditText").tap()
        t.ev(KEYBOARD, 336)
        t.pg.wait_for_timeout(200)
        bad = t.ev(OFF, "#btnFieldDone")
        line(f"phone, {name}: any other field has its own Done above the keyboard", t.pg.locator("#btnFieldDone").is_visible() and not bad, bad)
        t.pg.tap("#btnFieldDone")
        line(f"phone, {name}: and it works", t.ev("document.activeElement.id") != "lyricsEditText")
        t.ev(KEYBOARD, 0)
        t.press("#btnCloseLyrics")
        if h == 874:
            small = t.ev(SMALLER, ".mobile-bar button, .phone-top button, .float-bar button")
            line("phone: everything on the bar is a finger high (44)", not small, small)
        line(f"phone, {name}: zero page errors", not t.errs, t.errs)
        ctx.close()


def pc_part(b, url):
    for w, h in ((1904, 901), (1729, 927), (1280, 720), (1100, 800), (1024, 768), (820, 1180)):
        ctx = b.new_context(viewport={"width": w, "height": h})
        t = Tab(ctx, url)
        t.ev("getActiveDoc().sections['intro-main'] = Array.from({ length: 30 }, (_, i) => `<div>line ${i} with words to select in it</div>`).join(''); saveVault(); selectSection('intro-main')")
        bad = t.ev(OFF, ".hud-top-right button, .audio-dome-wrap button, .stage-bottom-bar button, .crescent-dock button")
        over = t.ev("document.querySelector('.hud-top-right').getBoundingClientRect().bottom <= document.querySelector('.stage-viewport').getBoundingClientRect().top")
        rows = t.ev("Math.round(document.querySelector('.hud-top-right').getBoundingClientRect().height)")
        line(f"PC {w}x{h}: every tool on screen and pressable, none over the page", not bad and over and (w < 1200 or rows < 34), [bad, over, rows])
        last = t.ev("(() => { const v = document.querySelector('.stage-viewport').getBoundingClientRect().bottom; return [...writingSurface.children].findLastIndex(e => e.getBoundingClientRect().bottom < v - 6); })()")
        select(t, last, 0, 8)
        for menu in ("lit-menu", "look-menu"):
            t.pg.click(f'[data-fb="{menu}"]')
            bad = t.ev("[...document.querySelectorAll('.fb-menu.is-open .fb-pop button')].filter(e => { const r = e.getBoundingClientRect(); return r.bottom > innerHeight || r.right > innerWidth || r.top < 0; }).length")
            line(f"PC {w}x{h}: {menu} opens inside the window on the lowest line", bad == 0, bad)
        ctx.close()


# ---------- 4. writing and pasting ----------
PASTE = """(items) => { const s = document.getElementById('writingSurface'); s.focus(); const dt = new DataTransfer();
  for (const [t, v] of items) { if (t.startsWith('image/')) dt.items.add(new File([Uint8Array.from(atob(v), c => c.charCodeAt(0))], 'image.png', { type: t })); else dt.setData(t, v); }
  const e = new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true }); if (!e.clipboardData || !e.clipboardData.types.length) Object.defineProperty(e, 'clipboardData', { value: dt });
  s.dispatchEvent(e); return e.defaultPrevented; }"""
WORD = """<html xmlns:o="urn:schemas-microsoft-com:office:office"><head><style>p.MsoNormal{font-family:Calibri}</style></head><body><!--StartFragment-->
<p class=MsoNormal><span style='font-family:"Calibri";color:black'>A plain start with <b>bold</b>, <i>slanted</i> and <a href="https://example.com/x">a link</a>.<o:p></o:p></span></p>
<p class=MsoListParagraphCxSpFirst style='text-indent:-.25in;mso-list:l0 level1 lfo1'><![if !supportLists]><span style='font-family:Symbol'><span style='mso-list:Ignore'>·<span>&nbsp;&nbsp;&nbsp;</span></span></span><![endif]>first point</p>
<p class=MsoListParagraphCxSpLast style='text-indent:-.25in;mso-list:l0 level1 lfo1'><![if !supportLists]><span style='mso-list:Ignore'>·<span>&nbsp;&nbsp;</span></span><![endif]>second point</p>
<p class=MsoNormal><img src="file:///C:/x/image001.png"></p><!--EndFragment--></body></html>"""
GOOGLE = """<meta charset='utf-8'><b style="font-weight:normal;" id="docs-internal-guid-1"><p dir="ltr" style="line-height:1.38"><span style="font-size:11pt;font-family:Arial,sans-serif;color:#000000;font-weight:400">Google says </span><span style="font-size:11pt;color:#000000;font-weight:700">loud</span><span style="font-style:italic;font-weight:400"> and slow</span></p><br><ul><li dir="ltr" style="list-style-type:disc;color:#000000"><p dir="ltr"><span style="color:#000000;font-weight:400">one</span></p></li><li dir="ltr"><p dir="ltr"><span>two</span></p></li></ul><p><img src="https://tracker.example/p.png" onerror="window.__p=1"></p></b>"""


def writing_part(b, url):
    ctx = b.new_context(**PC)
    seen = []
    ctx.on("request", lambda r: seen.append(r.url) if "example" in r.url else None)
    t = Tab(ctx, url)
    sec = lambda i: t.kept()["docs"]["essay-22hrs"]["sections"][i]

    def fresh(i, html=""):
        t.ev("([i, h]) => { getActiveDoc().sections[i] = h; saveVault(); delete HIST.bySection[i]; selectSection(i); surfaceEl().focus(); placeCaretAtEnd(surfaceEl()); }", [i, html])
    for btn, tag in (("#btnBullets", "ul"), ("#btnNumbers", "ol")):
        fresh("intro-main")
        t.pg.keyboard.type("a paragraph")
        t.pg.keyboard.press("Enter")
        t.press(btn)
        t.pg.keyboard.type("first item")
        t.pg.keyboard.press("Enter")
        t.pg.keyboard.type("second")
        t.pg.wait_for_timeout(200)
        h = sec("intro-main")
        line(f"list ({tag}): started on a new line, the words go into it", "paragraphfirst" not in h and re.search(rf"<{tag}><li>(<[^>]+>)*first item", h) and "second" in h, h)
    fresh("intro-main")
    t.pg.keyboard.type("already here")
    t.press("#btnBullets")
    t.pg.keyboard.type(" and on")
    t.pg.wait_for_timeout(150)
    line("list: on a line with words the caret stays at its place", "already here and on" in sec("intro-main"), sec("intro-main"))
    fresh("felt-pulse")
    t.ev(PASTE, [["text/html", WORD], ["text/plain", "A plain start"], ["image/png", small_png().split(",")[1]]])
    t.pg.wait_for_timeout(300)
    h = sec("felt-pulse")
    line("Word: the text wins over its picture; bold, italics, link and list stay", "<b>bold</b>" in h and "<i>slanted</i>" in h and 'href="https://example.com/x"' in h and re.search(r"<ul><li>first point</li><li>second point</li></ul>", h), h)
    line("Word: none of its letters or colours, no bullet typed twice, no picture address", "style=" not in h and "Calibri" not in h and "·" not in h and "<img" not in h)
    line("Word: the picture that stayed out is said", "stayed out" in t.pg.inner_text("#whisperToast"), t.pg.inner_text("#whisperToast"))
    fresh("felt-pulse")
    t.ev(PASTE, [["text/html", GOOGLE], ["text/plain", "Google says loud and slow"]])
    t.pg.wait_for_timeout(300)
    h = sec("felt-pulse")
    line("Google Docs: only what was bold is bold, lists are lists", h.count("<b>") == 1 and "<b>loud</b>" in h and "<i> and slow</i>" in h and "<ul><li>one</li><li>two</li></ul>" in h, h)
    line("pasting fetches nothing and runs nothing", not seen and not t.ev("window.__p"), seen)
    st = t.ev("(() => { const e = writingSurface.querySelector('b'), c = getComputedStyle(e.parentElement); return [c.color, c.fontFamily === getComputedStyle(writingSurface).fontFamily]; })()")
    line("pasted words wear the page's letters and colour", st[0] != "rgb(0, 0, 0)" and st[1], st)
    fresh("felt-pulse", "<div>before after</div>")
    t.ev("() => { const n = writingSurface.firstChild.firstChild, r = document.createRange(); r.setStart(n, 7); r.collapse(true); const s = getSelection(); s.removeAllRanges(); s.addRange(r); }")
    t.ev(PASTE, [["text/plain", "one\r\n\r\ntwo\r\nthree"]])
    t.pg.wait_for_timeout(200)
    line("plain lines pasted mid-line split it, each on its own", re.sub(r"</div>", "|", re.sub(r"<div>", "", sec("felt-pulse"))) == "before |one|<br>|two|three|after|", sec("felt-pulse"))
    t.press("#btnUndo")
    line("a paste is one step back", "before after" in sec("felt-pulse") and "two" not in sec("felt-pulse"), sec("felt-pulse"))
    fresh("felt-pulse", "<div>say </div>")
    t.ev(PASTE, [["text/plain", "a word <b>& that"]])
    t.pg.keyboard.type("!")
    t.pg.wait_for_timeout(150)
    line("one line goes into the line he is in, signs and all", "say a word &lt;b&gt;&amp; that!" in sec("felt-pulse").replace("&nbsp;", " "), sec("felt-pulse"))
    fresh("felt-pulse")
    t.ev(PASTE, [["image/png", small_png().split(",")[1]]])
    t.pg.wait_for_timeout(600)
    line("a picture alone still comes in as a picture", MARK.search(sec("felt-pulse")) and t.pg.locator("#writingSurface img").count() == 1)
    own = ('<div>kept <mark class="hl hl-2">lit up</mark> <span class="lit lit-1">bright</span> <span class="cue-chip" contenteditable="false">[0:23 “a line”]</span></div>' + fig(small_png((9, 9, 200)), "mine", "md").replace("<figure ", '<figure data-design="left" ') + '<hr class="brk brk-seam"><div class="centred">middle</div>')
    fresh("guardian-hei")
    t.ev(PASTE, [["text/html", own], ["text/plain", "kept"]])
    t.pg.wait_for_timeout(400)
    h = sec("guardian-hei")
    line("his own edits come along when he moves them: highlight, light, quote, picture and its design, break, centred", all(x in h for x in ('class="hl hl-2"', 'class="lit lit-1"', 'class="cue-chip"', 'data-design="left"', 'data-size="md"', "brk-seam", 'class="centred"')) and MARK.search(h), h[:600])
    # a picture that can't be read
    size = lambda: t.ev(f"localStorage.getItem('{KEY}').length")
    fresh("glitches-trope", "<div>text</div>")
    n0 = size()
    t.ev("document.getElementById('btnAddMedia').click()")
    t.pg.set_input_files("#mediaFileInput", {"name": "broken.jpg", "mimeType": "image/jpeg", "buffer": os.urandom(700_000)})
    t.press("#btnInsertMedia")
    t.pg.wait_for_timeout(700)
    line("a broken picture is named and nothing of it is kept", "can't be read" in t.pg.inner_text("#whisperToast") and size() - n0 < 50 and "<img" not in sec("glitches-trope"), t.pg.inner_text("#whisperToast"))
    t.pg.set_input_files("#mediaFileInput", {"name": "fine.gif", "mimeType": "image/gif", "buffer": base64.b64decode(gif(60_000).split(",")[1])})
    t.press("#btnInsertMedia")
    t.pg.wait_for_timeout(900)
    line("a good one goes in from the same window, a GIF whole", "image/gif" in t.ev("withPictures(getActiveDoc().sections['glitches-trope'])") and not t.pg.locator("#mediaModal.is-open").count())
    # files dropped
    drop = """([where, name, type]) => { const d = new DataTransfer(); d.items.add(new File(['x'], name, { type })); const e = new DragEvent('drop', { dataTransfer: d, bubbles: true, cancelable: true });
      if (!e.dataTransfer || !e.dataTransfer.files.length) Object.defineProperty(e, 'dataTransfer', { value: d }); document.querySelector(where).dispatchEvent(e); return [e.defaultPrevented, document.getElementById('whisperToast').textContent]; }"""
    got = [t.ev(drop, [w, n, y]) for w in ("#writingSurface", ".hud-top-left") for n, y in (("notes.txt", "text/plain"), ("essay.docx", "application/msword"))]
    line("a text or Word file dropped anywhere is caught, with a word", all(g[0] and "paste its text" in g[1] for g in got), got[0])
    # the cover
    t.ev("selectSection('cover-main')")
    t.pg.locator("#coverOpeningQuote").click()
    t.pg.keyboard.press("Control+A")
    t.pg.keyboard.type("line one")
    t.pg.keyboard.press("Enter")
    t.pg.keyboard.type("line two")
    t.pg.wait_for_timeout(100)
    sub = t.kept()["docs"]["essay-22hrs"]["subtitle"]
    line("cover text: kept while he types, with its lines", sub == "line one\nline two", repr(sub))
    t.pg.reload()
    t.settle()
    shown = t.pg.inner_text("#coverOpeningQuote")
    t.ev("setViewMode('full')")
    line("cover text: and after a reload, on the cover, in the full essay and in the exports", "line one\nline two" in shown and "line one<br>line two" in t.ev("fullEssayView.innerHTML") and "line one<br>line two" in t.ev("buildHolographicExportDocument(getActiveDoc(), false)"))
    t.ev("setViewMode('single')")
    # bold leaking
    fresh("pushpull-gamble")
    t.press("#btnBold")
    t.pg.keyboard.type("loud")
    t.ev("selectSection('pushpull-tether')")
    t.ev("() => { surfaceEl().focus(); }")
    t.pg.keyboard.type("plain words")
    t.pg.wait_for_timeout(150)
    h = sec("pushpull-tether")
    line("bold switched on in one chapter doesn't reach the next", "plain words" in h and not re.search(r"<b>|<strong|font-weight", h) and re.search(r"<b>|<strong", sec("pushpull-gamble")), [sec("pushpull-gamble"), h])
    words_ = t.ev("document.documentElement.innerHTML")
    line("no old jargon speaks any more", not re.search(r"Font armed|Echo Signal|click Q|projected at cursor|Chamber Echoes|awaiting projection", words_))
    line("writing: zero page errors", not t.errs, t.errs)
    ctx.close()


# ---------- 5. the app explains itself ----------
def explains_part(b, url):
    ctx = b.new_context(**PC)
    t = Tab(ctx, url, stranger=True)
    d = t.ev("Object.values(vault.docs)")
    line("a stranger starts on a clean first piece, nobody's name on it", len(d) == 1 and d[0]["title"] == "Untitled" and not d[0]["author"] and not d[0]["handle"] and "22hrs" not in t.pg.inner_text("body") and "Nate" not in t.pg.inner_text("body"))
    t.pg.screenshot(path=OUT + "/stranger_pc.png")
    line("an empty art box is quiet, not the browser's broken picture", t.ev("getComputedStyle(surfaceArt).content").startswith("url") and not t.ev("surfaceArt.hasAttribute('src')"))
    md = lambda: t.ev("() => new Promise(r => { const o = downloadBlob; window.downloadBlob = downloadBlob = (n, c) => { downloadBlob = o; r(c); }; exportActiveDoc('md'); })")
    html = lambda: t.ev("buildHolographicExportDocument(getActiveDoc(), false)")
    line("an essay with no name on it exports without one", "Authored" not in md() and "Authored" not in html() and "IZ.NENAD" not in html())
    t.pg.locator("#coverAuthor").click()
    t.pg.keyboard.type("Ana")
    t.pg.locator("#coverHandle").click()
    t.pg.keyboard.type("@ana")
    line("a name and a handle are his to write on the cover, kept as he types", [t.kept()["docs"][d[0]["id"]][k] for k in ("author", "handle")] == ["Ana", "@ana"])
    line("and the exports wear them", "**Authored by:** Ana (@ana)" in md() and "Authored by: Ana" in html())
    t.ev("document.getElementById('btnNewDoc').click()")
    t.pg.fill("#newDocTitle", "Second")
    t.press("#btnConfirmNewDoc")
    line("the next piece carries the same name", t.ev("[getActiveDoc().title, getActiveDoc().author]") == ["Second", "Ana"])
    ctx.close()
    # his devices never lose 22hrs
    full = snap(essay("doc-1", "Other", One="x"))["vault"]
    for name, make in (("written", True), ("empty", False), ("never had it", None)):
        ctx = b.new_context(**PC)
        z = Tab(ctx, url, stranger=make is None)
        if make is None:
            z.pg.goto(url + "readme.md")
            z.ev("([k, v]) => localStorage.setItem(k, v)", [KEY, json.dumps(full)])
        elif make:
            z.write("intro-main", "his words")
        z.pg.goto(url)
        z.stranger = True
        z.settle()
        docs = z.kept()["docs"]
        e = docs.get("essay-22hrs")
        ok = (e and e["author"] == "Nate" and e["handle"] == "@IZ.NENAD.AN" and ("his words" in e["sections"]["intro-main"]) == make) if make is not None else (e is None and list(docs) == ["doc-1"])
        line(f"a studio with 22hrs {name}: exactly as it was", ok, {i: d["title"] for i, d in docs.items()})
        ctx.close()
    # a stranger's untouched page makes way for a snapshot
    ctx = b.new_context(**PC)
    t = Tab(ctx, url, stranger=True)
    t.load(snap(essay("doc-7", "Comes in", One="words here")))
    t.press("#btnLoadMerge", True)
    line("a snapshot on a new device: its essays, and no empty Untitled beside them", [d["title"] for d in t.kept()["docs"].values()] == ["Comes in"])
    # the window
    t.press("#btnOpenGuide")
    v = t.ev("DB.meta.version")
    line("guide: opens on how it works, with the build's own version", v in t.pg.inner_text("#guideVersion") and t.pg.locator("#paneHow").is_visible())
    t.press('.g-bar [data-g="lit lit-1"]')
    t.press("#gLyric")
    line("guide: it shows, and can be tried", t.pg.get_attribute("#gSample", "class") == "lit lit-1" and t.pg.locator("#gQuote .cue-chip").count() == 1)
    t.press('[data-pane="new"]')
    line("what's new: this version first, then the ones before", t.ev("[...document.querySelectorAll('#paneNew h3')].map(h => h.firstChild.textContent)")[0] == v and t.pg.locator("#paneNew .g-note").count() >= 4)
    t.press('[data-pane="write"]')
    line("write to me: the address and the maker are there", "innate.app.builds@gmail.com" in t.pg.inner_text("#paneWrite") and "InNate Corporus" in t.pg.inner_text("#paneWrite"))
    t.pg.fill("#feedbackText", "it broke & I'd like a “thing”")
    href = t.ev("() => { const a = document.getElementById('btnFeedbackMail'); a.addEventListener('click', (e) => e.preventDefault()); a.click(); return a.href; }")
    from urllib.parse import unquote
    line("write to me: the mail carries the message, the version and the browser, nothing else", href.startswith("mailto:innate.app.builds@gmail.com?subject=TranscriptuS%20" + v) and "it broke & I'd like a “thing”\n\nTranscriptuS " + v in unquote(href), unquote(href))
    t.press("#btnCloseGuide")
    t.press("#btnOpenStudio")
    t.press("#btnStudioNew")
    line("Studio: a press on the version opens what's new", t.pg.locator("#paneNew").is_visible() and not t.pg.locator("#studioModal.is-open").count())
    t.press("#btnCloseGuide")
    # the keyboard alone
    if not TAG[0]:
        bad = {}
        for op, m in (("btnOpenStudio", "studioModal"), ("btnOpenExport", "exportModal"), ("btnSwitchPiece", "switchPieceModal"), ("btnOpenGuide", "guideModal"), ("btnSnapStatus", "snapModal")):
            t.pg.focus("#" + op)
            t.pg.keyboard.press("Enter")
            t.pg.wait_for_timeout(200)
            inside = []
            for _ in range(25):
                t.pg.keyboard.press("Tab")
                inside.append(t.ev("m => document.getElementById(m).contains(document.activeElement) || document.activeElement === document.body", m))
            t.pg.keyboard.press("Escape")
            t.pg.wait_for_timeout(120)
            back = t.ev("document.activeElement.id")
            if not all(inside) or back != op:
                bad[m] = [inside.count(False), back]
        line("keyboard: a window holds the focus, and gives it back where it was", not bad, bad)
        t.ev("document.getElementById('btnSnapStatus').click()")
        t.pg.wait_for_timeout(200)
        t.ev("snapFileInput.focus()")
        line("keyboard: Load snapshot can be reached", t.ev("document.activeElement === snapFileInput"))
        t.pg.keyboard.press("Escape")
    line("explains: zero page errors", not t.errs, t.errs)
    ctx.close()

# ---------- the cold review, 23 Dec: every finding with its own line ----------
""" stores that fail (throw) or hang (never answer), by name, switched on in sessionStorage """
MOODS = """(() => { const o = IDBFactory.prototype.open; IDBFactory.prototype.open = function (name, v) { const m = JSON.parse(sessionStorage.moods || '{}'), mood = m[name] || m['*'];
  if (mood === 'fail') throw new DOMException('no', 'UnknownError'); if (mood === 'hang') return {}; return v ? o.call(this, name, v) : o.call(this, name); }; })()"""


def review_part(b, url):
    moods = lambda t, **m: t.ev("m => { sessionStorage.moods = JSON.stringify(m); PICS.open = null; liveOpen = null; }", {k.replace("ALL", "*"): v for k, v in m.items()})
    pic = small_png((3, 120, 90))

    def studio(kind=PC):
        ctx = b.new_context(**kind)
        ctx.add_init_script(MOODS)
        t = Tab(ctx, url)
        t.write("intro-main", "words with a picture ")
        t.ev("p => insertMediaIntoActiveChamber(p, 'the one', 'full')", pic)
        t.pg.wait_for_timeout(600)
        return ctx, t
    # 1 and 5: a copy without its pictures never stands for the whole
    ctx, t = studio()
    moods(t, transcriptus_pictures="fail")
    t.ev("snapTx('readwrite', (r, x) => { r.clear(); x.clear(); }).then(() => { localStorage.removeItem('transcriptus_last_hourly'); })")
    t.pg.reload()
    t.settle()
    t.pg.wait_for_timeout(500)
    says = t.pg.inner_text("#saveProblem") if t.pg.locator("#saveProblem").count() else ""
    line("review 5: a picture that can't be read is named, with the way back", '"the one" in Introduction' in says and "brings it back" in says, says)
    t.ev("autoSnapshot('in the dark')")
    first = t.ev("shelfList().then(l => l.map(e => [e.note, e.marks.length]))")
    line("review 1: a snapshot that couldn't take a picture along knows it", first and first[0][1] == 1, first)
    t.ev("takeSnapshot = takeSnapshot")
    text = take(t)
    t.pg.wait_for_timeout(300)
    line("review 1: Take snapshot says what is not in the file", "can't read" in t.pg.inner_text("#whisperToast") and MARK.search(text), t.pg.inner_text("#whisperToast"))
    moods(t)
    t.pg.reload()
    t.settle()
    line("review 5: the line goes when the store answers again", not t.pg.locator("#saveProblem").count() and shows(t, "#writingSurface img")[0:0] == [])
    t.ev("autoSnapshot('in the light')")
    now = t.ev("shelfList().then(async l => [l.length, l[0].note, (await shelfText(l[0].id)).includes('data:image'), l[0].marks.length])")
    line("review 1: the next one is taken anew, whole", now[1] == "in the light" and now[2] and now[3] == 0, now)
    t.ev("snapTx('readwrite', (r, x) => { const q = r.openCursor(); q.onsuccess = () => { const c = q.result; if (!c) return; if (c.value.note === 'in the light') { x.delete(c.value.id); c.delete(); } c.continue(); }; })")
    t.ev("getActiveDoc().sections['intro-main'] = 'gone'; saveVault(); liveTx('readwrite', s => s.clear())")
    age = "picTx('readwrite', (p, l) => { const q = l.openCursor(); q.onsuccess = () => { const c = q.result; if (c) { c.update(Date.now() - 3 * 86400000); c.continue(); } }; return q; })"
    for _ in range(2):
        t.ev("sweepPictures()")
        t.ev(age)
        t.ev("liveTx('readwrite', s => s.clear())")
    line("review 1: the sweep keeps what a copy on the shelf still needs", len(t.ev("picTx('readonly', p => p.getAllKeys())")) == 1)
    with t.pg.expect_navigation():
        t.ev("shelfList().then(l => rollBack(l.find(e => e.marks.length)))")
    t.settle()
    t.ev("selectSection('intro-main')")
    line("review 6: rolling back to a copy without its picture fills it from this device", [x for _, x in shows(t)] == [pic])
    ctx.close()
    # 3: the sweep against another tab putting the picture back
    ctx, t = studio()
    t.ev("getActiveDoc().sections['felt-pulse'] = getActiveDoc().sections['intro-main']; getActiveDoc().sections['intro-main'] = 'x'; const keep = getActiveDoc().sections['felt-pulse']; window.__keep = keep; getActiveDoc().sections['felt-pulse'] = ''; saveVault(); liveTx('readwrite', s => s.clear())")
    t.ev("snapTx('readwrite', (r, x) => { r.clear(); x.clear(); })")
    t.ev("sweepPictures()")
    t.ev(age)
    t.ev("liveTx('readwrite', s => s.clear())")
    t.ev("async () => { const s = sweepPictures(); getActiveDoc().sections['felt-pulse'] = window.__keep; saveVault(); await s; await PICS.line; }")
    t.pg.wait_for_timeout(500)
    line("review 3: a picture put back while a sweep runs is in the store", len(t.ev("picTx('readonly', p => p.getAllKeys())")) == 1 and t.ev("[...marksIn(vault.docs)].every(m => PICS.safe.has(m))"))
    ctx.close()
    # 2: stores that never answer
    ctx, t = studio()
    moods(t, ALL="hang")
    t.pg.reload()
    t.settle()
    t.pg.wait_for_timeout(300)
    line("review 2: with every store silent the studio opens and keeps words", t.ev("typeof getActiveDoc() === 'object'") and t.ev("(selectSection('felt-pulse'), surfaceEl().focus(), true)") and (t.pg.keyboard.type("still here") or True) and "still here" in json.dumps(t.kept()))
    t.ev("() => { navigator.canShare = undefined; }")
    with t.pg.expect_download(timeout=60000) as d:
        t.ev("() => { takeSnapshot(); }")
    line("review 2: Take snapshot still gives the file", "still here" in open(d.value.path(), encoding="utf-8").read())
    t.pg.wait_for_timeout(300)
    t.yes = False
    t.ev("() => { window.__done = 0; autoSnapshot('x').then(r => { window.__done = r ? 'yes' : 'no'; }); }")
    for _ in range(60):
        if t.ev("window.__done"):
            break
        t.pg.wait_for_timeout(500)
    line("review 2: a copy that can't be kept says no instead of nothing", t.ev("window.__done") == "no" and not t.ev("KEEP.busy"))
    t.yes = True
    t.ev("p => { selectSection('felt-exposure'); insertMediaIntoActiveChamber(p, 'silent', 'full'); }", small_png((200, 9, 9), 61))
    t.pg.wait_for_timeout(300)
    line("review 2: a picture the big store doesn't answer for stays in the small one", "data:image" in t.ev(f"localStorage.getItem('{KEY}')"))
    ctx.close()
    ctx, t = studio()
    t.ev("selectSection('felt-pulse')")
    t.pg.locator("#writingSurface").click()
    t.pg.keyboard.type("typed late")
    t.pg.wait_for_timeout(1500)
    old = t.kept()
    old["docs"]["essay-22hrs"]["sections"]["felt-pulse"] = ""
    old["seen"], old["rev"] = {}, "x.0"
    moods(t, transcriptus_pictures="hang")
    t.ev("([k, v]) => { KEEP.hold = true; localStorage.setItem(k, v); }", [KEY, json.dumps(old)])
    t.pg.reload()
    t.settle()
    t.pg.wait_for_timeout(600)
    line("review 2: words from a crash come back whatever the pictures' store does", "typed late" in json.dumps(t.kept()))
    ctx.close()
    # 4: an unreadable studio, its pictures out of reach
    ctx, t = studio()
    mark = t.ev("[...marksIn(vault.docs)][0]")
    moods(t, transcriptus_pictures="fail")
    t.ev("([k, m]) => { KEEP.hold = true; localStorage.setItem(k, '{broken ' + m); }", [KEY, mark])
    t.pg.reload()
    t.settle()
    t.pg.wait_for_timeout(400)
    e = t.ev("shelfList().then(l => l.find(e => e.unread))")
    line("review 4: the copy of an unreadable studio remembers which pictures it still needs", e and e["marks"] == [mark], e and e["marks"])
    ctx.close()
    # 7, 8, 9, 10
    ctx, t = studio()
    t.ev("getActiveDoc().title = 'My Title'; saveVault(); selectSection('cover-main')")
    t.pg.locator("#coverMainTitle").click()
    t.pg.keyboard.press("End")
    for _ in range(12):
        t.pg.keyboard.press("Backspace")
    t.pg.keyboard.press("Escape")
    line("review 7: a title backspaced to nothing goes back to what it was", t.ev("getActiveDoc().title") == "My Title" and t.pg.inner_text("#coverMainTitle") == "My Title", t.ev("getActiveDoc().title"))
    t.ev("() => { const o = compressImageFile; compressImageFile = async (...a) => { const r = await o(...a); await new Promise(r => setTimeout(r, 700)); return r; }; }")
    z = Tab(ctx, url)
    t.pg.set_input_files("#coverArtFileInput", {"name": "art.png", "mimeType": "image/png", "buffer": base64.b64decode(small_png((90, 10, 160)).split(",")[1])})
    z.write("felt-exposure", "from the other tab")
    t.pg.wait_for_timeout(1600)
    k = t.kept()["docs"]["essay-22hrs"]
    line("review 8: new cover art stays though another tab saved meanwhile", bool(k.get("coverArt")) and "from the other tab" in json.dumps(k))
    z.press("#btnToggleLyrics")
    z.press("#btnEditLyrics")
    line("review 10: the form says what it is, and Edit isn't offered twice", z.pg.inner_text("#lyricsHeadLabel") == "The song" and not z.pg.locator("#btnEditLyrics").is_visible())
    t.press("#btnToggleLyrics")
    t.press("#btnClearSheet")
    t.pg.wait_for_timeout(500)
    z.pg.fill("#songArtistInput", "Somebody")
    z.press("#btnLyricsSave")
    t.pg.wait_for_timeout(400)
    g = t.kept()["docs"]["essay-22hrs"]["song"]
    line("review 9: a sheet cleared in one tab doesn't come back from a form open in the other", g["lyrics"] == [] and g.get("artist") == "Somebody" and t.pg.locator(".lyric-row").count() == 0, [len(g["lyrics"]), g.get("artist")])
    z.press("#btnEditLyrics")
    z.pg.fill("#lyricsEditText", "one line\ntwo lines")
    z.pg.locator("#lyricsEditText").focus()
    z.pg.keyboard.press("Escape")
    z.pg.wait_for_timeout(300)
    line("review 10: Esc keeps the lyrics he typed", [x["line"] for x in z.kept()["docs"]["essay-22hrs"]["song"]["lyrics"]] == ["one line", "two lines"])
    t.pg.wait_for_timeout(300)
    line("review 9: and the other tab's open sheet shows them", t.pg.locator(".lyric-row").count() == 2)
    z.pg.close()
    ctx.close()
    # 11, 12, 13, 18, 19 and the lines of a paste
    ctx, t = studio()
    t.ev("(selectSection('felt-pulse'), surfaceEl().focus())")
    t.ev(PASTE, [["text/html", '<p>a</p><hr class="brk modal-backdrop is-open"><p>b</p>'], ["text/plain", "a"]])
    f = essay("doc-e", "Dressed up", One='<div class="modal-backdrop is-open" id="x">over everything</div><div class="centred evil">fine</div>')
    t.load(snap(f))
    t.press("#btnLoadMerge", True)
    h = t.kept()["docs"]
    line("review 11: writing can't dress up as a window, pasted or from a file", "modal-backdrop" not in json.dumps(h) and 'class=\\"centred\\"' in json.dumps(h["doc-e"]))
    t.ev("vault.docs['doc-e'].sections['doc-e-One'] = '<div class=\"modal-backdrop is-open\">old</div>'; saveVault()")
    t.pg.reload()
    t.settle()
    t.ev("vault.activeDocId = 'doc-e'; selectSection('doc-e-One'); insertCueChip('0:01', 'x')")
    t.ev("document.getElementById('btnOpenStudio').click()")
    t.pg.wait_for_timeout(150)
    line("review 11: and one already in there breaks nothing", t.pg.locator("#studioModal.is-open").count() == 1 and not t.errs, t.errs)
    t.ev("document.getElementById('btnOpenSkin').click()")
    t.pg.wait_for_timeout(150)
    t.pg.keyboard.press("Escape")
    t.pg.wait_for_timeout(150)
    a = t.ev("[...document.querySelectorAll('body > .modal-backdrop.is-open')].map(m => m.id)")
    t.pg.keyboard.press("Escape")
    t.pg.wait_for_timeout(150)
    line("review 12: Esc closes the window on top, then the one under it", a == ["studioModal"] and not t.ev("[...document.querySelectorAll('body > .modal-backdrop.is-open')].length") and not t.ev("[...document.body.children].some(e => e.inert)"), a)
    t.ev("vault.activeDocId = 'essay-22hrs'; selectSection('glitches-trope'); document.getElementById('btnAddMedia').click()")
    t.pg.set_input_files("#mediaFileInput", {"name": "big.gif", "mimeType": "image/gif", "buffer": base64.b64decode(gif(2_000_000).split(",")[1])})
    t.ev("() => { btnInsertMedia.click(); btnInsertMedia.click(); }")
    t.pg.wait_for_timeout(1800)
    line("review 13: pressed twice, the picture goes in once", t.pg.locator("#writingSurface figure").count() == 1)

    def pasted(html, sel, *items):
        t.ev("h => { getActiveDoc().sections['felt-exposure'] = h; saveVault(); selectSection('felt-exposure'); surfaceEl().focus(); placeCaretAtEnd(surfaceEl()); }", html)
        if sel:
            t.ev("""([a, i, b, j]) => { const T = e => { const w = document.createTreeWalker(e, 4); return w.nextNode(); }; const L = [...writingSurface.querySelectorAll('div, li')], r = document.createRange();
              r.setStart(T(L[a]), i); r.setEnd(T(L[b]), j); const s = getSelection(); s.removeAllRanges(); s.addRange(r); }""", sel)
        t.ev(PASTE, [list(i) for i in items])
        t.pg.wait_for_timeout(80)
        return t.ev("getActiveDoc().sections['felt-exposure']")
    h = pasted("", None, ("text/html", '<div style="white-space:pre-wrap">l1\nl2\nl3</div>'), ("text/plain", "l1"))
    line("review 14: lines kept by a page's own layout stay lines", h == "<div>l1</div><div>l2</div><div>l3</div>", h)
    h = pasted("", None, ("text/plain", "a\n  b\n\nc\n"))
    line("review 15: a poem keeps its empty lines and its indents", h == "<div>a</div><div>&nbsp;&nbsp;b</div><div><br></div><div>c</div>", h)
    h = pasted("<div>oneTWO</div>", [0, 3, 0, 3], ("text/plain", "hello "))
    line("review 16: a space at the end of what is pasted holds", h == "<div>onehello TWO</div>", h)
    three = "<div>first</div><div>mid</div><div>third</div>"
    h = [pasted(three, [0, 2, 2, 2], ("text/plain", "ONE")), pasted("<ul><li>first</li><li>x</li><li>third</li></ul>", [0, 2, 2, 2], ("text/plain", "ONE"))]
    line("review 17: pasted over several lines, what is left of them joins", h == ["<div>fiONEird</div>", "<ul><li>fiONEird</li></ul>"], h)
    h = pasted("", None, ("text/html", "<div>x <u>under</u> y</div>"), ("text/plain", "x"))
    line("review 18: underline stays", "<u>under</u>" in h, h)
    for w, hh in ((874, 402), (1000, 800), (1904, 901), (402, 874)):
        t.pg.set_viewport_size({"width": w, "height": hh})
        t.ev("() => { showSaveProblem(null); showSaveProblem('full'); }")
        t.pg.wait_for_timeout(150)
        q = t.ev("(() => { const p = saveProblem.getBoundingClientRect(), b = saveProblem.querySelector('button').getBoundingClientRect(); return [p.left, b.right, p.right, innerWidth]; })()")
        line(f"review 19: the not-saved line and its button are inside a {w} wide window", q[0] >= 0 and q[1] <= q[3] and q[2] <= q[3], q)
    line("review: zero page errors", not t.errs, t.errs)
    ctx.close()


PICTURES = (heavy_file, his_file, moving_over, refused, living_with)
# what a message stands on that could be pressed: seen at the middle of the overlap, so covered things don't count
UNDER = """() => { const m = whisperToast.getBoundingClientRect(); return !whisperToast.classList.contains('is-shown') ? ['no message'] : [...document.querySelectorAll('button, input, textarea, select, a')].filter(e => {
  const r = e.getBoundingClientRect(); if (!r.width || !(r.left < m.right && r.right > m.left && r.top < m.bottom && r.bottom > m.top)) return false;
  const h = document.elementFromPoint((Math.max(r.left, m.left) + Math.min(r.right, m.right)) / 2, (Math.max(r.top, m.top) + Math.min(r.bottom, m.bottom)) / 2);
  return h && (h === e || e.contains(h)); }).map(e => e.id || e.textContent.trim().slice(0, 30)).concat(m.left < 0 || m.right > innerWidth || m.top < 0 || m.bottom > innerHeight ? ['off the screen'] : []); }"""


def message_part(b, url):
    """a2.3b: a message never covers what he could press"""
    for name, size in (("phone", (402, 874)), ("PC", (1904, 901)), ("PC, small window", (1729, 927))):
        t = Tab(b.new_context(**(PHONE if name == "phone" else dict(viewport=dict(width=size[0], height=size[1])))), url)
        t.ev("() => { vault.activeDocId = 'essay-22hrs'; vault.viewMode = 'single'; selectSection('intro-main'); surfaceEl().innerHTML = '<div>words to select in this line</div>'; }")
        select(t, 0, 0, 5)
        t.pg.wait_for_timeout(250)
        t.ev("whisper('Copied to the clipboard just now')")
        t.pg.wait_for_timeout(400)
        bad = t.ev(UNDER)
        line(f"message, {name}: stands clear of the word bar", t.ev("floatBar.classList.contains('is-open')") and not bad, bad)
        t.ev("getSelection().removeAllRanges()")
        t.ev("btnToggleLyrics.click()")
        t.pg.wait_for_timeout(200)
        for what, press, says in (("cleared", "btnClearSheet.click()", "empty"), ("back", "document.querySelector('#lyricsContainer .holo-mini-btn').click()", "is back")):
            t.ev(press)
            t.pg.wait_for_timeout(450)
            bad = t.ev(UNDER)
            line(f"message, {name}: the sheet {what} says so, over no button", says in t.pg.inner_text("#whisperToast") and not bad, bad)
        t.pg.wait_for_timeout(2400)
        line(f"message, {name}: the sheet's own line comes back after it", t.ev("getComputedStyle(lyricsHeadLabel).visibility") == "visible")
        t.ev("btnCloseLyrics.click()")
        for opener in ("btnOpenStudio", "btnOpenGuide", "btnOpenExport", "btnAddMedia", "btnOpenSnapshots", "btnOpenUnsaid", "btnSwitchPiece", "btnNewDoc"):
            t.ev("i => document.getElementById(i).click()", opener)
            t.pg.wait_for_timeout(150)
            t.ev("whisper('Copied to the clipboard just now')")
            t.pg.wait_for_timeout(350)
            bad = t.ev(UNDER)
            line(f"message, {name}: over nothing he could press, {opener}", not bad, bad)
            t.ev("document.querySelectorAll('.modal-backdrop.is-open').forEach(e => e.classList.remove('is-open'))")
        line(f"message, {name}: no page error", not t.errs, t.errs)
        t.ctx.close() if hasattr(t, "ctx") else t.pg.context.close()


PARTS = (song_part, phone_part, pc_part, writing_part, explains_part, review_part, message_part)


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
            todo = [f for f in PARTS if (not only or f.__name__ in only) and not (tag and f is pc_part)]
            if todo:
                b = engine.launch(**how)
                for f in todo:
                    f(b, url)
                b.close()
    bad = [r for r in R if r["result"] == "FAIL"]
    print(f"\n{len(R) - len(bad)} PASS / {len(bad)} FAIL")
    if not only and not os.environ.get("TS_FILE"):
        json.dump(R, open(os.path.join(ROOT, "tools", "check_results_a23.json"), "w"), ensure_ascii=False, indent=1)
    return len(bad)


if __name__ == "__main__":
    sys.exit(1 if main() else 0)

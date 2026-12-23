"""a2.2 checks: keeping the writing (the vault, loading, two tabs, crash, full and blocked storage, undo).
Run from the repo root:  python3 tools/check_a22.py
Every line proves what is really kept, read back from the browser's own storage."""
import contextlib, functools, http.server, json, os, re, shutil, signal, subprocess, sys, tempfile, threading, time
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from serve_here import START_22

ROOT = os.environ.get("TS_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KEY = "nate_writing_studio_vault_v1"
OUT = "/tmp/a22shots"
os.makedirs(OUT, exist_ok=True)
R = []


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
    s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{s.server_address[1]}/"


def line(name, ok, note=""):
    R.append({"check": name, "result": "PASS" if ok else "FAIL", "note": str(note)[:300]})
    print(("PASS " if ok else "FAIL ") + name + (f"  - {str(note)[:300]}" if note != "" else ""), flush=True)


class Tab:
    """one open studio: its questions are answered yes unless told otherwise"""

    def __init__(self, ctx, url, home=False, stranger=False):
        self.pg = ctx.new_page()
        self.stranger = stranger
        self.asked, self.yes, self.errs = [], True, []
        self.pg.on("dialog", self.answer)
        self.pg.on("pageerror", lambda e: self.errs.append(str(e)[:200]))
        self.pg.goto(url)
        self.settle(home)

    def answer(self, d):
        self.asked.append((d.type, d.message))
        d.accept() if self.yes else d.dismiss()

    def settle(self, home=False):
        self.pg.wait_for_function("typeof KEEP !== 'undefined' && window.TSHome")
        self.pg.wait_for_timeout(500)
        if not self.stranger and self.pg.evaluate(START_22):
            self.pg.wait_for_timeout(100)
            self.pg.reload()
            self.pg.wait_for_function("typeof KEEP !== 'undefined' && window.TSHome")
            self.pg.wait_for_timeout(500)
        if not home:
            self.pg.evaluate("TSHome.hide(true)")
            self.pg.wait_for_timeout(80)

    def ev(self, js, arg=None):
        return self.pg.evaluate(js, arg)

    def write(self, chapter, text):
        self.ev("id => selectSection(id)", chapter)
        self.pg.locator("#writingSurface").click()
        self.pg.keyboard.press("Control+End")
        self.pg.keyboard.type(text)

    def kept(self):
        return json.loads(self.ev(f"localStorage.getItem('{KEY}')") or "null")

    def shelf(self):
        return self.ev("shelfList().then(l => l.map(e => ({ note: e.note, words: e.words, auto: !!e.auto, unread: !!e.unread, list: e.list || null, bytes: e.bytes })))")

    def load(self, data, name="file.json"):
        self.pg.set_input_files("#snapFileInput", {"name": name, "mimeType": "application/json", "buffer": (data if isinstance(data, str) else json.dumps(data)).encode()})
        self.pg.wait_for_timeout(300)

    def press(self, sel, reloads=False):
        if reloads:
            with self.pg.expect_navigation():
                self.pg.locator(sel).click()
            self.pg.wait_for_function("typeof KEEP !== 'undefined' && window.TSHome")
            self.pg.wait_for_timeout(500)
        else:
            self.pg.locator(sel).click()
            self.pg.wait_for_timeout(200)


def words(n, w="word"):
    return " ".join([w] * n)


def essay(id_, title, **chapters):
    subs = [{"id": f"{id_}-{k}", "title": k, "isRoot": True} for k in chapters]
    return {"id": id_, "title": title, "reelUrl": "", "song": {"title": "", "len": 0, "lyrics": []}, "subtitle": "",
            "chapters": [{"id": "cover", "num": "0", "title": "Cover & Title", "subs": [{"id": "cover-main", "title": "Cover & Title", "isRoot": True, "isCover": True}]}] +
                        [{"id": "ch-" + s["id"], "num": str(i + 1), "title": s["title"], "subs": [s]} for i, s in enumerate(subs)],
            "sections": {"cover-main": "", **{f"{id_}-{k}": v for k, v in chapters.items()}}, "scratchpads": {}}


def snap(*docs, **more):
    return {"kind": "TranscriptuS snapshot", "format": 1, "takenAt": "2026-12-06T00:17:00.000Z", "skins": {},
            "vault": {"activeDocId": docs[0]["id"], "activeSectionId": "cover-main", "docs": {d["id"]: d for d in docs}, "fixA18": True, "fixA19": True, **more}}


def bare_22(t):
    return t.ev("JSON.parse(JSON.stringify(Object.assign(buildInitialEssayDoc(), {})))")


# ---------- his own case: an empty 22hrs must never go over a full one ----------
def loading(ctx, url):
    t = Tab(ctx, url)
    t.write("intro-main", words(150, "mine"))
    bare = bare_22(t)
    new = essay("doc-1", "Gravituum", One="<div>" + words(80) + "</div>")
    t.load(snap(new, bare), "TranscriptuS_2026-12-06_0117.json")
    rows = t.pg.inner_text("#loadRows")
    line("load: the window opens and says what would change, with the words on both sides", t.pg.locator("#loadModal.is-open").count() == 1 and "empty in the file, yours stays" in rows and "here 150" in rows, rows.replace("\n", " | "))
    line("load: it names what Replace all would remove", "Shrouded Guardian\": Introduction" in t.pg.inner_text("#loadLoses"), t.pg.inner_text("#loadLoses"))
    t.pg.screenshot(path=OUT + "/load_pc.png")
    line("load: nothing is changed before he presses", len(t.kept()["docs"]) == 1)
    t.press("#btnLoadMerge", True)
    k = t.kept()
    line("merge: an empty 22hrs never goes over the written one (his 6 Dec loss)", k["docs"]["essay-22hrs"]["sections"]["intro-main"].count("mine") == 150)
    line("merge: the new essay comes in whole", k["docs"]["doc-1"]["sections"]["doc-1-One"].count("word") == 80)
    line("merge: straight back to the writing, no home, and it says so", not t.ev("TSHome.isOpen()") and t.ev("vault.activeSectionId") == "intro-main" and "Merged" in t.pg.inner_text("#whisperToast"), t.pg.inner_text("#whisperToast"))
    line("merge: a snapshot of before is on the shelf, labelled", any(e["note"].startswith("before loading") and e["words"] == 150 for e in t.shelf()))
    # both ways of one chapter written differently
    both = json.loads(json.dumps(k["docs"]["essay-22hrs"]))
    both["sections"]["intro-main"] = "<div>" + words(40, "phone") + "</div>"
    both["sections"]["felt-exposure"] = "<div>" + words(12, "fresh") + "</div>"
    both["scratchpads"] = {"intro-main": "a parked line"}
    t.load(snap(both))
    picks = t.ev("[...document.querySelectorAll('.load-pick input')].map(i => i.checked)")
    line("load: a chapter written on both sides asks, and starts on keep both", picks == [False, False, True] and "written on both sides" in t.pg.inner_text("#loadRows"), t.pg.inner_text("#loadRows").replace("\n", " | "))
    t.pg.screenshot(path=OUT + "/load_clash_pc.png")
    t.press("#btnLoadMerge", True)
    d = t.kept()["docs"]["essay-22hrs"]
    line("merge: keep both holds both texts", d["sections"]["intro-main"].count("mine") == 150 and d["sections"]["intro-main"].count("phone") == 40)
    line("merge: an empty chapter is filled from the file, Unsaid lines come along", d["sections"]["felt-exposure"].count("fresh") == 12 and d["scratchpads"].get("intro-main") == "a parked line")
    grown = json.loads(json.dumps(d))
    grown["sections"]["felt-exposure"] = d["sections"]["felt-exposure"] + "<div>and more</div>"
    t.load(snap(grown))
    line("load: a chapter that only grew in the file starts on the file's", t.ev("[...document.querySelectorAll('.load-pick input')].map(i => i.checked)") == [False, True, False])
    t.press(".load-pick:nth-of-type(1)")
    t.press("#btnLoadMerge", True)
    line("merge: his pick is what happens (keep this one)", "and more" not in t.kept()["docs"]["essay-22hrs"]["sections"]["felt-exposure"])
    t.load(snap(t.kept()["docs"]["essay-22hrs"]))
    line("load: a file with nothing new says so and Merge rests", t.pg.locator("#btnLoadMerge").is_disabled() and "already here" in t.pg.inner_text("#loadSays"))
    lit = json.loads(json.dumps(t.kept()["docs"]["essay-22hrs"]))
    lit["sections"]["felt-exposure"] = lit["sections"]["felt-exposure"].replace("fresh", '<mark class="hl hl-1">fresh</mark>', 1)
    lit["title"] = "Another title"
    t.load(snap(lit))
    line("load: the same words with other highlights ask too, and a different title is named as staying", "styled differently" in t.pg.inner_text("#loadRows") and "yours stays: title" in t.pg.inner_text("#loadRows"), t.pg.inner_text("#loadRows").replace("\n", " | "))
    t.press("#btnLoadMerge", True)
    line("merge: the highlight comes in, the words stay once", t.kept()["docs"]["essay-22hrs"]["sections"]["felt-exposure"].count("hl-1") == 1 and t.kept()["docs"]["essay-22hrs"]["sections"]["felt-exposure"].count("fresh") == 12)
    t.load(snap(t.kept()["docs"]["essay-22hrs"]))
    # pictures: never dropped by a default
    pic = lambda c: f'<figure class="holo-media-block" data-size="full"><img src="data:image/gif;base64,R0lGODlhAQABAAAAACwAAAAAAQABAAA{c}"></figure>'
    mine = t.kept()["docs"]["essay-22hrs"]
    f = json.loads(json.dumps(mine))
    t.ev("p => { getActiveDoc().sections['guardian-hei'] = 'same words' + p; getActiveDoc().sections['guardian-fidgets'] = 'words' + p; getActiveDoc().scratchpads['guardian-hei'] = 'parked here'; saveVault(); }", pic("A"))
    f["sections"]["guardian-hei"] = "same words" + pic("C")
    f["sections"]["guardian-fidgets"] = "words and more" + pic("C")
    f["scratchpads"] = {"guardian-hei": "parked there"}
    f["chapters"].append({"id": "ch-n", "num": "9", "title": "Only in the file", "subs": [{"id": "sec-n", "title": "Only in the file", "isRoot": True}]})
    f["sections"]["sec-n"] = ""
    t.load(snap(f))
    says = t.pg.inner_text("#loadRows")
    line("load: different pictures start on keep both", t.ev("[...document.querySelectorAll('.load-pick input')].filter(i => i.checked).length === 2 && [...document.querySelectorAll('.load-clash')].every(c => c.querySelectorAll('input')[2].checked)"), says.replace("\n", " | "))
    line("load: Unsaid lines and an empty new topic are named as coming in", "1 Unsaid line" in says and "Only in the file" in says)
    line("load: Replace all names the Unsaid line it would remove", re.search(r"\d Unsaid line", t.pg.inner_text("#loadLoses")), t.pg.inner_text("#loadLoses"))
    # something is written while the window is open
    t.ev("vault.docs['essay-22hrs'].sections['guardian-promise'] = 'written meanwhile'; saveVault()")
    t.press("#btnLoadMerge")
    t.pg.wait_for_timeout(500)
    first = t.kept()["docs"]["essay-22hrs"]["sections"]
    if t.pg.locator("#loadModal.is-open").count():
        t.press("#btnLoadMerge", True)
    d = t.kept()["docs"]["essay-22hrs"]
    line("merge: what was written while the window was open stays", d["sections"]["guardian-promise"] == "written meanwhile")
    line("merge: both pictures are there, both Unsaid lines, and the new topic", d["sections"]["guardian-hei"].count("<img") == 2 and d["sections"]["guardian-fidgets"].count("<img") == 2 and "parked here" in d["scratchpads"]["guardian-hei"] and "parked there" in d["scratchpads"]["guardian-hei"] and "sec-n" in d["sections"])
    t.load(snap(t.kept()["docs"]["essay-22hrs"]))
    # replace: asked again, with the loss in words
    t.asked, t.yes = [], False
    t.press("#btnLoadReplace")
    line("replace all: asks again and names the loss; no keeps everything", len(t.asked) == 1 and "Gravituum" in t.asked[0][1] and len(t.kept()["docs"]) == 2, t.asked)
    t.yes = True
    t.press("#btnLoadReplace", True)
    line("replace all: the file becomes the studio", list(t.kept()["docs"]) == ["essay-22hrs"])
    line("replace all: what it removed is on the shelf", any(any(x["id"] == "doc-1" and x["words"] == 80 for x in (e["list"] or [])) for e in t.shelf()))
    t.press("#btnSnapStatus")
    t.pg.wait_for_timeout(300)
    t.pg.screenshot(path=OUT + "/shelf_pc.png")
    row = t.pg.locator(".snap-row", has_text="Gravituum").first
    t.press(".snap-row:has-text('Gravituum') >> nth=0 >> button:has-text('Roll back')", True)
    line("roll back: the removed essay is back", "doc-1" in t.kept()["docs"])
    line("roll back: straight to the writing", not t.ev("TSHome.isOpen()"))
    line("loading: zero page errors", not t.errs, t.errs)
    t.pg.close()


def outside_files(ctx, url):
    t = Tab(ctx, url)
    t.write("intro-main", "safe words")
    before = t.kept()["docs"]
    for name, data in (("a wrong file", '{"hello": 1}'), ("not a file of words at all", "\x00\x01 nonsense"), ("a damaged one", json.dumps(snap({**essay("d", "x"), "chapters": None})))):
        t.load(data)
        line(f"outside: {name} is refused and nothing changes", t.kept()["docs"] == before and t.pg.locator("#loadModal.is-open").count() == 0, t.pg.inner_text("#whisperToast"))
    calls = []
    t.pg.on("request", lambda r: calls.append(r.url) if "evil" in r.url else None)
    bad = essay("doc-9", "<img src=x onerror=window.RAN=1>", One="<div onclick='window.RAN=1'>hello <img src=x onerror='window.RAN=1'><script>window.RAN=1</script><a href='javascript:window.RAN=1'>link</a>"
                "<svg onload='window.RAN=1'></svg><iframe srcdoc='<script>parent.RAN=1</script>'></iframe><b style='color:red;background:url(https://evil.test/x)'>bold</b></div>")
    bad["coverArt"] = "x\" onerror=\"window.RAN=1"
    bad["reelUrl"] = "javascript:window.RAN=1"
    t.load(snap(bad))
    t.press("#btnLoadMerge", True)
    t.ev("vault.activeDocId = 'doc-9'; selectSection('doc-9-One')")
    t.pg.wait_for_timeout(300)
    t.ev("setViewMode('full')")
    t.ev("window.__x = buildHolographicExportDocument(getActiveDoc(), false)")
    html = t.kept()["docs"]["doc-9"]["sections"]["doc-9-One"]
    line("outside: nothing inside a file can run or call out; its words and bold stay", not t.ev("window.RAN") and not calls and "hello" in html and "<b" in html and "onerror" not in html and "javascript" not in html and "url(" not in html, html)
    for wrong in ("x\"><img src=x onerror=window.RAN=1>", "a b"):
        d = essay("doc-8", "ids", One="x")
        d["chapters"][1]["subs"][0]["id"] = wrong
        t.load(snap(d))
        line("outside: a chapter with a made-up id is refused", t.pg.locator("#loadModal.is-open").count() == 0)
    odd = essay("doc-5", "Odd", One="<section>alpha</section><article>beta</article><table><tr><td>left</td><td>right</td></tr></table><p dir='rtl'>x</p><img src='data:image/heic;base64,AAAA'>")
    odd["song"] = {"title": 5, "lyrics": [None, {"line": "sung", "t": "1:48"}, {"t": 3}]}
    odd["scratchpads"] = {"doc-5-One": {"not": "text"}}
    t.load(snap(odd, a20="nonsense"))
    t.press("#btnLoadMerge", True)
    d = t.kept()["docs"]["doc-5"]
    html = t.ev("h => withPictures(h)", d["sections"]["doc-5-One"])      # since a2.3 a picture is kept as a mark
    line("outside: tables, right-to-left and odd pictures stay; words never run together", "<td>left</td>" in html and 'dir="rtl"' in html and "image/heic" in html and "alphabeta" not in t.ev("h => extractPlainText(h)", html), html)
    line("outside: lyrics keep their times, broken lines go", d["song"]["lyrics"] == [{"line": "sung", "t": "1:48"}], d["song"])
    t.pg.reload()
    t.settle()
    line("outside: the studio opens again after an odd file", t.ev("!!vault.docs['doc-5']") and t.pg.locator("#btnSnapStatus").is_visible())
    line("outside: zero page errors", not t.errs, t.errs)
    t.pg.close()


# ---------- the vault: by itself, by hand, never the fullest copy ----------
def vault_lines(ctx, url):
    t = Tab(ctx, url)
    t.write("intro-main", words(30, "hour"))
    t.pg.wait_for_timeout(500)
    first = t.shelf()
    line("by itself: a snapshot is taken while he writes, labelled", len(first) == 1 and first[0]["auto"] and "every hour" in first[0]["note"], first)
    t.write("intro-main", " a few more")
    t.pg.wait_for_timeout(400)
    line("by itself: not again within the hour", len(t.shelf()) == 1)
    t.ev("() => { KEEP.hourlyAt = Date.now() - 3601000; localStorage.setItem('transcriptus_last_hourly', String(KEEP.hourlyAt)); }")
    t.ev("shelfList().then(l => snapTx('readwrite', rows => { l[0].at = new Date(Date.now() - 3601000).toISOString(); return rows.put(l[0]); }))")
    t.write("intro-main", " later")
    t.pg.wait_for_timeout(600)
    line("by itself: again once the hour is over", len(t.shelf()) == 2)
    with t.pg.expect_download() as d:
        t.press("#btnTakeSnapshot")
    file = json.load(open(d.value.path()))
    line("by hand: one press, one dated file with the whole studio", d.value.suggested_filename.startswith("TranscriptuS_20") and file["vault"]["docs"]["essay-22hrs"]["sections"]["intro-main"].count("hour") == 30, d.value.suggested_filename)
    # thirty emptier studios after it
    t.ev("""async () => { const full = vault.docs['essay-22hrs'].sections['intro-main']; vault.docs['essay-22hrs'].sections['intro-main'] = '';
      for (let i = 0; i < 30; i++) { vault.docs['essay-22hrs'].sections['felt-pulse'] = 'n' + i; await autoSnapshot('test ' + i); const e = makeSnapshot(''); e.id += i + 1; await shelfPut(e); }
      vault.docs['essay-22hrs'].sections['intro-main'] = full; }""")
    s = t.shelf()
    line("shelf: thirty emptier ones later, the fullest copy is still there", max(e["words"] for e in s) >= 30 and len(s) <= 26, f"{len(s)} kept, fullest {max(e['words'] for e in s)} words")
    t.press("#btnSnapStatus")
    t.pg.wait_for_timeout(400)
    shown = t.pg.locator(".snap-words").first
    line("shelf: the words are readable as words", shown.evaluate("e => e.scrollWidth <= e.clientWidth + 1 && getComputedStyle(e).fontSize !== '0px' && e.getBoundingClientRect().height < 26 && !/transparent|rgba\\(0, 0, 0, 0\\)/.test(getComputedStyle(e).color)") and "word" in shown.inner_text(), shown.inner_text())
    line("shelf: every row says the words per essay and why it was taken", "words" in t.pg.inner_text("#snapList") and "taken by you" in t.pg.inner_text("#snapList"))
    t.press("#btnCloseSnap")
    t.press("#btnNewDoc")
    t.pg.fill("#newDocTitle", "Second")
    t.press("#btnConfirmNewDoc")
    line("the home stays closed when a piece is made", not t.ev("TSHome.isOpen()"))
    t.press("#btnSwitchPiece")
    t.pg.locator(".piece-card-btn").first.click()
    t.pg.wait_for_timeout(200)
    line("the home stays closed when a piece is picked", not t.ev("TSHome.isOpen()"))
    t.press("#btnSwitchPiece")
    t.pg.locator(".piece-row", has_text="Second").locator(".piece-del").click()
    t.pg.wait_for_timeout(500)
    # pressed twice, and two at once
    t.ev("""() => { const d = getActiveDoc(); ['one', 'two', 'three'].forEach(n => { d.chapters.push({ id: 'ch-' + n, num: '', title: n, subs: [{ id: 'sec-' + n, title: n, isRoot: true }] }); d.sections['sec-' + n] = n + ' words'; }); mapChanged(); }""")
    t.ev("""() => { const d = getActiveDoc(), i = d.chapters.findIndex(c => c.title === 'two'); deleteChapter(i); deleteChapter(i); }""")
    t.pg.wait_for_timeout(700)
    names = t.ev("getActiveDoc().chapters.map(c => c.title)")
    line("delete pressed twice takes one topic, never its neighbour", "two" not in names and "three" in names and "one" in names, names[-3:])
    t.ev("""() => { vault.docs.p1 = Object.assign(JSON.parse(JSON.stringify(buildInitialEssayDoc())), { id: 'p1', title: 'P1' }); saveVault(); deletePiece(vault.docs.p1); deletePiece(vault.docs['essay-22hrs']); }""")
    t.pg.wait_for_timeout(700)
    line("two deletes at once never leave the studio without a piece", list(t.kept()["docs"]) == ["essay-22hrs"] and not t.errs, t.errs)
    line("deleting a piece: a snapshot first, then it goes", "Second" not in json.dumps(t.kept()["docs"]) and any("before deleting Second" == e["note"] for e in t.shelf()))
    line("vault: zero page errors", not t.errs, t.errs)
    t.pg.close()


# ---------- undo ----------
def undo_lines(ctx, url):
    t = Tab(ctx, url)
    t.write("felt-exposure", "exposure text")
    t.pg.wait_for_timeout(600)
    t.write("intro-main", "intro text")
    t.press("#btnModeFull")
    t.ev("selectSection('felt-exposure')")
    t.pg.wait_for_timeout(600)
    t.ev("selectSection('intro-main')")
    t.pg.wait_for_timeout(100)
    t.ev("historyStepA20('undo')")
    t.pg.wait_for_timeout(200)
    s = t.kept()["docs"]["essay-22hrs"]["sections"]
    line("undo: one chapter's text never lands in another", "exposure" not in s["intro-main"] and "exposure text" in s["felt-exposure"], s["intro-main"][:80])
    t.ev("historyStepA20('redo')")
    line("redo: his words are back", "intro text" in t.kept()["docs"]["essay-22hrs"]["sections"]["intro-main"])
    t.pg.close()


# ---------- two tabs ----------
def tabs_lines(ctx, url):
    a = Tab(ctx, url)
    a.write("intro-main", "from A")
    b = Tab(ctx, url)
    b.write("felt-exposure", "from B")
    a.pg.wait_for_timeout(300)
    line("two tabs: each keeps its own place", a.ev("vault.activeSectionId") == "intro-main" and b.ev("vault.activeSectionId") == "felt-exposure")
    a.pg.bring_to_front()
    a.pg.locator("#writingSurface").click()
    a.pg.keyboard.press("Control+End")
    a.pg.keyboard.type(" more")
    s = a.kept()["docs"]["essay-22hrs"]["sections"]
    line("two tabs: both texts are kept, each in its own chapter", "from A more" in s["intro-main"] and "from B" in s["felt-exposure"] and "more" not in s["felt-exposure"], [s["intro-main"], s["felt-exposure"]])
    # a tab that slept through the other one's writing
    a.ev("() => { window.__deaf = true; window.addEventListener('storage', e => { if (window.__deaf) e.stopImmediatePropagation(); }, true); }")
    b.write("felt-exposure", "from B and more from B")
    a.pg.bring_to_front()
    a.pg.locator("#writingSurface").click()
    a.pg.keyboard.press("Control+End")
    a.pg.keyboard.type(" again")
    a.ev("() => { window.__deaf = false; }")
    s = a.kept()["docs"]["essay-22hrs"]["sections"]
    line("two tabs: one that slept never writes its old copy over the newer one", "more from B" in s["felt-exposure"] and "again" in s["intro-main"], [s["intro-main"], s["felt-exposure"]])
    # Unsaid, the same chapter open in both
    a.ev("selectSection('felt-pulse')")
    b.ev("selectSection('felt-pulse')")
    for x, text in ((a, "a line"), (b, "b line")):
        x.ev("document.getElementById('btnOpenUnsaid').click()")
        x.pg.wait_for_timeout(150)
        x.pg.locator("#unsaidTextarea").focus()
        x.pg.keyboard.press("Control+End")
        x.pg.keyboard.type(("\n" if x is b else "") + text)
        x.pg.wait_for_timeout(250)
    pad = a.kept()["docs"]["essay-22hrs"]["scratchpads"].get("felt-pulse", "")
    line("two tabs: Unsaid lines from both are kept", "a line" in pad and "b line" in pad and b.pg.locator("#unsaidTextarea").input_value() == pad, pad)
    for x in (a, b):
        x.ev("document.getElementById('btnCloseUnsaid').click()")
    # a question open in one tab while the other one writes
    a.ev("selectSection('intro-main')")
    b.write("glitches-trope", "written meanwhile")
    b.pg.wait_for_timeout(200)
    stale = a.ev("""() => { const now = localStorage.getItem('%s'); return now; }""" % KEY)
    b.pg.keyboard.type(" and more")
    b.pg.wait_for_timeout(250)
    # A saves from the older store it still sees: the raw store is put back to what A knew, with A's new topic in it
    a.ev("""old => { const v = JSON.parse(old); const d = v.docs['essay-22hrs']; d.chapters.push({ id: 'ch-x', num: '9', title: 'A new topic', subs: [{ id: 'sec-x', title: 'A new topic', isRoot: true }] });
      d.sections['sec-x'] = ''; v.rev = 'other.1'; v.seen = Object.assign({}, v.seen, { other: 1 }); localStorage.setItem('%s', JSON.stringify(v)); }""" % KEY, stale)
    b.pg.wait_for_timeout(500)
    d = b.kept()["docs"]["essay-22hrs"]
    line("two tabs: a save made from an old copy can't take newer words away, and its own news stays", "written meanwhile and more" in d["sections"]["glitches-trope"] and "sec-x" in d["sections"] and any(c["title"] == "A new topic" for c in d["chapters"]), d["sections"]["glitches-trope"])
    # a late event that carries an older studio
    b.pg.keyboard.type(" NEWER")
    b.ev("old => window.dispatchEvent(new StorageEvent('storage', { key: '%s', newValue: old }))" % KEY, stale)
    b.pg.wait_for_timeout(200)
    b.pg.keyboard.type("!")
    line("a late signal with an older save changes nothing", "NEWER!" in b.kept()["docs"]["essay-22hrs"]["sections"]["glitches-trope"])
    # undo never takes the other tab's page
    a.ev("selectSection('glitches-visage')")
    a.pg.wait_for_timeout(100)
    a.ev("selectSection('intro-main')")
    b.write("glitches-visage", words(30, "page"))
    a.pg.wait_for_timeout(300)
    a.write("glitches-visage", "x")
    a.pg.wait_for_timeout(600)
    a.pg.keyboard.press("Control+z")
    a.pg.wait_for_timeout(200)
    line("two tabs: undoing one letter leaves the other tab's page", a.kept()["docs"]["essay-22hrs"]["sections"]["glitches-visage"].count("page") == 30)
    # full in one tab, the other one saves
    a.write("closing-main", "kept so far")
    a.ev("() => { window.__set = Storage.prototype.setItem; Storage.prototype.setItem = function () { throw new DOMException('full', 'QuotaExceededError'); }; }")
    a.pg.keyboard.type(" and only on screen")
    b.write("unsaid-main", "from the other tab")
    a.pg.wait_for_timeout(400)
    line("full in one tab, the other one saves: the words on screen stay", "and only on screen" in a.pg.inner_text("#writingSurface") and "from the other tab" in a.ev("vault.docs['essay-22hrs'].sections['unsaid-main'] || ''"), [a.pg.inner_text("#writingSurface"), a.ev("vault.docs['essay-22hrs'].sections['unsaid-main']"), a.ev("vault.activeSectionId"), b.ev("vault.activeSectionId"), b.kept()["docs"]["essay-22hrs"]["sections"].get("unsaid-main")])
    a.ev("() => { Storage.prototype.setItem = window.__set; }")
    a.pg.keyboard.type(".")
    k = a.kept()["docs"]["essay-22hrs"]["sections"]
    line("and are saved once there is room, beside the other tab's", "and only on screen." in k["closing-main"] and "from the other tab" in k["unsaid-main"])
    a.pg.wait_for_timeout(400)
    n = a.ev("KEEP.count") + b.ev("KEEP.count")
    a.pg.wait_for_timeout(700)
    line("two tabs: at rest they don't keep saving at each other", a.ev("KEEP.count") + b.ev("KEEP.count") == n)
    # three tabs: one that missed the second one's save doesn't undo it
    c = Tab(ctx, url)
    b.pg.bring_to_front()
    c.pg.wait_for_timeout(300)
    behind = c.ev("localStorage.getItem('%s')" % KEY)
    b.write("sharplight-main", "only B wrote this")
    a.pg.wait_for_timeout(300)
    a.ev("""old => { const v = JSON.parse(old); v.docs['essay-22hrs'].sections['guardian-hword'] = 'from C'; v.rev = 'cc.1'; v.seen = Object.assign({}, v.seen, { cc: 1 }); window.__c = JSON.stringify(v); }""", behind)
    c.ev("t => localStorage.setItem('%s', t)" % KEY, a.ev("window.__c"))
    a.pg.wait_for_timeout(700)
    k = a.kept()["docs"]["essay-22hrs"]["sections"]
    line("three tabs: the one that missed a save doesn't undo it", k["sharplight-main"] == "only B wrote this" and k["guardian-hword"] == "from C", [k["sharplight-main"], k["guardian-hword"]])
    line("two tabs: zero page errors", not a.errs + b.errs, a.errs + b.errs)
    a.pg.close()
    b.pg.close()


# ---------- storage full, blocked, unreadable ----------
def full_lines(ctx, url):
    t = Tab(ctx, url)
    t.write("intro-main", "before it filled ")
    t.ev("() => { let n = 4e6; while (n > 10) { try { localStorage.setItem('fill' + n + Math.random(), 'x'.repeat(n)); } catch (e) { n = Math.floor(n / 2); } } }")
    t.pg.keyboard.type(words(60, "late"))
    bar = t.pg.locator("#saveProblem")
    line("full: it says so where he is looking, with a way out on it", bar.is_visible() and "full" in bar.inner_text() and bar.locator("button").inner_text() == "Take snapshot", bar.inner_text())
    t.pg.screenshot(path=OUT + "/full_pc.png")
    line("full: the line covers no tool and no writing", not t.ev(UNDER), t.ev(UNDER))
    with t.pg.expect_download() as d:
        bar.locator("button").click()
    line("full: that button hands over every word", open(d.value.path()).read().count("late") == 60)
    t.pg.wait_for_timeout(1400)
    t.asked, t.yes = [], False
    t.pg.close(run_before_unload=True)
    t.pg.wait_for_timeout(500)
    line("full: closing asks first", any(k == "beforeunload" for k, _ in t.asked), t.asked)
    t.yes = True
    t.pg.reload()
    t.settle()
    line("full: even then the words are back after a reload", t.ev("vault.docs['essay-22hrs'].sections['intro-main']").count("late") == 60)
    t.ev("Object.keys(localStorage).filter(k => k.startsWith('fill')).forEach(k => localStorage.removeItem(k))")
    t.write("intro-main", " room again")
    line("full: once there is room the line goes and it is saved", not bar.is_visible() and "room again" in t.kept()["docs"]["essay-22hrs"]["sections"]["intro-main"])
    t.pg.close()


def blocked_lines(b, url):
    ctx = b.new_context(viewport={"width": 1904, "height": 901}, accept_downloads=True)
    ctx.add_init_script("""Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('denied', 'SecurityError'); } });
      indexedDB.open = () => { throw new DOMException('denied', 'SecurityError'); };""")
    t = Tab(ctx, url)
    bar = t.pg.locator("#saveProblem")
    t.write("intro-main", "still writes")
    line("blocked: the studio opens and writes, and says that nothing is kept", "still writes" in t.ev("vault.docs['essay-22hrs'].sections['intro-main']") and "keeps nothing" in bar.inner_text() and "full" not in bar.inner_text(), bar.inner_text())
    with t.pg.expect_download() as d:
        bar.locator("button").click()
    line("blocked: the snapshot file still comes out", "still writes" in open(d.value.path()).read())
    line("blocked: zero page errors", not t.errs, t.errs)
    ctx.close()


def unreadable_lines(b, url):
    for size in (3000, 3000000):
        ctx = b.new_context(viewport={"width": 1904, "height": 901}, accept_downloads=True)
        t = Tab(ctx, url)
        raw = '{"docs": {"essay-22hrs": ' + "his words " * (size // 10)
        t.ev("([k, v]) => { KEEP.hold = true; localStorage.setItem(k, v); }", [KEY, raw])
        t.pg.reload()
        t.settle()
        t.pg.wait_for_timeout(700)
        got = t.ev("shelfList().then(l => shelfText((l.find(e => e.unread) || {}).id))")
        line(f"unreadable, {size:,} characters: the original is on the shelf, whole, before anything is written over it", got == raw, f"{len(got or '')} of {len(raw)}")
        line("unreadable: it says so, truthfully", "on the shelf" in t.pg.locator("#saveProblem").inner_text())
        ctx.close()
    # no shelf either: nothing is written over it
    ctx = b.new_context(viewport={"width": 1904, "height": 901}, accept_downloads=True)
    t = Tab(ctx, url)
    t.ev("([k, v]) => { KEEP.hold = true; localStorage.setItem(k, v); }", [KEY, "{broken his words"])
    ctx.add_init_script("indexedDB.open = () => { throw new DOMException('denied', 'SecurityError'); };")
    t.pg.reload()
    t.settle()
    t.write(t.ev("flattenSections(getActiveDoc())[1].subId"), "new")
    line("unreadable and no shelf: the original stays untouched", t.ev(f"localStorage.getItem('{KEY}')") == "{broken his words")
    with t.pg.expect_download() as d:
        t.pg.locator("#saveProblem button").click()
    line("unreadable and no shelf: the button saves it as a file, then writing is kept again", open(d.value.path()).read() == "{broken his words" and "new" in json.dumps(t.kept() or {}))
    ctx.close()
    # copies the older versions left behind
    ctx = b.new_context(viewport={"width": 1904, "height": 901}, accept_downloads=True)
    t = Tab(ctx, url)
    old = json.dumps(snap(essay("doc-7", "Old one", One=words(25)))["vault"])
    t.ev("([k, v]) => localStorage.setItem(k, v)", [KEY + "_before_import", old])
    t.pg.reload()
    t.settle()
    t.pg.wait_for_timeout(500)
    line("older copies: what an old import left behind moves to the shelf and frees its room", t.ev(f"localStorage.getItem('{KEY}_before_import')") is None and any("older import" in e["note"] for e in t.shelf()))
    ctx.close()


# ---------- the crash ----------
def crash_lines(p, url):
    for wait, again in ((2, False), (5, False), (2, True)):
        home = tempfile.mkdtemp()
        opts = dict(channel="chrome", viewport={"width": 1904, "height": 901})
        c = p.chromium.launch_persistent_context(home, **opts)
        t = Tab(c, url)
        t.write("intro-main", "words right before the power went")
        time.sleep(wait)
        if again:
            t.pg.reload()
            t.settle()
            time.sleep(1)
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
        c = p.chromium.launch_persistent_context(home, **opts)
        t = Tab(c, url)
        t.pg.wait_for_timeout(400)
        got = t.ev("vault.docs['essay-22hrs'].sections['intro-main']")
        line(f"crash: killed {wait} s after the last word{', and a reload' if again else ''}, every word is back", "right before the power went" in got and "power went" in t.ev("writingSurface.textContent || ''") + got, got[:80])
        c.close()
        shutil.rmtree(home, ignore_errors=True)


def crash_state_lines(b, url):
    """the crash copy against slow and early moments, with the store made slow on purpose"""
    ctx = b.new_context(viewport={"width": 1904, "height": 901})
    t = Tab(ctx, url)
    t.write("intro-main", "on disk")
    t.pg.wait_for_timeout(1500)
    old = t.ev(f"localStorage.getItem('{KEY}')")
    t.pg.keyboard.type(" last words")
    t.ev("""() => { vault.docs['doc-new'] = Object.assign(JSON.parse(JSON.stringify(buildInitialEssayDoc())), { id: 'doc-new', title: 'Brand new' }); vault.docs['doc-new'].sections['intro-main'] = 'a new essay'; vault.activeDocId = 'doc-new'; saveVault(); }""")
    t.pg.wait_for_timeout(1500)
    t.ev("old => { KEEP.hold = true; KEEP.typedT = 0; localStorage.setItem('%s', old); }" % KEY, old)
    slow = """(() => { const real = IDBFactory.prototype.open; IDBFactory.prototype.open = function (n, v) { const r = real.call(this, n, v); if (n !== 'transcriptus_live') return r;
      let fn = null; Object.defineProperty(r, 'onsuccess', { set(f) { fn = f; } }); r.addEventListener('success', () => setTimeout(() => fn && fn(), 1500)); return r; }; })()"""
    ctx.add_init_script(slow)
    t.pg.reload()
    t.pg.wait_for_function("typeof KEEP !== 'undefined' && window.TSHome")
    t.pg.wait_for_timeout(300)
    t.pg.reload()
    t.settle()
    t.ev("selectSection('felt-pulse')")
    t.pg.locator("#writingSurface").click()
    t.pg.keyboard.type("typed early")
    t.pg.wait_for_timeout(2200)
    s = t.kept()["docs"]
    line("crash: a quick second reload doesn't lose the crash copy", "on disk last words" in s["essay-22hrs"]["sections"]["intro-main"])
    line("crash: words typed before it is read stay too", "typed early" in s["essay-22hrs"]["sections"]["felt-pulse"])
    line("crash: a brand new essay comes back", s.get("doc-new", {}).get("sections", {}).get("intro-main") == "a new essay")
    line("crash: zero page errors", not t.errs, t.errs)
    ctx.close()


def second_review_lines(b, url):
    """what the second cold review broke (23 Dec): each line failed on the build before it"""
    ctx = b.new_context(viewport={"width": 1904, "height": 901})
    t = Tab(ctx, url)
    t.write("intro-main", "one words here")
    t.pg.wait_for_timeout(300)
    # a tab still on a2.1: it writes its own words under this tab's stamp
    t.ev("""k => { const v = JSON.parse(localStorage.getItem(k)); v.docs['essay-22hrs'].sections['felt-pulse'] = 'typed in the old tab'; v.savedAt = Date.now();
      const s = JSON.stringify(v); localStorage.setItem(k, s); window.dispatchEvent(new StorageEvent('storage', { key: k, newValue: s })); }""", KEY)
    t.pg.wait_for_timeout(200)
    t.pg.keyboard.type(" more")
    k = t.kept()["docs"]["essay-22hrs"]["sections"]
    line("a tab still on a2.1 beside this one: its words are kept", k["felt-pulse"] == "typed in the old tab" and "one words here more" in k["intro-main"], k["felt-pulse"])
    # the caret after an undo, and after another tab redraws the page
    t.ev("selectSection('glitches-trope')")
    t.pg.locator("#writingSurface").click()
    t.pg.keyboard.type("first line")
    t.pg.wait_for_timeout(600)
    t.pg.keyboard.press("Enter")
    t.pg.wait_for_timeout(600)
    t.pg.keyboard.type("x")
    t.pg.wait_for_timeout(600)
    t.pg.keyboard.press("Control+z")
    t.pg.keyboard.type("second line")
    line("undo: the caret comes back to its own line", t.pg.inner_text("#writingSurface").strip().split("\n")[-1].strip() == "second line", repr(t.pg.inner_text("#writingSurface")))
    # a clock that was ahead
    t.pg.wait_for_timeout(300)
    t.ev("() => { KEEP.hourlyAt = 0; localStorage.setItem('transcriptus_last_hourly', String(Date.now() + 27 * 86400000)); return shelfList().then(l => snapTx('readwrite', rows => { l.forEach(e => { e.at = new Date(Date.now() + 27 * 86400000).toISOString(); rows.put(e); }); })); }")
    n = len(t.shelf())
    t.pg.keyboard.type(" on")
    t.pg.wait_for_timeout(600)
    line("a clock that was ahead doesn't stop the hourly snapshots", len(t.shelf()) == n + 1, [n, len(t.shelf())])
    # highlights are writing too
    mine = t.kept()["docs"]["essay-22hrs"]
    f = json.loads(json.dumps(mine))
    t.ev("getActiveDoc().sections['guardian-hei'] = '<div><mark class=\"hl hl-1\">one</mark> words here</div>'; saveVault()")
    f["sections"]["guardian-hei"] = "<div>one words here now</div>"
    t.load(snap(f))
    line("load: a longer text without his highlights never replaces them by default", t.ev("document.querySelectorAll('.load-clash input')[2].checked") and "highlights and looks in He&I" in t.pg.inner_text("#loadLoses"), t.pg.inner_text("#loadLoses"))
    t.press("#btnLoadCancel")
    # a 22hrs with only lyrics or a cover line of his own is his
    c2 = b.new_context(viewport={"width": 1904, "height": 901})
    u = Tab(c2, url)
    u.ev("() => { getActiveDoc().subtitle = 'his own cover line'; saveVault(); }")
    u.load(snap(essay("doc-1", "Other", One="two words")))
    line("load: a 22hrs with his own cover line counts as his", "The Push&Pull" in u.pg.inner_text("#loadLoses"), u.pg.inner_text("#loadLoses"))
    c2.close()
    ctx.close()

    # deleted here, still being written there; both changed the title, the lyrics, the map
    ctx = b.new_context(viewport={"width": 1904, "height": 901})
    a, c = Tab(ctx, url), Tab(ctx, url)
    a.write("felt-pulse", "two words")
    a.pg.wait_for_timeout(500)
    stop = "() => { window.__set = Storage.prototype.setItem; Storage.prototype.setItem = function () { throw new DOMException('full', 'QuotaExceededError'); }; }"
    go = "() => { Storage.prototype.setItem = window.__set; }"
    c.pg.bring_to_front()
    c.ev(stop)
    c.write("felt-pulse", " my unsaved page")
    c.ev("() => { const d = getActiveDoc(); d.chapters[1].title = 'Renamed there'; d.chapters[1].subs[0].title = 'Renamed there'; mapChanged(); }")
    a.pg.bring_to_front()
    a.ev("""() => { const d = getActiveDoc(); d.title = 'Titled here'; d.song = Object.assign({}, docSong(d), { lyrics: [{ t: '0:01', line: 'typed here' }] }); saveVault();
      const ch = d.chapters.find(x => x.subs.some(s => s.id === 'felt-pulse')); return deleteSub(ch, ch.subs.find(s => s.id === 'felt-pulse')); }""")
    a.pg.wait_for_timeout(600)
    c.ev(go)
    c.ev("saveVault()")
    a.pg.wait_for_timeout(500)
    d = a.kept()["docs"]["essay-22hrs"]
    ids = [s["id"] for ch in d["chapters"] for s in ch["subs"]]
    line("a topic deleted here while words for it wait there: the words and their topic stay", "my unsaved page" in d["sections"]["felt-pulse"] and "felt-pulse" in ids, d["sections"].get("felt-pulse"))
    line("title and lyrics from one tab, a new topic name from the other: all kept", d["title"] == "Titled here" and d["song"]["lyrics"] == [{"t": "0:01", "line": "typed here"}] and d["chapters"][1]["title"] == "Renamed there", [d["title"], d["song"]["lyrics"], d["chapters"][1]["title"]])
    line("second review: zero page errors", not (t.errs + a.errs + c.errs + u.errs), t.errs + a.errs + c.errs + u.errs)
    ctx.close()

    # full storage, reopened again and again
    ctx = b.new_context(viewport={"width": 1904, "height": 901})
    ctx.add_init_script("""if (sessionStorage.full) { const o = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) { if (this === localStorage && k === '%s') throw new DOMException('q', 'QuotaExceededError'); return o.call(this, k, v); }; }""" % KEY)
    t = Tab(ctx, url)
    t.write("intro-main", "one words ending")
    t.pg.wait_for_timeout(500)
    t.ev("() => { sessionStorage.full = 1; }")
    t.pg.reload()
    t.settle()
    for i in range(4):
        t.ev("selectSection('intro-main')")
        t.pg.locator("#writingSurface").click()
        t.pg.keyboard.press("Control+End")
        for _ in range(1 if i else 0):
            t.pg.keyboard.press("Backspace")
        t.pg.keyboard.type(str(i))
        t.pg.wait_for_timeout(1400)
        t.pg.reload()
        t.settle()
    got = t.ev("vault.docs['essay-22hrs'].sections['intro-main']")
    line("full storage, reopened four times: the chapter is there once, as he left it", got == "one words ending3", got)
    # the store for crash copies never answers for a whole session: the newer page stays
    ctx.close()
    ctx = b.new_context(viewport={"width": 1904, "height": 901})
    t = Tab(ctx, url)
    t.write("intro-main", "session one.")
    t.pg.wait_for_timeout(1500)
    t.pg.close()
    t = Tab(ctx, url)
    t.ev("() => { writeLive = () => {}; liveTx = () => new Promise(() => {}); }")
    t.write("intro-main", " a whole page.")
    t.pg.wait_for_timeout(400)
    t.pg.close()
    t = Tab(ctx, url)
    got = t.ev("vault.docs['essay-22hrs'].sections['intro-main']")
    line("an old crash copy never replaces newer writing", got == "session one. a whole page.", got)
    ctx.close()


def heavy_lines(b, url):
    """a studio of 3.8 million characters, like his with the GIF in it"""
    ctx = b.new_context(viewport={"width": 1904, "height": 901})
    t = Tab(ctx, url)
    t.ev("() => { getActiveDoc().sections['intro-main'] = '<div>heavy</div><figure class=\"holo-media-block\"><img src=\"data:image/gif;base64,R0lGODlhAQABAAAAACw' + 'A'.repeat(3800000) + '\"></figure><div>end</div>'; saveVault(); selectSection('felt-pulse'); }")
    t.pg.locator("#writingSurface").click()
    t0 = time.time()
    t.pg.keyboard.type("forty letters typed at once in one go ok")
    ms = (time.time() - t0) * 1000 / 40
    line("heavy: typing doesn't write the whole studio at every letter", (t.ev("KEEP.count") < 30 or t.ev("KEEP.size") < 400000) and ms < 30, f"{ms:.0f} ms a letter here, {t.ev('KEEP.size')} letters a save")
    t.pg.wait_for_timeout(900)
    line("heavy: and it is all saved a moment later", "in one go ok" in t.kept()["docs"]["essay-22hrs"]["sections"]["felt-pulse"])
    t.pg.keyboard.type(" and off")
    t.pg.reload()
    t.settle()
    line("heavy: leaving right after a letter loses nothing", "and off" in t.kept()["docs"]["essay-22hrs"]["sections"]["felt-pulse"])
    for i in range(4):
        t.ev("t => { const d = getActiveDoc(), id = 'sec-h' + t; d.chapters.push({ id: 'ch-h' + t, num: '', title: 'Fresh ' + t, subs: [{ id, title: 'Fresh ' + t, isRoot: true }] }); d.sections[id] = 'x'; mapChanged(); }", i)
        t.pg.wait_for_timeout(900)
        t.pg.reload()
        t.settle()
    line("heavy: new topics stay through reloads (a late signal used to undo them)", all(f"Fresh {i}" in json.dumps(t.kept()["docs"]["essay-22hrs"]["chapters"]) for i in range(4)))
    for i in range(6):
        t.ev("i => { getActiveDoc().sections['felt-pulse'] = 'v' + i; return autoSnapshot('n' + i); }", i)
    ms = t.ev("async () => { const a = performance.now(); await shelfList(); return performance.now() - a; }")
    line("heavy: the shelf opens without reading the studios on it", ms < 200 and not t.ev("shelfList().then(l => l.some(e => 'text' in e))"), f"{ms:.0f} ms")
    ctx.close()


def old_shelf_lines(b, url):
    """a shelf from a2.1: every entry comes over with its text"""
    ctx = b.new_context(viewport={"width": 1904, "height": 901})
    pg = ctx.new_page()
    pg.goto(url + "readme.md")
    text = json.dumps(snap(essay("doc-3", "From a2.1", One=words(33))))
    pg.evaluate("""text => new Promise(r => { const q = indexedDB.open('transcriptus_snapshots', 1); q.onupgradeneeded = () => q.result.createObjectStore('shelf', { keyPath: 'id' });
      q.onsuccess = () => { const t = q.result.transaction('shelf', 'readwrite'); t.objectStore('shelf').put({ id: 5, name: 'x', at: '2026-12-06T00:17:00.000Z', note: '', essays: 1, words: 33, bytes: text.length, text }); t.oncomplete = () => { q.result.close(); r(); }; }; })""", text)
    pg.close()
    t = Tab(ctx, url)
    t.pg.wait_for_timeout(400)
    e = [x for x in t.shelf() if x["words"] == 33]
    line("shelf: the snapshots from a2.1 are all there, with their text", len(e) == 1 and e[0]["list"][0]["words"] == 33 and t.ev("shelfText(5)") == text)
    ctx.close()


def phone_lines(b, url):
    ctx = b.new_context(viewport={"width": 402, "height": 874}, device_scale_factor=2, has_touch=True, is_mobile=True, accept_downloads=True)
    t = Tab(ctx, url)
    t.ev("vault.docs['essay-22hrs'].sections['intro-main'] = '<div>' + 'mine '.repeat(90) + '</div>'; saveVault(); renderChapterTree(); renderActiveChamber()")
    f = bare_22(t)
    f["sections"]["intro-main"] = "<div>" + words(20, "pc") + "</div>"
    f["sections"]["felt-exposure"] = "<div>" + words(20, "pc") + "</div>"
    t.load(snap(f, essay("doc-1", "Gravituum - Advena Sensia - Univerzum Inporcerum", One=words(1328))), "TranscriptuS_2026-12-06_0117.json")
    t.pg.screenshot(path=OUT + "/load_phone.png")
    out = t.ev(REACH, "#loadModal")
    line("phone: every part of the load window is on screen, pressable, nothing cut", not out, out)
    t.pg.locator("#btnLoadMerge").tap()
    t.pg.wait_for_timeout(1200)
    line("phone: merge keeps his words and brings the essay in", "mine" in json.dumps(t.kept()) and "doc-1" in t.kept()["docs"])
    t.ev("document.getElementById('btnOpenSnapshots').click()")
    t.pg.wait_for_timeout(500)
    t.pg.screenshot(path=OUT + "/shelf_phone.png")
    out = t.ev(REACH, "#snapModal")
    line("phone: every part of the shelf is on screen, pressable, nothing cut", not out, out)
    t.press("#btnCloseSnap")
    t.ev("selectSection('intro-main'); KEEP.failing = true; showSaveProblem('full')")
    t.pg.wait_for_timeout(200)
    t.pg.screenshot(path=OUT + "/full_phone.png")
    line("phone: the not-saved line covers no tool and no writing", not t.ev(UNDER), t.ev(UNDER))
    line("phone: zero page errors", not t.errs, t.errs)
    ctx.close()


UNDER = """() => { const p = document.getElementById('saveProblem').getBoundingClientRect(), hit = [];
  document.querySelectorAll('button, #writingSurface, #chamberHeading, .visual-anchor-card, #visualAnchorCard').forEach(e => { if (!e.offsetParent || e.closest('#saveProblem')) return; const r = e.getBoundingClientRect();
    if (r.width && r.left < p.right && r.right > p.left && r.top < p.bottom && r.bottom > p.top) hit.push(e.id || e.className); }); return hit; }"""

REACH = """sel => { const m = document.querySelector(sel), bad = [];
  m.querySelectorAll('button, label, input:not([type=file])').forEach(e => { if (!e.offsetParent || e.disabled) return; e.scrollIntoView({ block: 'center' }); const r = e.getBoundingClientRect();
    const h = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
    if (r.left < 0 || r.right > innerWidth + 0.5 || r.top < 0 || r.bottom > innerHeight + 0.5) bad.push('off screen: ' + e.textContent.trim());
    else if (!h || !(e === h || e.contains(h) || h.contains(e))) bad.push('covered: ' + e.textContent.trim()); });
  m.querySelectorAll('b, small, .load-says, .load-loses, legend').forEach(e => { if (e.offsetParent && e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline') bad.push('cut: ' + e.textContent.trim().slice(0, 40)); });
  return bad; }"""


def main():
    url = serve()
    only = sys.argv[1:]
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for fn in (loading, outside_files, vault_lines, undo_lines, tabs_lines, full_lines):
            if only and fn.__name__ not in only:
                continue
            ctx = b.new_context(viewport={"width": 1904, "height": 901}, accept_downloads=True)
            fn(ctx, url)
            ctx.close()
        for fn in (blocked_lines, unreadable_lines, old_shelf_lines, crash_state_lines, second_review_lines, heavy_lines, phone_lines):
            if not only or fn.__name__ in only:
                fn(b, url)
        b.close()
        if not only or "crash_lines" in only:
            crash_lines(p, url)
    bad = [r for r in R if r["result"] == "FAIL"]
    print(f"\n{len(R) - len(bad)} PASS / {len(bad)} FAIL")
    if not only:
        json.dump(R, open(os.path.join(ROOT, "tools", "check_results_a22.json"), "w"), ensure_ascii=False, indent=1)
    return len(bad)


if __name__ == "__main__":
    sys.exit(1 if main() else 0)

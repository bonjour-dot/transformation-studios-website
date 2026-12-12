#!/usr/bin/env python3
"""Tappable iPhone and Mac demos built only from the app's own approved captures.

Source (read-only): the app repository, branch integration/ts-int-001
  Docs/design-v1.2/completion/native/iphone18pro-{dark,light}/   iOS V1.2, frozen 30 Nov 2026
  Docs/design-macos-v1/evidence/ls-001-mac/final/en/             Mac, Dark Forest and Light Sand
Nothing is redrawn. Each screen is a real capture; the tap areas only move between captures.

Usage:  python3 tools/build_app_demo.py <folder holding the extracted Docs/ tree>
Writes: site/assets/img/v12/*.webp, tools/partials/app-demo.html (home page: iPhone and Mac)
        and tools/partials/app-demo-iphone-<audience>.html (iPhone only, opening on PHONE_START[audience]).
Run before build_growth_pages.py.
"""
import sys, html
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site/assets/img/v12"
IMG = "/assets/img/v12/"
READY, LAUNCH, STAGED = "In testing now", "Coming at launch", "Arriving in stages"
ST = {READY: "", LAUNCH: " s2", STAGED: " s3"}

# Tap areas are [left, top, right, bottom] in percent of the capture.
BACK = [7.5, 10, 20.5, 16.5]
TAB_HOME, TAB_LIB, TAB_AI = [8, 89.5, 24, 97.5], [25, 89.5, 41, 97.5], [66, 89.5, 84, 97.5]
PHONE = [
 # id, file number + suffix, title, status, hint, taps [(area, target, label)]
 ("home", "01-home", "Home", READY, "Tap a studio, the project, or the bar at the bottom.",
  [([5, 36.8, 49, 50.4], "video", "Open Video"), ([51, 36.8, 95, 50.4], "prompter", "Open Teleprompter"),
   ([5, 51.5, 49, 65.2], "photo", "Open Photo"), ([51, 51.5, 95, 65.2], "audio", "Open Audio"),
   ([5, 75, 95, 82.6], "projects", "Open the Launch project"), (TAB_LIB, "library", "Open Library"), (TAB_AI, "ai", "Open Studio AI")]),
 ("video", "02-video", "Video", READY, "Tap “Continue in…” to see where a video can go next.",
  [(BACK, "back", "Back"), ([5, 69, 95, 74.6], "video2", "Open Continue in")]),
 ("video2", "11-video{}-expanded", "Video · Continue in…", LAUNCH, "One video can carry on into Audio, Teleprompter, Photo or Studio AI.",
  [(BACK, "back", "Back"), ([5, 69, 95, 74.6], "back", "Close Continue in")]),
 ("prompter", "03-teleprompter", "Teleprompter", READY, "Tap the Launch folder.",
  [(BACK, "back", "Back"), ([5, 62.6, 95, 68], "prompter2", "Open the Launch folder")]),
 ("prompter2", "12-teleprompter{}-open-folder", "Teleprompter · a folder", READY, "Scripts live in folders you name.",
  [(BACK, "home", "Back to Home"), ([4, 44, 32, 48], "back", "Back to folders")]),
 ("photo", "04-photo", "Photo", READY, "Tap “All” to see a photo selected.",
  [(BACK, "back", "Back"), ([71, 38.7, 96, 43.4], "photo2", "Show all photos")]),
 ("photo2", "13-photo{}-selected", "Photo · selected", LAUNCH, "The studio offers a next step. You decide.",
  [(BACK, "home", "Back to Home"), ([4, 38.7, 37, 43.4], "back", "Back to folders")]),
 ("audio", "05-audio", "Audio", READY, "Record, import or transcribe. Tap back to return.",
  [(BACK, "back", "Back")]),
 ("library", "06-library", "Library", READY, "Everything you made, by kind. Tap one, or the project.",
  [([5, 16, 95, 23.2], "video", "Open Videos"), ([5, 24.4, 95, 31.7], "photo", "Open Photos"), ([5, 32.8, 95, 40.2], "audio", "Open Audio"),
   ([5, 41.2, 95, 48.7], "prompter", "Open Scripts"), ([5, 54.8, 95, 62.6], "projects", "Open the Launch project"),
   (TAB_HOME, "home", "Go Home"), (TAB_AI, "ai", "Open Studio AI")]),
 ("projects", "07-projects", "Connected Projects", LAUNCH, "One project holds the video, script and photo. Tap “Multiply your content”.",
  [([3, 8.5, 15, 14.5], "back", "Back"), ([5, 78.2, 95, 84.6], "multiply", "Multiply your content")]),
 ("ai", "08-ai", "Studio AI", STAGED, "Tap Let’s Create or Multiply your content.",
  [([5, 22.5, 95, 30.2], "create", "Open Let’s Create"), ([5, 69.4, 95, 77.4], "multiply", "Open Multiply"),
   (TAB_HOME, "home", "Go Home"), (TAB_LIB, "library", "Open Library")]),
 ("create", "09-letsCreate", "Let’s Create", STAGED, "An optional place to start with your own message.",
  [([3, 8.5, 15, 14.5], "back", "Back")]),
 ("multiply", "10-multiply", "Multiply", STAGED, "Tap “Welcome video” to choose it.",
  [([3, 10, 15, 16], "back", "Back"), ([5, 27.6, 95, 35.6], "m2", "Choose Welcome video")]),
 ("m2", "18-multiply{}-selected-source", "Multiply · choose results", STAGED, "Tap the list to pick two results.",
  [([3, 10, 15, 16], "back", "Back"), ([5, 40.4, 95, 72.6], "m3", "Pick results")]),
 ("m3", "19-multiply{}-selected-outputs", "Multiply · two chosen", STAGED, "Tap “Preview results”.",
  [([3, 10, 15, 16], "back", "Back"), ([5, 87.8, 95, 94.6], "m4", "Preview results")]),
 ("m4", "20-multiply{}-sample-preview", "Multiply · sample results", STAGED, "The app itself says these are illustrative drafts. Tap “Review handoff”.",
  [([3, 10, 15, 16], "back", "Back"), ([5, 55.4, 60, 59.6], "m5", "Review handoff")]),
 ("m5", "21-multiply{}-handoff", "Multiply · handoff", STAGED, "Nothing moves until you say so. Tap “Open studio preview”.",
  [([3, 10, 15, 16], "back", "Back"), ([5, 69.8, 95, 75.6], "prompter", "Open studio preview"), ([5, 77.4, 30, 80.6], "back", "Cancel")]),
]

SIDE = {"home": 18.8, "recent": 22.8, "library": 26.8, "thoughts": 34.8, "connected": 38.8, "talks": 42.8,
        "video": 50.5, "prompter": 54.8, "photo": 58.8, "audio": 63.1, "slides": 67.4}
SIDE_LABEL = {"home": "Home", "recent": "Recent", "library": "Library", "thoughts": "My Thoughts", "connected": "Connected Projects",
              "talks": "Talks", "video": "Video", "prompter": "Teleprompter", "photo": "Photo", "audio": "Audio", "slides": "Slides"}
def side(): return [([0.6, y - 2, 16.6, y + 2], k, "Open " + SIDE_LABEL[k]) for k, y in SIDE.items()]
FIRST_BTN, CARD1, CARD2, HOME_TAB = [19.4, 26.2, 45.4, 32.8], [19.4, 54, 38.4, 76], [39.2, 54, 57.6, 76], [4.6, 0, 12.4, 4.2]
MAC = [
 ("home", "home/home", "Home", READY, "Tap a studio tile, or anything in the sidebar.",
  side() + [([19.4, 55.4, 34.4, 76.4], "video", "Open Video"), ([35.2, 55.4, 50.6, 76.4], "prompter", "Open Teleprompter"),
            ([51, 55.4, 66.4, 76.4], "photo", "Open Photo"), ([66.8, 55.4, 82.2, 76.4], "audio", "Open Audio"), ([82.6, 55.4, 98, 76.4], "slides", "Open Slides")]),
 ("video", "video/entry", "Video", READY, "Tap Record, or the Video Studio sample.", side() + [(FIRST_BTN, "video2", "Open the video editor"), (CARD2, "video2", "Open Video Studio sample")]),
 ("video2", "video/editor", "Video · editor", READY, "A full timeline. Tap the Smart tool on the left rail, or the Home tab.",
  [(HOME_TAB, "home", "Home tab"), ([0.3, 30.4, 4.4, 35.8], "video3", "Open Smart tools")]),
 ("video3", "video/smart", "Video · Smart Cut", READY, "Smart Cut takes out pauses and ums. Tap the Home tab to go back.", [(HOME_TAB, "home", "Home tab"), ([0.3, 17, 4.4, 23], "video2", "Back to Media")]),
 ("prompter", "teleprompter/entry", "Teleprompter", READY, "Tap “New script” or the first script.", side() + [(FIRST_BTN, "prompter2", "New script"), (CARD1, "prompter2", "Open Teleprompter sample")]),
 ("prompter2", "teleprompter/writing", "Teleprompter · writing", READY, "Write with pause and smile marks. Tap the Home tab to go back.", [(HOME_TAB, "home", "Home tab")]),
 ("photo", "photo/entry", "Photo", READY, "One photo, a collage or a template. Use the sidebar to move on.", side()),
 ("audio", "audio/entry", "Audio", READY, "Tap Record, or the first recording.", side() + [(FIRST_BTN, "audio2", "Open the audio editor"), (CARD1, "audio2", "Open Sunday talk")]),
 ("audio2", "audio/record", "Audio · editor", READY, "The recording, its words and its timeline. Tap the Home tab to go back.", [(HOME_TAB, "home", "Home tab")]),
 ("slides", "slides/entry", "Slides", READY, "Tap “New presentation” or the first talk.", side() + [([19.4, 26.2, 58, 32.8], "slides2", "New presentation"), (CARD1, "slides2", "Open Sunday talk")]),
 ("slides2", "slides/editor", "Slides · editor", READY, "Tap the second slide on the left.", [(HOME_TAB, "home", "Home tab"), ([0.8, 26.6, 13.4, 37.6], "slides3", "Open slide two")]),
 ("slides3", "slides/text", "Slides · text", READY, "Edit the words on the slide. Tap the Home tab to go back.", [(HOME_TAB, "home", "Home tab"), ([0.8, 14.6, 13.4, 26], "slides2", "Open slide one")]),
 ("thoughts", "thoughts/thoughts", "My Thoughts", LAUNCH, "Voice, written, photo and link thoughts in one list.", side()),
 ("connected", "connected/projects", "Connected Projects", LAUNCH, "Every creation for one message, in one place.", side()),
 ("talks", "connected/talks", "Talks", LAUNCH, "One talk holds its slides, video, audio and pictures.", side()),
 ("library", "library/library", "Library", READY, "Everything you make, by studio and folder.", side()),
 ("recent", "library/recent", "Recent", READY, "Pick up where you stopped.", side()),
]
# Audience pages that carry the iPhone demo, and the screen each one opens on (TS-WEB-GROWTH-002).
PHONE_START = {"pastors": "prompter", "missionaries": "video"}
MAC_TABS = ["home", "video", "prompter", "photo", "audio", "slides", "thoughts", "connected", "library"]
PHONE_TABS = ["home", "video", "prompter", "photo", "audio", "library", "projects", "ai", "multiply"]

def conv(src, name, width):
    OUT.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGB")
    if im.width > width: im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(OUT / name, "WEBP", quality=80, method=6)
    return im.size

def device(kind, screens, tabs, find, width, title, label, start=None):
    start = start or screens[0][0]
    out = [f'<div class="ad ad-{kind}" data-ad data-look="dark" data-start="{start}">',
           f'<div class="ad-tabs" role="group" aria-label="{label}: jump to a screen">']
    names = {s[0]: s[2] for s in screens}
    for t in tabs: out.append(f'<button type="button" data-go="{t}" aria-pressed="false">{html.escape(names[t])}</button>')
    out.append("</div>")
    if kind == 'mac': out.append('<p class="ad-swipe">Swipe sideways inside the Mac to see the whole screen.</p>')
    out.append(f'<div class="ad-frame"{" tabindex=\"0\" role=\"region\" aria-label=\"Mac screen\"" if kind == "mac" else ""}><div class="ad-screen" aria-live="polite">')
    for i, (sid, f, name, status, hint, taps) in enumerate(screens):
        (w, h) = (0, 0)
        for look in ("dark", "light"):
            w, h = conv(find(f, look), f"{kind}-{sid}-{look}.webp", width)
        first = sid == start
        out.append(f'<div class="ad-s" data-id="{sid}" data-name="{html.escape(name)}" data-status="{status}" data-st="{ST[status].strip()}" data-hint="{html.escape(hint)}"{"" if first else " hidden"}>')
        src = f'{IMG}{kind}-{sid}-dark.webp'
        out.append(f'<img {"src" if first else "data-src"}="{src}" data-base="{IMG}{kind}-{sid}-" alt="{html.escape(title)}: {html.escape(name)}" width="{w}" height="{h}" decoding="async">')
        for (l, t, r, b), go, lab in taps:
            out.append(f'<button type="button" class="ad-tap" data-go="{go}" aria-label="{html.escape(lab)}" style="left:{l}%;top:{t}%;width:{round(r - l, 2)}%;height:{round(b - t, 2)}%"></button>')
        out.append("</div>")
    out.append("</div></div>")
    out.append('<div class="ad-bar"><p class="ad-now"><b class="ad-name"></b> <span class="chip-st ad-chip"></span></p><p class="ad-hint"></p>'
               '<div class="ad-ctl"><button type="button" class="btn btn-quiet btn-sm" data-go="back">Back</button>'
               '<button type="button" class="btn btn-quiet btn-sm" data-go="home">Start again</button>'
               '<button type="button" class="btn btn-quiet btn-sm ad-look" aria-pressed="false">Light Sand look</button>'
               '<button type="button" class="btn btn-quiet btn-sm ad-hints" aria-pressed="true">Show where to tap</button></div></div>')
    out.append("</div>")
    return "\n".join(out)

def main():
    base = Path(sys.argv[1])
    ios = base / "Docs/design-v1.2/completion/native"
    mac = base / "Docs/design-macos-v1/evidence/ls-001-mac/final/en"
    def fi(f, look):
        f = f.format("-iphone18pro-" + look) if "{}" in f else f + "-iphone18pro-" + look
        return ios / ("iphone18pro-" + look) / (f + ".png")
    def fm(f, look): return mac / (f + "-" + look + ".jpg")
    part = ('<div class="ad-wrap">\n<div>\n<h3>On iPhone</h3>\n' + device("iphone", PHONE, PHONE_TABS, fi, 520, "iPhone", "iPhone") +
            '\n</div>\n<div>\n<h3>On Mac</h3>\n' + device("mac", MAC, MAC_TABS, fm, 1440, "Mac", "Mac") + "\n</div>\n</div>\n")
    (ROOT / "tools/partials").mkdir(exist_ok=True)
    (ROOT / "tools/partials/app-demo.html").write_text(part, encoding="utf-8")
    for slug, start in PHONE_START.items():
        one = '<div class="ad-wrap ad-one">\n' + device("iphone", PHONE, PHONE_TABS, fi, 520, "iPhone", "iPhone", start) + "\n</div>\n"
        (ROOT / f"tools/partials/app-demo-iphone-{slug}.html").write_text(one, encoding="utf-8")
    n = len(list(OUT.glob("*.webp"))); size = sum(p.stat().st_size for p in OUT.glob("*.webp"))
    print(f"wrote partial ({len(part)} bytes), {n} images, {size // 1024} KB")

if __name__ == "__main__":
    main()

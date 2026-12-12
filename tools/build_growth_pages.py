#!/usr/bin/env python3
"""TS-WEB-GROWTH-001 round one: writes the home page and the audience pages into site/.

Run from the repository root:  python3 tools/build_growth_pages.py
It writes site/index.html and site/<audience>/index.html. It does not touch the sign-in pages,
the legal pages (tools/build_pages.py owns those), appcast.xml or downloads/.

Rules kept here on purpose:
- Nothing says the app can be downloaded. The button is "Join the launch list" until LAUNCHED is True.
- Every feature carries one of three honest states (READY, LAUNCH, STAGED). Change a state only when
  the release it belongs to has actually shipped.
- The launch-list form posts nowhere. Wiring it to a mailing list is a separate, approved step.
"""
import html
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
ORIGIN = "https://transformationstudio.site"
IMG = "/assets/img/g1/"
# Social preview card (tools/og/render_og.py). New name whenever it changes: images are cached for a year.
OG_IMAGE = "/assets/img/og-transformation-studio-2026-12.jpg"
LAUNCHED = False

READY = '<span class="chip-st">In testing now</span>'
LAUNCH = '<span class="chip-st s2">Coming at launch</span>'
STAGED = '<span class="chip-st s3">Arriving in stages</span>'

LOGO = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="logo" viewBox="0 0 50 50">'
        '<rect width="50" height="50" rx="14" fill="#FFF4E6"/><rect x="10.5" y="19" width="3" height="12" rx="1.5" fill="#E8572A"/>'
        '<rect x="16.5" y="13.5" width="3" height="23" rx="1.5" fill="#E8572A"/><rect x="22.5" y="17.5" width="3" height="15" rx="1.5" fill="#E8572A"/>'
        '<path d="M27.5 18L39.5 25L27.5 32Z" fill="#1F8A63"/></symbol></svg>')

AUDIENCES = [
    # slug, nav label, colour class, card line
    ("pastors", "Pastors and churches", "k-script", "Sunday's message, still working on Wednesday."),
    ("missionaries", "Missionaries and ministries", "k-slides", "An update your partners will actually watch."),
    ("creators", "Content creators", "k-video", "Make more from every idea."),
    ("entrepreneurs", "Entrepreneurs", "k-photo", "Explain what you do, in your own voice."),
    ("coaches", "Coaches", "k-audio", "Teach it once. Share it all week."),
    ("educators", "Educators", "k-slides", "Lessons they can watch again."),
    ("speakers", "Speakers", "k-script", "Rehearse it. Record it. Reuse it."),
]


def head(title, desc, path, demos=False):
    demo_css = ""
    url = ORIGIN + path
    t, d = html.escape(title), html.escape(desc)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Transformation Studio">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ORIGIN}{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0F1A16">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/Fraunces.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/DMSans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/growth.css">{demo_css}
</head>
<body>
<a class="skip" href="#main">Skip to the page</a>
{LOGO}
"""


def nav(home, join="#join"):
    p = "" if home else "/"
    aud_links = "".join(f'<a href="/{s}/">For {n.lower()}</a>' for s, n, _, _ in AUDIENCES)
    return f"""<header class="nav">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Transformation Studio home"><svg aria-hidden="true"><use href="#logo"/></svg><span class="wordmark"><b>Transformation</b><i>STUDIO</i></span></a>
    <nav class="nav-links" aria-label="Main">
      <a href="{p}#how">How it works</a><a href="{p}#studios">Studios</a><a href="{p}#who">Who it's for</a><a href="{p}#pricing">Pricing</a><a href="{p}#story">Our story</a>
      <a class="btn btn-primary btn-sm" href="{join}">Join the launch list</a>
    </nav>
    <button class="menu-btn" aria-label="Menu" aria-expanded="false" aria-controls="menu"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
  </div>
  <div class="sheet" id="menu">
    <a href="{p}#how">How it works</a><a href="{p}#studios">Studios</a><a href="{p}#pricing">Pricing</a><a href="{p}#story">Our story</a>
    {aud_links}
    <a class="btn btn-primary" style="margin-top:16px;border:0" href="{join}">Join the launch list</a>
  </div>
</header>
"""


def footer(home):
    demo_js = ""
    p = "" if home else "/"
    aud = "".join(f'<a href="/{s}/">{n}</a>' for s, n, _, _ in AUDIENCES)
    return f"""<footer>
  <div class="wrap">
    <div class="foot">
      <div><a class="brand" href="/" style="color:var(--text)"><svg aria-hidden="true"><use href="#logo"/></svg><span class="wordmark"><b>Transformation</b><i>STUDIO</i></span></a><p style="margin-top:14px;max-width:30ch">Made in Toulouse, France, by Transformation Solutions.</p></div>
      <div><h2 class="foot-h">Product</h2><a href="{p}#how">How it works</a><a href="{p}#studios">Studios</a><a href="{p}#pricing">Pricing</a><a href="{p}#faq">Questions</a></div>
      <div><h2 class="foot-h">Who it's for</h2>{aud}</div>
      <div><h2 class="foot-h">Help</h2><a href="/support/">Support</a><a href="/login/">Sign in</a></div>
    </div>
    <div class="legal-line"><span>A Transformation Studio subscription is a purchase, not a donation. © 2026 Transformation Solutions</span><span><a href="/privacy/" style="display:inline">Privacy</a> · <a href="/terms/" style="display:inline">Terms</a> · <a href="/legal/" style="display:inline">Legal notice</a></span></div>
  </div>
</footer>
<script src="/assets/js/growth.js"></script>{demo_js}
</body>
</html>
"""


def signup(colour="var(--accent)", line="Join the launch list and we'll send you one email the day it opens on the App Store.",
           h="You already have the message. Here's the studio.", ident="em"):
    return f"""<section class="band" id="join" style="padding-top:0">
  <div class="wrap">
    <div class="final" style="background:{colour}">
      <div><h2 class="h-lg">{h}</h2><p>{line}</p></div>
      <div class="signup">
        <form name="launch-list" method="POST" action="/" data-netlify="true" netlify-honeypot="bot-field" data-launch>
          <input type="hidden" name="form-name" value="launch-list">
          <input type="hidden" name="page" value="{ident[3:] or 'home'}">
          <p class="hp" aria-hidden="true"><label>Leave this empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
          <label for="{ident}">Your email</label>
          <input id="{ident}" name="email" type="email" required placeholder="you@example.com" autocomplete="email">
          <button class="btn btn-primary" type="submit">Join the launch list</button>
          <small>One launch email, then occasional product news. Unsubscribe any time. <a href="/privacy/">Privacy</a></small>
          <p class="ok" role="status"></p>
        </form>
      </div>
    </div>
  </div>
</section>
"""


PARTIALS = Path(__file__).resolve().parent / "partials"
# Founder story (TS-WEB-GROWTH-002 task 6). Leave both as None to keep the current, approved text and no photo.
# words: Ryan's own paragraphs, as a list of plain-text strings; they replace the paragraph under the heading.
# photo: a file name in site/assets/img/founder/ (portrait, 4:5, 1200 x 1500 px, JPEG or WebP). Give a new
#        photo a new file name: images are cached for a year. photo_alt describes the picture in a few words.
# The heading and the "purchase, not a donation" line always stay.
FOUNDER = {"words": None, "photo": None, "photo_alt": ""}


def founder():
    words = FOUNDER["words"] or ["Transformation Studio is made by Ryan Caley, a South African living in Toulouse, France, where he and his family serve as missionaries. He built the studio he needed: one place to take a message from a thought to something people can watch."]
    paras = "\n    ".join(f'<p class="lead" style="margin-top:22px">{html.escape(w, quote=False) if FOUNDER["words"] else w}</p>' for w in words)
    text = f"""<h2 class="h-lg">Built by someone with a message, and no media team.</h2>
    {paras}
    <p class="firewall">Transformation Studio is an app you pay for because it's useful. A subscription is a purchase, not a donation.</p>"""
    if not FOUNDER["photo"]:
        return f"""<section class="band sand" id="story">
  <div class="wrap story1">
    {text}
  </div>
</section>"""
    alt = html.escape(FOUNDER["photo_alt"] or "Ryan Caley")
    return f"""<section class="band sand" id="story">
  <div class="wrap story">
    <figure class="founder-photo"><img src="/assets/img/founder/{FOUNDER["photo"]}" alt="{alt}" width="1200" height="1500" loading="lazy" decoding="async"></figure>
    <div>
    {text}
    </div>
  </div>
</section>"""


DEMOS = (PARTIALS / "app-demo.html").read_text(encoding="utf-8")
# Audience pages with the tappable iPhone demo; tools/build_app_demo.py writes one partial per page (PHONE_START there).
PHONE_DEMO = {slug: (PARTIALS / f"app-demo-iphone-{slug}.html").read_text(encoding="utf-8") for slug in ("pastors", "missionaries")}


def home():
    thread = [
        ("--slides", "#5CE0A6", "iphone-dark-08-thoughts.webp", "My Thoughts on iPhone: record, write, save a link or keep photos", "Capture", "Catch the thought", "Tuesday, on a walk", "A thought worth keeping. Saved before it goes."),
        ("--script", "#FFD85C", "iphone-dark-03-prompter.webp", "Teleprompter on iPhone: new script, paste or import", "Develop", "Shape the words", "Wednesday", "It becomes a short script you can say out loud."),
        ("--video", "#FF8A5C", "iphone-dark-02-film.webp", "Video on iPhone: record, import, or record with script", "Create", "Record and edit", "Thursday", "Script by the lens. Pauses out. Captions on."),
        ("--photo", "#5CC8FF", "05-project-with-link.webp", "A Connected Project on iPhone holding the pieces of one message", "Connect", "Keep it together", "Still Thursday", "The script, the video and the photos sit in one project."),
        ("--audio", "#FF7CC4", "ls-iphone-multiply-vivid.webp", "Multiply on iPhone: choose one of your creations", "Multiply", "One into many", "Friday", "One creation. More possibilities."),
    ]
    tabs = "".join(
        f'<li role="presentation"><button role="tab" style="--c:var({v})" data-c="{c}" data-img="{IMG}{img}" data-alt="{html.escape(alt)}" data-who="{who}" data-txt="{html.escape(txt)}"><b>{b}</b><span>{s}</span></button></li>'
        for v, c, img, alt, b, s, who, txt in thread)

    cards = ""
    for i, (slug, name, k, line) in enumerate(AUDIENCES):
        size = "big" if i < 2 else ("sm" if i < 5 else "sm2")
        cards += f'<a class="{size}" href="/{slug}/"><div class="block {k}"><h3>{name}</h3><p>{line}</p></div></a>'

    body = f"""<main id="main">
<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <h1 class="h-xl"><span>Your message matters.</span><span>Make it reach further.</span></h1>
      <p class="lead">Transformation Studio is one connected place to take a message from the first thought to everything it can become. Capture it, develop it, create it, keep it connected and multiply it. On iPhone, iPad and Mac.</p>
      <div class="row">
        <a class="btn btn-primary" href="#join">Join the launch list</a>
        <a class="btn btn-quiet" href="#how">See how it works</a>
      </div>
      <p class="status"><i></i>In final testing. Not yet on the App Store.</p>
    </div>
    <div class="stagebox" id="stagebox">
      <div class="glow"></div>
      <div class="phone"><img id="stage-img" src="{IMG}iphone-dark-02-film.webp" alt="Video on iPhone: record, import, or record with script" width="720" height="1565"></div>
      <div class="said" aria-live="polite"><small id="said-who"></small><span id="said-txt"></span></div>
    </div>
  </div>
  <div class="thread" data-thread data-start="2">
    <ol role="tablist" aria-label="Follow one message through the studio">{tabs}</ol>
  </div>
</section>

<section class="band">
  <div class="wrap scatter">
    <div>
      <h2 class="h-lg">Most messages never make it out of the notes app.</h2>
      <p class="lead" style="margin-top:20px">Not because the message was weak. Because getting it from your head to someone's screen takes five apps, four exports and an evening you don't have.</p>
      <ul class="costs">
        <li><b>The thought goes cold.</b> It sat in one app while the script waited in another.</li>
        <li><b>Every hand-off costs time.</b> Export, send, import, re-crop, re-caption.</li>
        <li><b>Every app wants its own subscription.</b> And its own afternoon to learn.</li>
        <li><b>Most of us have no media team.</b> If you don't finish it, nobody does.</li>
      </ul>
    </div>
    <div class="pile" aria-hidden="true">
      <div style="left:4%;top:4%;transform:rotate(-7deg)"><i></i>Notes app</div>
      <div style="right:2%;top:16%;transform:rotate(5deg)"><i></i>Teleprompter app</div>
      <div style="left:16%;top:36%;transform:rotate(3deg)"><i></i>Camera</div>
      <div style="right:8%;top:50%;transform:rotate(-4deg)"><i></i>Video editor<span class="x">export…</span></div>
      <div style="left:0;top:66%;transform:rotate(-2deg)"><i></i>Captions app<span class="x">import…</span></div>
      <div style="right:14%;top:82%;transform:rotate(6deg)"><i></i>Design app</div>
    </div>
  </div>
</section>

<section class="band" id="how" style="padding-top:0">
  <div class="wrap">
    <h2 class="h-lg" style="max-width:18ch">Not another video editor. A connected place to create.</h2>
    <div class="arrowline" aria-label="Capture, then develop, then create, then connect, then multiply">
      <span style="--k:var(--slides)">Capture</span><i aria-hidden="true">→</i><span style="--k:var(--script)">Develop</span><i aria-hidden="true">→</i><span style="--k:var(--video)">Create</span><i aria-hidden="true">→</i><span style="--k:var(--photo)">Connect</span><i aria-hidden="true">→</i><span style="--k:var(--audio)">Multiply</span>
    </div>
    <p class="lead" style="margin-top:22px">We're in final testing, so here is exactly where each part stands.</p>
    <div class="key">{READY.replace('chip-st','chip-st')}{LAUNCH}{STAGED}</div>

    <div class="flow">
      <article class="stg" style="--k:var(--slides)">
        <div class="stg-t"><p class="n">Capture</p><h3>My Thoughts</h3><p>The idea in the car, the line from a conversation, the verse you want to come back to. Speak it, type it, save a link or keep a photo, before it goes.</p><ul><li>Voice, written, photo and link thoughts in one list</li><li>Search them when you sit down to prepare</li><li>Kept on the device you saved them on</li></ul><div class="chips">{LAUNCH}</div></div>
        <div class="phone"><img src="{IMG}iphone-dark-08-thoughts.webp" alt="My Thoughts on iPhone" loading="lazy" width="720" height="1565"></div>
      </article>
      <article class="stg" style="--k:var(--script)">
        <div class="stg-t"><p class="n">Develop</p><h3>Teleprompter and Let's Create</h3><p>Turn the thought into words you can say. Write a script, paste one in or import it, and see how long it takes to say. Let's Create is an optional guided start when you'd like one.</p><ul><li>Reading time and word count on every script</li><li>Start from a voice note, a file or something you already made</li></ul><div class="chips">{READY.replace('In testing now','Teleprompter: in testing now')}{STAGED.replace('Arriving in stages',"Let's Create: arriving in stages")}</div></div>
        <div class="phone"><img src="{IMG}ls-iphone-letscreate-vivid.webp" alt="Let's Create on iPhone: write a thought, speak, import or use an existing creation" loading="lazy" width="720" height="1565"></div>
      </article>
      <article class="stg" style="--k:var(--video)">
        <div class="stg-t"><p class="n">Create</p><h3>Video, Photo, Audio and Slides</h3><p>Record with your script beside the lens, so you look at people and not at your notes. Cut the pauses, add captions, make the picture post, record the audio, build the slides.</p><ul><li>Smart Cut takes out pauses and ums</li><li>Captions you can correct word by word</li><li>Slides on Mac</li></ul><div class="chips">{READY}</div></div>
        <div class="phone"><img src="{IMG}iphone-08-captions.webp" alt="Captions on a video with three styles" loading="lazy"></div>
      </article>
      <article class="stg" style="--k:var(--photo)">
        <div class="stg-t"><p class="n">Connect</p><h3>Connected Projects and "Continue in…"</h3><p>Keep everything for one message together: the video, the script, the photos, the audio and the thought that started it. From any creation, carry on in another studio.</p><ul><li>Nothing is copied or moved</li><li>A recording can become a script. A video can give you a photo.</li><li>Kept on the device you made it on</li></ul><div class="chips">{LAUNCH}</div></div>
        <div class="mac"><img src="{IMG}mac-connected-projects-dark.webp" alt="Connected Projects on Mac: one project holding a reel, photos, a script, audio and a thought" loading="lazy"></div>
      </article>
      <article class="stg" style="--k:var(--audio)">
        <div class="stg-t"><p class="n">Multiply</p><h3>One creation. More possibilities.</h3><p>Choose something you've made and turn it into more formats, so one message does a week's work. Today you can already share in the right shape for a reel, a story, a post or a teaching.</p><div class="chips">{READY.replace('In testing now','Share shapes: in testing now')}{STAGED.replace('Arriving in stages','Multiply: arriving in stages')}</div></div>
        <div class="phone"><img src="{IMG}ls-iphone-multiply-vivid.webp" alt="Multiply on iPhone: choose one of your creations" loading="lazy" width="720" height="1565"></div>
      </article>
    </div>
  </div>
</section>

<section class="band" id="studios" style="background:var(--bar)">
  <div class="wrap">
    <h2 class="h-lg">Six studios. One front door.</h2>
    <p class="lead" style="margin-top:20px">Each studio has its own colour in the app, so you always know where you are.</p>
    <div class="studios">
      <div class="tabs" role="tablist" aria-label="Studios">
        <button class="tab k-slides" role="tab" aria-selected="true" data-pane="p-thought" style="--k:var(--text);--tile:var(--raised)"><i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5h14v10H10l-5 4z"/><path d="M9 9h6M9 12h4"/></svg></i><span>My Thoughts<small>Catch it before it goes</small></span></button>
        <button class="tab k-script" role="tab" aria-selected="false" data-pane="p-script"><i><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h9l4 4v14H6z"/><path d="M9 12h7M9 16h7"/></svg></i><span>Teleprompter<small>Write. Prepare. Deliver.</small></span></button>
        <button class="tab k-video" role="tab" aria-selected="false" data-pane="p-video"><i><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="6" width="13" height="12" rx="3"/><path d="M16 10l5-3v10l-5-3"/></svg></i><span>Video<small>Record. Edit. Produce.</small></span></button>
        <button class="tab k-photo" role="tab" aria-selected="false" data-pane="p-photo"><i><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="3"/><circle cx="9" cy="10" r="1.6"/><path d="M4 17l5-4 4 3 3-2 4 3"/></svg></i><span>Photo<small>Capture. Edit. Design.</small></span></button>
        <button class="tab k-audio" role="tab" aria-selected="false" data-pane="p-audio"><i><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0014 0M12 18v3"/></svg></i><span>Audio<small>Record. Refine. Develop.</small></span></button>
        <button class="tab k-slides" role="tab" aria-selected="false" data-pane="p-slides"><i><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="14" height="11" rx="2"/><path d="M7 19h14V8"/></svg></i><span>Slides<small>Create. Present. Communicate.</small></span></button>
      </div>
      <div>
        <div class="pane k-thought" id="p-thought" style="--k:var(--text)"><div><h3>My Thoughts</h3><p class="lead" style="margin-top:10px">Speak it, type it, save a link or keep a photo. Find it again when you sit down to prepare.</p><div class="where"><span>iPhone</span><span>iPad</span><span>Mac</span></div><p style="margin-top:16px"><span class="chip-st s2 dark-chip">Coming at launch</span></p></div><div class="phone"><img src="{IMG}iphone-dark-08-thoughts.webp" alt="My Thoughts on iPhone" loading="lazy"></div></div>
        <div class="pane k-script" id="p-script" hidden><div><h3>Teleprompter</h3><p class="lead" style="margin-top:10px">Write a script, paste one in or import it. See how long it takes to say, then read it while you record.</p><ul><li>Reading time and word count on every script</li><li>Speed, size, time, marks and levels</li><li>Record with your script by the lens</li></ul><div class="where"><span>iPhone</span><span>iPad</span><span>Mac</span></div></div><div class="phone"><img src="{IMG}iphone-dark-03-prompter.webp" alt="Teleprompter on iPhone" loading="lazy"></div></div>
        <div class="pane k-video" id="p-video" hidden><div><h3>Video</h3><p class="lead" style="margin-top:10px">Record or import, then cut, caption, shape and share.</p><ul><li>Smart Cut takes out pauses and ums</li><li>Captions, titles and looks</li><li>Reel, story, post and teaching shapes</li></ul><div class="where"><span>iPhone</span><span>iPad</span><span>Mac</span></div></div><div class="phone"><img src="{IMG}iphone-dark-02-film.webp" alt="Video on iPhone" loading="lazy"></div></div>
        <div class="pane k-photo" id="p-photo" hidden><div><h3>Photo</h3><p class="lead" style="margin-top:10px">One photo or a collage. Filters, adjust, crop and text.</p><ul><li>Collage layouts</li><li>Filters and light adjustments</li><li>Text on the picture for quote posts</li></ul><div class="where"><span>iPhone</span><span>iPad</span><span>Mac</span></div></div><div class="phone"><img src="{IMG}iphone-dark-04-collage.webp" alt="Photo on iPhone" loading="lazy"></div></div>
        <div class="pane k-audio" id="p-audio" hidden><div><h3>Audio</h3><p class="lead" style="margin-top:10px">Record a voice note or import a recording, and get the words written out.</p><ul><li>Trim and split</li><li>Transcribe to text you can copy or share</li></ul><div class="where"><span>iPhone</span><span>iPad</span><span>Mac</span></div></div><div class="phone"><img src="{IMG}iphone-dark-05-voice.webp" alt="Audio on iPhone" loading="lazy"></div></div>
        <div class="pane wide k-slides" id="p-slides" hidden><div><h3>Slides</h3><p class="lead" style="margin-top:10px">Build a presentation on your Mac, then present it.</p><div class="where"><span>Mac</span></div></div><div class="mac"><img src="{IMG}mac-slides-editor-dark.webp" alt="Slides editor on Mac" loading="lazy"></div></div>
      </div>
    </div>
    <div class="devices">
      <div class="mac"><img src="{IMG}mac-home-home-dark.webp" alt="Transformation Studio home on Mac" loading="lazy"></div>
      <div class="ipad"><img src="{IMG}ipad43-1600.webp" alt="Transformation Studio home on iPad" loading="lazy"></div>
      <div class="phone"><img src="{IMG}iphone-dark-01-home.webp" alt="Transformation Studio home on iPhone" loading="lazy"></div>
    </div>
    <div class="platforms">
      <div><h3>iPhone</h3><p>The studio in your pocket. Catch it, film it and share it wherever you are.</p></div>
      <div><h3>iPad</h3><p>The same studio with more room to write and edit.</p></div>
      <div><h3>Mac</h3><p>The big desk: a full timeline, slides and talks.</p></div>
    </div>
  </div>
</section>

<section class="band" id="try">
  <div class="wrap">
    <h2 class="h-lg">Try it right here.</h2>
    <p class="lead" style="margin-top:16px">These are real screens from the studio as it is today, in Dark Forest and Light Sand. Tap the glowing areas to move through it, the way you would in the app.</p>
{DEMOS}
    <p class="fine" style="margin-top:22px">Captures from the approved test build. Sample names and projects are test data. Editing tools open in the app, not on this page.</p>
  </div>
</section>

<section class="band" id="assist">
  <div class="wrap">
    <h2 class="h-lg" style="max-width:18ch">Help when you want it. Never in your way.</h2>
    <p class="lead" style="margin-top:20px">The studio is guided, not restricted. Your words stay yours. Assistance is there to save you time, and you choose when to use it.</p>
    <div class="assist">
      <div>
        <h3>Built into the studio</h3>
        <p style="margin-top:8px">{READY.replace('chip-st','chip-st dark-chip')}</p>
        <ul><li><b>Smart Cut</b> finds pauses and ums and takes them out.</li><li><b>Captions</b> written from what you said, ready to correct.</li><li><b>A teleprompter that follows your voice.</b></li><li><b>Voice cleaner</b> for clearer sound.</li></ul>
      </div>
      <div>
        <h3>Studio AI</h3>
        <p style="margin-top:8px">{STAGED.replace('chip-st s3','chip-st s3 dark-chip')}</p>
        <ul><li><b>Write with AI:</b> develop words for your message.</li><li><b>Capture your thoughts:</b> speak freely and keep your ideas.</li><li><b>Understand your content:</b> find the main ideas.</li><li>It asks before anything leaves your device, and sends only the text you choose.</li></ul>
        <p class="fine" style="margin-top:14px">Studio AI is being tested with a small invited group. We'll say clearly when it opens and what is included.</p>
      </div>
    </div>
  </div>
</section>

<section class="band" style="padding-top:0">
  <div class="wrap">
    <div class="row" style="justify-content:space-between;align-items:end">
      <h2 class="h-lg">Forest by night. Sand by day.</h2>
      <div class="row" role="group" aria-label="Choose a look"><button class="btn btn-primary btn-sm" id="look-dark" aria-pressed="true">Dark Forest</button><button class="btn btn-quiet btn-sm" id="look-light" aria-pressed="false">Light Sand</button></div>
    </div>
    <div class="mac" style="margin-top:34px"><img id="look-img" src="{IMG}mac-home-home-dark.webp" alt="Mac home in the Dark Forest look" loading="lazy"></div>
  </div>
</section>

<section class="band" id="who" style="background:var(--bar)">
  <div class="wrap">
    <h2 class="h-lg" style="max-width:18ch">Made for people who are their own media team.</h2>
    <p class="lead" style="margin-top:20px">It began with pastors and missionaries. It works for anyone with something worth saying.</p>
    <div class="aud7">{cards}</div>
  </div>
</section>

{founder()}

<section class="band" id="pricing">
  <div class="wrap">
    <h2 class="h-lg">One subscription for the studio.</h2>
    <p class="lead" style="margin-top:20px">At launch you can try the studio free for 7 days. One subscription covers iPhone, iPad and Mac.</p>
    <div class="price">
      <div class="plan best">
        <h3>Yearly</h3>
        <div class="amt">$99.99 <small>a year</small></div>
        <p class="fine">About $8.33 a month. 7 days free first.</p>
        <ul class="incl"><li>Video, Teleprompter, Photo and Audio</li><li>Slides on Mac</li><li>Smart Cut and captions</li><li>No watermark</li></ul>
      </div>
      <div class="plan">
        <h3>Monthly</h3>
        <div class="amt">$9.99 <small>a month</small></div>
        <p class="fine">7 days free first. Cancel any time in your Apple account settings.</p>
        <p class="fine">Prices in US dollars. The App Store will show the price in your own currency.</p>
      </div>
    </div>
    <p class="prelaunch"><b>Not on sale yet.</b> These are the planned launch prices. The final price is the one shown in the App Store on the day it opens.</p>
  </div>
</section>

<section class="band" id="faq" style="padding-top:0">
  <div class="wrap">
    <h2 class="h-lg">Questions</h2>
    <div class="faq">
      <details><summary>Can I download it today?</summary><p>Not yet. The studio is in final testing and is not on the App Store. Join the launch list and we'll email you the day it opens.</p></details>
      <details><summary>Which devices will it work on?</summary><p>iPhone and iPad on iOS 26 or later, and Mac on macOS 26 or later. There is no Android or Windows version.</p></details>
      <details><summary>Do my projects sync between my devices?</summary><p>Not at launch. Your projects stay on the device you made them on, in a folder you choose. My Thoughts and Connected Projects are kept on each device separately. One subscription still unlocks the studio on each of your Apple devices.</p></details>
      <details><summary>Is AI included?</summary><p>Some help is built into the studio: Smart Cut, captions and the teleprompter that follows your voice. Studio AI, which uses an online service, is being tested with a small invited group and will arrive in stages. We'll say clearly when it opens and what is included.</p></details>
      <details><summary>Is this only for Christians?</summary><p>No. It was built by a missionary, and pastors and missionaries are who we're building for first, but the studio is for anyone with something to say.</p></details>
      <details><summary>Where are my videos stored?</summary><p>On your device, in a folder you choose. There is no advertising and no tracking. The privacy page has the details.</p></details>
      <details><summary>Is my subscription a donation?</summary><p>No. It's an app purchase and it is not tax-deductible.</p></details>
      <details><summary>How do I get help?</summary><p>Write to us from the <a class="link" href="/support/">Support page</a> and a real person answers.</p></details>
    </div>
  </div>
</section>
{signup()}</main>
"""
    return head("Transformation Studio — Your message matters. Make it reach further.",
                "One connected place to capture, develop, create, connect and multiply your message. For iPhone, iPad and Mac. In final testing: join the launch list.",
                "/", demos=True) + nav(True) + body + footer(True)


COMMON_NOT = ["It doesn't livestream.", "It isn't on Android or Windows.", "It doesn't post to your social accounts for you. You share from the studio.", "Your projects don't sync between devices at launch."]

PAGES = {
    "pastors": dict(
        title="Transformation Studio for pastors and churches",
        desc="Turn one message into the short videos, posts and slides your people see all week, without a media team. In final testing.",
        h1="Sunday's message, still working on Wednesday.",
        lead="You spent hours preparing it. Then Sunday is over. Transformation Studio helps you turn that one message into the short videos, posts and slides your people see all week, without a media team.",
        img="iphone-dark-03-prompter.webp", alt="Teleprompter on iPhone",
        h2="Most churches don't have a media team. They have you.",
        p2="In a small church the person who preaches is often the person who films, edits and posts.",
        checks=[("No timeline to learn.", "Record, edit, captions, share."), ("Your words stay yours.", "You write them. The studio helps you deliver them."), ("One subscription.", "Not a teleprompter app plus an editor plus a captions app."), ("Works where you are.", "On your iPhone, your iPad or your Mac.")],
        weekh="One message. One week. Five pieces.",
        week=[("k-audio", "Monday", "Catch the thought", "Record a voice note while it's fresh and get the words written out."), ("k-script", "Tuesday", "Write the 60 seconds", "Turn the main point into a short script. See your reading time before you film."), ("k-video", "Wednesday", "Film the midweek word", "Script by the lens. Smart Cut takes out the pauses. Captions on."), ("k-photo", "Friday", "Make the invite", "A photo or collage with the text on it, sized for a post."), ("k-slides", "Sunday", "Present from your Mac", "Build the slides for the talk and present them.")],
        extra_h="Your words. Your voice.",
        extra_p="This is not a tool that writes the sermon for you. It is for saying what you've already prayed over and prepared, clearly, to more people. Any AI help is optional, and you choose when to use it.",
        nots=["It doesn't livestream your service.", "It doesn't run lyrics and slides for the worship team.", "It doesn't cut clips automatically out of a full-length sermon recording.", "It isn't on Android or Windows."],
    ),
    "missionaries": dict(
        title="Transformation Studio for missionaries and ministries",
        desc="Make a short, clear update your partners will actually watch, from your phone, wherever you serve. In final testing.",
        h1="An update your partners will actually watch.",
        lead="The people who pray for you and give to your work want to see it. Transformation Studio helps you film a short, clear update, caption it and send it, from your phone, wherever you serve.",
        img="iphone-dark-02-film.webp", alt="Video on iPhone",
        h2="You're the missionary, the writer and the film crew.",
        p2="Keeping partners close matters, and it usually falls to you after everything else is done.",
        checks=[("Say it without notes.", "Your script scrolls beside the lens."), ("Captions for silent viewers.", "Many people watch with the sound off."), ("One place for the story.", "The video, the photos and the words stay together."), ("Stored on your device.", "Your recordings stay with you.")],
        weekh="One update, made in an afternoon.",
        week=[("k-audio", "First", "Say what happened", "Record a voice note and get the words written out."), ("k-script", "Then", "Trim it to a minute", "Shape a short script and check the reading time."), ("k-video", "Film", "One take by the lens", "Record with your script, cut the pauses, add captions."), ("k-photo", "Add", "A photo for the email", "One picture or a collage with a line of text."), ("k-video", "Send", "Share in the right shape", "Save it or share it, sized for where it's going.")],
        extra_h="A tool, not a fundraiser.",
        extra_p="Transformation Studio helps you tell your own story well. It is a paid app. It does not raise support for you, and it is not a giving platform.",
        nots=["It doesn't send email newsletters.", "It doesn't process gifts or donations.", "It isn't on Android or Windows.", "Your projects don't sync between devices at launch."],
    ),
    "creators": dict(
        title="Transformation Studio for content creators",
        desc="Keep the idea, the script, the video and the picture post in one connected place. In final testing.",
        h1="Make more from every idea.",
        lead="You are the writer, the camera, the editor and the designer. Transformation Studio keeps all of it in one place, from the first note to the finished post.",
        img="iphone-08-captions.webp", alt="Captions on a video",
        h2="The work isn't the hard part. The hand-offs are.",
        p2="Every export, import and re-crop between apps is time you don't get back.",
        checks=[("Script to camera.", "Write it, then read it beside the lens."), ("Clean cuts fast.", "Smart Cut takes out pauses and ums."), ("Captions in your style.", "Pick a look and correct any word."), ("Right shape first time.", "Reel, story, post or teaching.")],
        weekh="One idea, carried all the way.",
        week=[("k-audio", "Idea", "Catch it", "Say it into a voice note before it goes."), ("k-script", "Words", "Script it", "Tighten it and check the reading time."), ("k-video", "Film", "Record it", "Script by the lens, then cut and caption."), ("k-photo", "Picture", "Design it", "A photo or collage to go with it."), ("k-video", "Out", "Share it", "Sized for where it's going.")],
        extra_h="Guided, not restricted.", extra_p="The studio shows you the next step without taking the controls away. Powerful, not complicated.",
        nots=COMMON_NOT,
    ),
    "entrepreneurs": dict(
        title="Transformation Studio for entrepreneurs",
        desc="Explain what you do on camera, clearly and in your own voice, without hiring a production team. In final testing.",
        h1="Explain what you do, in your own voice.",
        lead="People buy from people they understand. Transformation Studio helps you say it clearly on camera, add captions and share it, without hiring a production team.",
        img="iphone-dark-03-prompter.webp", alt="Teleprompter on iPhone",
        h2="You know your business. Saying it to a camera is another skill.",
        p2="A script beside the lens makes it much easier.",
        checks=[("Know your length.", "See how long the script takes to say before you record."), ("Look at the customer.", "The words scroll by the lens."), ("Tidy without an editor.", "Pauses out, captions on."), ("One subscription.", "Video, teleprompter, photo and audio together.")],
        weekh="From a point to a post.",
        week=[("k-script", "Write", "One clear point", "A short script, with its reading time."), ("k-video", "Film", "One take", "Read it by the lens."), ("k-video", "Tidy", "Cut and caption", "Smart Cut, then captions."), ("k-photo", "Design", "A picture to match", "Text on a photo or a collage."), ("k-slides", "Present", "Slides on Mac", "Build a deck and present it.")],
        extra_h="Your words stay yours.", extra_p="The studio helps you deliver what you already know. Any AI help is optional, and you choose when to use it.",
        nots=COMMON_NOT,
    ),
    "coaches": dict(
        title="Transformation Studio for coaches",
        desc="Record a teaching point once and turn it into short videos and posts for the week. In final testing.",
        h1="Teach it once. Share it all week.",
        lead="The best thing you said this week was probably said to one person. Transformation Studio helps you record it properly and get it in front of everyone you coach.",
        img="iphone-dark-05-voice.webp", alt="Audio on iPhone",
        h2="Good coaching gets repeated. Make the repeat easier.",
        p2="Record the point once, clearly, and send people the video.",
        checks=[("Start with your voice.", "Record a note and get the words written out."), ("Turn it into a script.", "Then read it beside the lens."), ("Captions on.", "So it lands with the sound off."), ("Keep the series together.", "Everything for one topic in one place.")],
        weekh="One teaching point, five uses.",
        week=[("k-audio", "Note", "Say it", "A voice note, written out."), ("k-script", "Script", "Shape it", "A minute, with reading time."), ("k-video", "Video", "Film it", "By the lens, cut and captioned."), ("k-photo", "Post", "Quote it", "One line on a photo."), ("k-slides", "Session", "Present it", "Slides on Mac.")],
        extra_h="Guided, not restricted.", extra_p="You don't need to learn a timeline. The studio shows you the next step.",
        nots=COMMON_NOT,
    ),
    "educators": dict(
        title="Transformation Studio for educators",
        desc="Record a short, clear lesson with captions that students can watch again. In final testing.",
        h1="Lessons they can watch again.",
        lead="A short, clear recording lets a student go back over the part they missed. Transformation Studio helps you script it, record it and caption it without a studio.",
        img="mac-slides-editor-dark.webp", alt="Slides editor on Mac", mac=True,
        h2="You already know how to explain it.",
        p2="The studio handles the recording, the tidy-up and the captions.",
        checks=[("Script and timing.", "Know how long the explanation runs."), ("Captions for every learner.", "Correct any word before you share."), ("Slides on Mac.", "Build the deck and present it."), ("Audio written out.", "Turn a recording into text you can copy.")],
        weekh="From lesson plan to recording.",
        week=[("k-script", "Plan", "Write the explanation", "With its reading time."), ("k-slides", "Slides", "Build the deck", "On your Mac."), ("k-video", "Record", "Film the lesson", "Script by the lens."), ("k-video", "Tidy", "Cut and caption", "Pauses out, words on screen."), ("k-audio", "Notes", "Words written out", "From the recording.")],
        extra_h="Powerful, not complicated.", extra_p="Four steps: record, edit, captions, share.",
        nots=COMMON_NOT + ["It isn't a learning platform. It makes the recording; you share it where your students are."],
    ),
    "speakers": dict(
        title="Transformation Studio for speakers",
        desc="Rehearse with a teleprompter, record the talk, and reuse it as short videos, posts and slides. In final testing.",
        h1="Rehearse it. Record it. Reuse it.",
        lead="A talk takes weeks to prepare and an evening to give. Transformation Studio helps you rehearse it, record it and keep using it afterwards.",
        img="iphone-dark-03-prompter.webp", alt="Teleprompter on iPhone",
        h2="The talk shouldn't end when you leave the stage.",
        p2="Short pieces from the same message keep it working.",
        checks=[("Rehearse to time.", "Reading time on every script."), ("Speed, size and marks.", "Set the teleprompter the way you read."), ("Record the short version.", "One clear point to camera."), ("Slides on Mac.", "Build and present.")],
        weekh="One talk, kept working.",
        week=[("k-script", "Before", "Rehearse", "Teleprompter with timing."), ("k-slides", "On the day", "Present", "Slides on Mac."), ("k-video", "After", "Record the point", "A minute to camera."), ("k-video", "Then", "Cut and caption", "Ready to share."), ("k-photo", "And", "The quote", "One line on a photo.")],
        extra_h="Your words stay yours.", extra_p="The studio helps you deliver them. Any AI help is optional, and you choose when to use it.",
        nots=COMMON_NOT,
    ),
}


def audience(slug, name, k):
    d = PAGES[slug]
    colour = {"k-script": "var(--script)", "k-slides": "var(--slides)", "k-video": "var(--video)", "k-photo": "var(--photo)", "k-audio": "var(--audio)"}[k]
    device = (f'<div class="mac" style="margin-bottom:-4%"><img src="{IMG}{d["img"]}" alt="{d["alt"]}"></div>' if d.get("mac")
              else f'<div class="phone"><img src="{IMG}{d["img"]}" alt="{d["alt"]}"></div>')
    checks = "".join(f"<li><b>{a}</b> {b}</li>" for a, b in d["checks"])
    week = "".join(f'<article class="day {c}"><small>{s}</small><h3>{h}</h3><p>{p}</p></article>' for c, s, h, p in d["week"])
    nots = "".join(f"<li>{n}</li>" for n in d["nots"])
    try_it = ""
    if slug in PHONE_DEMO:
        try_it = f"""<section class="band" id="try">
  <div class="wrap">
    <h2 class="h-lg">Try it right here.</h2>
    <p class="lead" style="margin-top:16px">These are real screens from the studio as it is today, in Dark Forest and Light Sand. Tap the glowing areas to move through it, the way you would in the app.</p>
{PHONE_DEMO[slug]}
    <p class="fine" style="margin-top:22px">Captures from the approved test build. Sample names and projects are test data. Editing tools open in the app, not on this page.</p>
  </div>
</section>

"""
    others = "".join(f'<a href="/{s}/" style="display:inline">{n}</a> · ' for s, n, _, _ in AUDIENCES if s != slug)
    body = f"""<main id="main">
<section class="aud-hero">
  <div class="wrap">
    <div class="block {k}">
      <div style="padding-bottom:50px">
        <p style="font-weight:700;margin:0 0 14px">For {name.lower()}</p>
        <h1 class="h-xl" style="font-size:clamp(40px,6.4vw,84px)">{d["h1"]}</h1>
        <p class="lead">{d["lead"]}</p>
        <div class="row" style="margin-top:28px"><a class="btn btn-ink" href="#join">Join the launch list</a><a class="btn" style="border:2px solid var(--on-accent)" href="#week">See how it fits</a></div>
        <p style="margin-top:18px;font-weight:600;font-size:14.5px">In final testing. Not yet on the App Store.</p>
      </div>
      {device}
    </div>
  </div>
</section>

<section class="band">
  <div class="wrap two">
    <div><h2 class="h-lg">{d["h2"]}</h2><p class="lead" style="margin-top:20px">{d["p2"]}</p></div>
    <ul class="checks {k}">{checks}</ul>
  </div>
</section>

<section class="band" id="week" style="background:var(--bar)">
  <div class="wrap">
    <h2 class="h-lg">{d["weekh"]}</h2>
    <p class="lead" style="margin-top:20px">An example built only from what the studio does in testing today.</p>
    <div class="week">{week}</div>
  </div>
</section>

{try_it}<section class="band">
  <div class="wrap two flip">
    <div class="mac"><img src="{IMG}mac-connected-projects-dark.webp" alt="Connected Projects on Mac" loading="lazy"></div>
    <div>
      <h2 class="h-lg">Keep the whole message together.</h2>
      <p class="lead" style="margin-top:20px">A Connected Project holds the video, the script, the photos, the audio and the thought that started it. When you come back to it, it's all still there.</p>
      <p style="margin-top:16px"><span class="chip-st s2 dark-chip">Coming at launch</span></p>
    </div>
  </div>
</section>

<section class="band" style="padding-top:0">
  <div class="wrap two">
    <div><h2 class="h-lg">{d["extra_h"]}</h2><p class="lead" style="margin-top:20px">{d["extra_p"]}</p></div>
    <div class="honest"><h3>What it doesn't do</h3><ul>{nots}</ul></div>
  </div>
</section>
{signup(colour, "Join the launch list. One email on launch day.", "Ready when the App Store opens.", "em-" + slug)}
<section class="band" style="padding-top:0"><div class="wrap"><p class="fine">Also for: {others}<a href="/" style="display:inline">everyone with a message</a></p></div></section>
</main>
"""
    return head(d["title"], d["desc"], f"/{slug}/") + nav(False) + body + footer(False)


def main():
    (SITE / "index.html").write_text(home(), encoding="utf-8")
    for slug, name, k, _ in AUDIENCES:
        out = SITE / slug
        out.mkdir(exist_ok=True)
        (out / "index.html").write_text(audience(slug, name, k), encoding="utf-8")
    print("wrote index.html and", len(AUDIENCES), "audience pages")


if __name__ == "__main__":
    main()

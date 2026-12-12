#!/usr/bin/env python3
"""Carry the live homepage's interactive phone and Mac demos into the new pages.

Reads the approved homepage and stylesheet from the main branch (git show), keeps
the four demo sections exactly as they are, and writes:
  tools/partials/live-demos.html   the markup, wrapped in <div class="lv">
  site/assets/css/live-demos.css   site.css with every rule scoped to .lv
The demos keep using the existing /assets/js/site.js unchanged.
Run before build_growth_pages.py:  python3 tools/build_live_demos.py
"""
import re, subprocess, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
def show(p): return subprocess.check_output(["git", "show", "main:" + p], cwd=ROOT, text=True)

# Class names both stylesheets use: renamed inside the demos so neither restyles the other.
CLASH = ["band", "flip", "lead", "mac", "phone", "play", "sheet", "sm", "step", "steps", "wrap"]
def rename_css(css):
    for c in CLASH: css = re.sub(r"\.%s(?![\w-])" % c, ".lv-" + c, css)
    return css
def rename_html(html):
    def cls(m): return 'class="' + " ".join(("lv-" + c) if c in CLASH else c for c in m.group(1).split()) + '"'
    return re.sub(r'class="([^"]*)"', cls, html)

def scope(css):
    """Prefix every selector with .lv, keeping @media and @keyframes intact."""
    out, i, n = [], 0, len(css)
    def block(start):  # returns index after matching close brace
        d, j = 0, start
        while j < n:
            if css[j] == "{": d += 1
            elif css[j] == "}":
                d -= 1
                if d == 0: return j + 1
            j += 1
        return n
    def rules(text):
        res, k, m = [], 0, len(text)
        while k < m:
            o = text.find("{", k)
            if o < 0: res.append(text[k:]); break
            sel = text[k:o].strip()
            d, j = 0, o
            while j < m:
                if text[j] == "{": d += 1
                elif text[j] == "}":
                    d -= 1
                    if d == 0: break
                j += 1
            body = text[o + 1:j]
            if sel.startswith("@media") or sel.startswith("@supports"):
                res.append(sel + "{" + rules(body) + "}")
            elif sel.startswith("@font-face"):
                pass
            elif sel.startswith("@"):
                res.append(sel + "{" + body + "}")
            else:
                parts = []
                for s in sel.split(","):
                    s = s.strip()
                    if s in ("html",): continue
                    if s in (":root", "body"): parts.append(".lv")
                    elif s == "*": parts.append(".lv,.lv *")
                    else: parts.append(".lv " + s)
                if parts: res.append(",".join(parts) + "{" + body + "}")
            k = j + 1
        return "\n".join(res)
    return rules(re.sub(r"/\*.*?\*/", "", css, flags=re.S))

def main():
    lines = show("site/index.html").split("\n")
    def sec(a, b): return "\n".join(lines[a - 1:b])
    sprite = "\n".join(l for l in lines[38:79] if "<symbol" in l)
    prompter = sec(233, 288)
    prompter = re.sub(r'\n\s*<div class="wrap ai-soon" id="studio-ai">.*?\n</section>', "\n</section>", prompter, flags=re.S)
    html = "\n".join([sec(144, 230), prompter, sec(291, 339), sec(363, 377)])
    assert html.count("<section") == 4 and html.count("</section>") == 4, "demo sections moved on main"
    html = rename_html(html)
    # Two small accessibility repairs that change nothing on screen.
    html = re.sub(r'(<div class="pop" id="pop" role="menu"[^>]*>)(.*?)(</div>\s*$)',
                  lambda m: m.group(1) + m.group(2).replace("<div><svg", '<div role="menuitem"><svg') + m.group(3), html, flags=re.M)
    html = html.replace('class="shchips" role="tablist"', 'class="shchips" role="group"')
    out = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true">' + sprite + "</svg>\n"
           '<div class="lv">\n' + html + "\n</div>\n")
    (ROOT / "tools/partials/live-demos.html").write_text(out)
    css = scope(rename_css(show("site/assets/css/site.css")))
    css = ("/* Built by tools/build_live_demos.py from site.css on main. Do not edit by hand. */\n" + css +
           "\n.lv{background:transparent;overflow-x:clip;font-size:16px}\n")
    (ROOT / "site/assets/css/live-demos.css").write_text(css)
    print("wrote partial (%d bytes) and live-demos.css (%d bytes)" % (len(out), len(css)))

if __name__ == "__main__":
    main()

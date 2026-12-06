"""roadmap.md -> index.html (phone-friendly page for the artifact)."""
import re, html, markdown
md = open("roadmap.md", encoding="utf-8").read()
title = md.splitlines()[0].lstrip("# ").strip()
body = markdown.markdown("\n".join(md.splitlines()[1:]), extensions=["tables", "sane_lists"])
body = re.sub(r"<(p|li|td|th|h2|h3)>", r'<\1 dir="auto">', body)
heads = re.findall(r'<h2 dir="auto">(.*?)</h2>', body)
ids = []
def anchor(m):
    i = f"s{len(ids) + 1}"; ids.append(i)
    return f'<h2 dir="auto" id="{i}">{m.group(1)}</h2>'
body = re.sub(r'<h2 dir="auto">(.*?)</h2>', anchor, body)
body = body.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
nav = "".join(f'<a href="#{i}">{re.sub("<[^>]+>", "", h)}</a>' for i, h in zip(ids, heads))
page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Arabic Stylometrics roadmap</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Noto+Naskh+Arabic:wght@400;600&display=swap" rel="stylesheet">
<style>
/* VOICE: a working memo, plain and exact.
   IDEA: a project notebook page you check on the bus.
   PICTURE: the dated title and a strip of section links; the text itself is the content.
   COLOUR and TYPE: white and near-black, one ink-blue for links; Inter with Noto Naskh for Arabic.
   LAYOUT: one reading column, sections linked from a scrolling strip. */
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#121212);--ink:light-dark(#161616,#ececec);--soft:light-dark(#666,#a5a5a5);--rule:light-dark(#e3e3e3,#2d2d2d);--link:light-dark(#1d4ed8,#8ab4ff);--card:light-dark(#f6f7f9,#1b1b1d)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 Inter,'Noto Naskh Arabic',system-ui,sans-serif;overflow-x:clip}}
.band{{padding:clamp(20px,4vw,48px) max(5vw,16px);max-width:820px;margin:0 auto}}
h1{{font:600 clamp(26px,5vw,36px)/1.15 Inter,sans-serif;margin:0 0 6px;text-wrap:balance}}
.date{{color:var(--soft);margin:0}}
nav{{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--rule);display:flex;gap:8px;overflow-x:auto;padding:8px max(5vw,16px)}}
nav a{{flex:none;color:var(--ink);text-decoration:none;border:1px solid var(--rule);border-radius:999px;padding:6px 12px;font-size:14px;white-space:nowrap}}
nav a:focus-visible{{outline:2px solid var(--link)}}
html{{scroll-padding-top:64px}}
h2{{font:600 21px/1.25 Inter,sans-serif;margin:34px 0 8px;padding-top:12px;border-top:1px solid var(--rule)}}
ul,ol{{padding-inline-start:1.3em}} li{{margin:6px 0}}
li[dir=auto],p[dir=auto]{{unicode-bidi:plaintext}}
code{{font-size:14px;background:var(--card);border-radius:4px;padding:1px 4px;overflow-wrap:anywhere}}
.scroll{{overflow-x:auto;margin:10px 0}}
table{{border-collapse:collapse;font-size:15px}} td,th{{border-bottom:1px solid var(--rule);padding:6px 8px;vertical-align:top;text-align:start}}
td:nth-child(n+2),th:nth-child(n+2){{text-align:right;white-space:nowrap}}
a{{color:var(--link)}}
.foot{{color:var(--soft);font-size:13px}}
</style></head><body>
<header class="band"><h1>Arabic Stylometrics roadmap</h1><p class="date">{html.escape(title.split("(")[-1].rstrip(")"))}</p></header>
<nav aria-label="Sections">{nav}</nav>
<main class="band" style="padding-top:8px">{body}<p class="foot">Mirror of the project document claude/roadmap.md.</p></main>
</body></html>'''
open("index.html", "w", encoding="utf-8").write(page)
print(len(page), len(ids))

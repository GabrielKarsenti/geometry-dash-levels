import base64
import json
import re
import zipfile
from dataclasses import asdict
from pathlib import Path

from markdown import markdown

from fieldnotes import DATA, MEDIA, NOTES, OUT, TIMELINE, TODO, stamp


def page(name):
    return (Path("delivery") / name).read_text()


def convert(s):
    return (
        markdown(s, extensions=["tables"])
        .replace("<table>", '<div class="wrap"><table>')
        .replace("</table>", "</table></div>")
        .replace('<a href="https', '<a target="_blank" rel="noreferrer" href="https')
    )


def img(name):
    return (
        "data:image/webp;base64," + base64.b64encode((MEDIA / (name + ".webp")).read_bytes()).decode()
    )


def source(name):
    s = Path("report", name).read_text().split("\n", 1)[1]
    for f in ["Sample.csv", "Demons.csv", "Research.md", "Demon-study.md"]:
        s = s.replace("](" + f + ")", "](Tideglass-study.zip)")
    return convert(s)


secs = DATA["music"]["sections"]
data = dict(TIMELINE, sections=secs, notes=[dict(asdict(n), video=n.video) for n in NOTES])
items = {
    "CSS": page("style.css"),
    "CODE": page("controls.js"),
    "DATA": json.dumps(data),
    "POSTER": img("evening"),
    "EARLY": img("top-first"),
    "LATE": img("top-final"),
    "VESSEL": img("vessel"),
    "CHAPTERS": "",
    "GRADES": "",
    "IMAGES": "",
    "LIST": "".join(f"<li><b>{a}</b> · {b}</li>" for a, b in TODO),
}
for i, s in enumerate(secs):
    items["CHAPTERS"] += (
        f'<button class="cue"><i></i><span class="name">{s["name"]}</span><time>{stamp(s["start"])}</time></button>'
    )
    items["GRADES"] += (
        f'<tr><th scope="row"><button data-act="{i}">{s["name"]}</button></th><td class="open">Open</td>'
        + "".join(f"<td data-p>{v}</td>" for v in NOTES[i].now)
        + '<td class="open">Open</td><td class="total"></td></tr>'
    )
    for v in ["first", "final", "low", "story"]:
        items["IMAGES"] += (
            f'<template id="art-{v}-{i}"><img src="{img(v + "-" + str(i))}" alt=""></template>'
        )
items["RESEARCH"] = source("Research.md")
items["HARD"] = source("Hard-target.md")
items["DEMONS"] = source("Demon-study.md")
items["RUBRIC"] = convert(
    Path("report/Research.md").read_text().split("## Rubric frozen before construction")[-1]
)
items["STUDY"] = (
    convert(page("study.md"))
    + '<details><summary>Construction, timing and limits of the tests</summary><article class="prose"><p>I used Python to build 60,007 objects in 2,028 groups. The 5,147 triggers include 1,875 moves, 1,108 rotations, 481 pulses, 279 scale changes and 16 camera cues. Low detail retains 35,616 objects. Both settings passed the geometry checks. Of 294 pulse positions, 237 were within 80 ms of a detected attack. The median gap was 15 ms. The model screened 9,408 frames across both settings.</p>'
    + convert(page("tests.md"))
    + "</article></details>"
)
html = (
    page("shell.html")
    .replace('<a class="pdf" href="Tideglass.pdf">', '<a class="pdf" href="#finish">')
    .replace("Print guide", "Checklist")
    .replace('href="Tideglass.pdf"', 'href="#preview"')
    .replace(">Checklist</a></aside>", ">Preview</a></aside>")
)
html = re.sub("@@([A-Z]+)@@", lambda m: items[m[1]], html)
(OUT / "Tideglass.html").write_text(html)
with zipfile.ZipFile(OUT / "Tideglass-study.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for a in Path("report").iterdir():
        z.write(a, a.name)
    for s in [
        "margin12.csv",
        "sensitivity12.csv",
        "flyfinal.csv",
        "arches.csv",
        "steering.csv",
        "swing.csv",
        "projection.txt",
        "TideglassFINAL-audit.json",
        "release-receipt.json",
    ]:
        z.write("checks/" + s, "tests/" + s)

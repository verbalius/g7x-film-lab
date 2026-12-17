#!/usr/bin/env python3
"""Generate index.html, the GitHub Pages site: before/after look explorer,
how the looks were made, sources and credits. Served from the repository root,
so every link is a relative path into this tree."""
from html import escape
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]

REPO = "https://github.com/verbalius/g7x-film-lab"
ORIGINAL = "https://github.com/Nielk74/g7x-film-lab"
# Order on the page: colour negative, slide, black and white, false colour.
ORDER = ["portra400", "gold200", "ektar100", "pro400h", "kodachrome64", "trix400", "hp5plus400", "infraredcolor"]
FOTUFILM = "https://github.com/DhaliwalX/fotufilm-engine/tree/3a789c436716c902654f248166ebb4f580611146"


SUMMARY = {
    "portra400": "Soft contrast, natural warm skin and gentle colour.",
    "gold200": "Warm, lively daylight colour with a golden lean.",
    "ektar100": "Vivid, saturated colour and higher contrast.",
    "pro400h": "Neutral greys, airy tones and gentle shadow colour.",
    "trix400": "Black and white with classic film tone.",
    "hp5plus400": "Black and white, softer than Tri-X, with darker reds and lighter blues.",
    "infraredcolor": "False colour: foliage turns red and blues turn teal. Worked out from visible light, not real infrared.",
    "hp5plus400plus": "Graded: punchier black and white with deeper blacks and brighter highlights.",
    "infraredcolorplus": "Graded: stronger false colour with vivid red foliage, blue-teal skies and more contrast.",
    "kodachrome64": "Slide-film contrast with deep blacks and saturated reds.",
    "portra400plus": "Graded: warm, creamy highlights, gentle contrast, natural skin and softened greens.",
    "gold200plus": "Graded: sunny golden warmth, richer yellows and softer blues.",
    "ektar100plus": "Graded: Ektar's vivid colour with more contrast, richer reds and blues, and cool shadows.",
    "pro400hplus": "Graded: airy, bright pastels with cool mint shadows.",
    "kodachrome64plus": "Graded: brighter, with rich reds, deep blues and warm highlights.",
}


def summary(look):
    """The look's one-line description; the page explains the + looks once, so drop the prefix."""
    text = SUMMARY[look["id"]].removeprefix("Graded: ")
    return text[0].upper() + text[1:]


def main():
    looks = json.loads((ROOT / "research/bake-manifest.json").read_text())["looks"]
    looks.sort(key=lambda x: (ORDER.index(x.get("stock", x["id"])), "stock" in x))
    sources = json.loads((ROOT / "research/example-sources.json").read_text())["images"]
    sources.sort(key=lambda x: {"main": 0, "colour": 1}.get(x["role"], 2))
    data = {
        "looks": [{"id": x["id"], "name": x["name"], "summary": summary(x)} for x in looks],
        "photos": [{"id": x["id"], "name": x["name"],
                    "file": x["path"]} for x in sources],
    }
    for look in looks:
        for photo in sources:
            assert (ROOT / f"examples/rendered/{look['id']}/{photo['id']}.jpg").exists()
    cards = "".join(f'''<article class="look"><h3>{escape(x["name"])}</h3><p>{escape(summary(x))}</p>
<p class="files"><a href="{x["pf3"]}" download>{x["filename"]}</a><a href="{x["cube"]}" download>{Path(x["cube"]).name}</a></p></article>'''
                    for x in looks)
    html = TEMPLATE.replace("@@CARDS@@", cards).replace("@@DATA@@", json.dumps(data)) \
        .replace("@@REPO@@", REPO).replace("@@ORIGINAL@@", ORIGINAL).replace("@@FOTUFILM@@", FOTUFILM) \
        .replace("@@COUNT@@", str(len(looks)))
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    (ROOT / ".nojekyll").write_text("")
    print("Wrote index.html with", len(looks), "looks and", len(sources), "photos")


TEMPLATE = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>G7X Film Lab: film looks for the Canon G7 X Mark III</title>
<meta name="description" content="Film-inspired Picture Styles and LUTs for the Canon G7 X Mark III, with before/after comparisons on real G7 X III RAW files.">
<style>
:root{color-scheme:dark;--bg:#262626;--ink:#ededed;--soft:#cfcfcf;--muted:#a8a8a8;--line:#464646;--card:#323232;--raised:#3b3b3b;--accent:#f0a070}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--accent)}main{max-width:1180px;margin:0 auto;padding:28px 20px 60px}
header{display:flex;justify-content:space-between;align-items:baseline;gap:16px;flex-wrap:wrap}
.eyebrow{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
h1{font-size:clamp(30px,4vw,46px);line-height:1.1;margin:.2em 0 .3em}h2{font-size:26px;margin:56px 0 12px}h3{margin:0 0 6px;font-size:18px}
.lead{font-size:19px;max-width:760px;color:var(--soft);margin:0}
nav{display:flex;flex-wrap:wrap;gap:4px 18px}nav a{text-decoration:none;font-weight:600}
.controls{display:grid;grid-template-columns:minmax(0,1fr) 44px minmax(0,1fr) minmax(0,1fr);gap:12px;align-items:end;max-width:900px;margin:26px 0 12px}
label{display:flex;flex-direction:column;font-size:13px;color:var(--muted);gap:4px}
select,.swap{height:44px;margin:0;border:1px solid var(--line);border-radius:8px;background-color:var(--card);color:var(--ink);font:inherit;font-size:16px;cursor:pointer}
select{-webkit-appearance:none;appearance:none;width:100%;padding:0 34px 0 12px;text-overflow:ellipsis;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' fill='none' stroke='%23a8a8a8' stroke-width='2'%3E%3Cpath d='M1 1l5 5 5-5'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 12px center}
.swap{width:44px;padding:0;display:grid;place-items:center}.swap svg{width:20px;height:20px;display:block}
select:hover,.swap:hover{border-color:var(--muted)}.swap:active{background-color:var(--raised)}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.compare{position:relative;overflow:hidden;border-radius:10px;background:#111;width:fit-content;max-width:100%;margin:0 auto;touch-action:none;cursor:ew-resize;user-select:none;--split:50%}
.compare img{display:block;max-width:100%;max-height:80vh;width:auto;height:auto;pointer-events:none}
.compare .before{position:absolute;inset:0;clip-path:inset(0 calc(100% - var(--split)) 0 0)}
.compare .before img{width:100%;height:100%;object-fit:cover}
.handle{position:absolute;top:0;bottom:0;left:var(--split);width:2px;background:#fff;box-shadow:0 0 8px rgba(0,0,0,.5);transform:translateX(-1px)}
.handle::after{content:"\\2194";position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:38px;height:38px;border-radius:50%;background:#fff;color:#222;display:grid;place-items:center;font-size:18px;box-shadow:0 1px 6px rgba(0,0,0,.4)}
.tag{position:absolute;top:12px;padding:3px 10px;border-radius:20px;background:rgba(0,0,0,.55);color:#fff;font-size:13px}
.tag.left{left:12px}.tag.right{right:12px}
.loading{position:absolute;bottom:12px;left:50%;transform:translateX(-50%);color:#fff;font-size:13px;background:rgba(0,0,0,.55);padding:3px 10px;border-radius:20px;display:none}
.caption{color:var(--muted);font-size:14px;margin:8px 0 0}#summary{font-size:17px;margin:12px 0 0;display:grid;gap:2px;color:var(--soft)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
.look{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px}
.look p{margin:0 0 10px;font-size:15px;color:var(--soft)}.files a{margin-right:12px;font-size:14px}
.steps{counter-reset:s;padding:0;list-style:none}.steps li{counter-increment:s;margin:0 0 14px;padding-left:44px;position:relative;max-width:860px}
.steps li::before{content:counter(s);position:absolute;left:0;top:0;width:30px;height:30px;border-radius:50%;background:var(--ink);color:var(--bg);display:grid;place-items:center;font-size:14px;font-weight:700}
table{border-collapse:collapse;width:100%;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;font-size:15px}
th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}th{background:var(--raised);font-size:13px;text-transform:uppercase;letter-spacing:.04em}
.note ul{margin:6px 0 10px;padding-left:20px}.note{background:var(--card);border-radius:10px;padding:14px 16px;max-width:860px}
footer{margin-top:56px;padding-top:18px;border-top:1px solid var(--line);color:var(--muted);font-size:14px}
@media(max-width:640px){.controls{grid-template-columns:minmax(0,1fr) 44px}.controls label{grid-column:1}.swap{grid-column:2;grid-row:1/3;align-self:center;margin-top:20px}.swap svg{transform:rotate(90deg)}.controls .photo{grid-column:1/-1}}
</style></head><body><main>
<header><div><div class="eyebrow">G7X Film Lab</div><h1>Film looks for the Canon G7 X Mark III</h1>
<p class="lead">@@COUNT@@ looks based on colour negative, slide and black and white film, plus false-colour infrared. Load them on the camera as Picture Styles, or use the matching LUTs in your editor.</p></div>
<nav><a href="#looks">Looks</a><a href="#how">How it was made</a><a href="#sources">Sources</a><a href="@@REPO@@">GitHub</a></nav></header>

<div class="controls"><label>Left side<select id="left"></select></label><button type="button" class="swap" id="swap" aria-label="Swap left and right sides" title="Swap sides"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7h13M12.5 3.5 16 7l-3.500 3.500M17 13H4M7.500 9.500 4 13l3.500 3.500"/></svg></button><label>Right side<select id="right"></select></label><label class="photo">Photo<select id="photo"></select></label></div>
<div class="compare" id="compare" role="slider" tabindex="0" aria-label="Split position between the left and right versions" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50">
<img id="after" alt=""><div class="before"><img id="before" alt=""></div>
<div class="handle"></div><span class="tag left" id="leftTag"></span><span class="tag right" id="rightTag"></span><span class="loading" id="loading">Loading…</span></div>
<div id="summary" aria-live="polite"></div>
<p class="caption">Drag across the photo or use the arrow keys. “Original” is the camera's default Standard style. All photos were taken on a G7 X Mark III.</p>

<h2 id="looks">The looks</h2>
<p>The plain looks stay close to a natural photo. The <strong>+</strong> versions are stronger, with more of the film's contrast and extra colour styling. Each look has a Picture Style for the camera (<code>.PF3</code>) and a LUT for photo and video editors (<code>.cube</code>). The camera holds three at a time: see the <a href="@@REPO@@/blob/main/docs/INSTALL.md">installation guide</a>.</p>
<div class="grid">@@CARDS@@</div>

<h2 id="how">How it was made</h2>
<ol class="steps">
<li><strong>Start with a film model.</strong> <a href="@@FOTUFILM@@">Fotufilm</a> simulates how each film responds to light, using data digitised from manufacturer datasheets. Infrared Color is the exception: it is a creative film model with no datasheet.</li>
<li><strong>Fit it to the camera.</strong> A photo from the camera is already processed, so applying the full film response would add contrast twice. Each look is adjusted for that, and the plain looks keep greys neutral.</li>
<li><strong>Style the + versions.</strong> These keep more of the film's contrast, then get hand-tuned brightness and, for the colour films, colour. The settings are fixed, so every photo gets the same treatment.</li>
<li><strong>Save and check.</strong> Each look becomes a LUT and a Picture Style with camera sharpness 5. Both are compared with the film model, and greys are checked for smooth steps.</li>
</ol>
<div class="note"><strong>Good to know</strong>
<ul>
<li>These looks are inspired by film. They are not measured matches to a particular roll, lab or scanner.</li>
<li>Grain and the glow around highlights are not included, because a LUT cannot store them.</li>
<li>The camera records no infrared light, so the infrared looks work from visible colour.</li>
<li>Portra 400, Gold 200, Ektar 100, Pro 400H and Tri-X 400 passed Canon's own file and camera-compiler checks. The other looks have not been through them.</li>
</ul>
<a href="@@REPO@@/blob/main/docs/FILM_MODELS.md">Full method and limits</a> · <a href="@@REPO@@/blob/main/docs/VALIDATION.md">What was tested</a></div>

<h2 id="sources">Sources and credits</h2>
<table><thead><tr><th>Source</th><th>Used for</th></tr></thead><tbody>
<tr><td><a href="@@ORIGINAL@@">Nielk74/g7x-film-lab</a>, the original project</td><td>The first five looks, the tools that build them and the installation guide. This project is a fork that adds more films, the + versions, new example photos and this page.</td></tr>
<tr><td><a href="@@FOTUFILM@@">Fotufilm engine</a>, © 2026 MUAStudio Inc., <a href="https://fotufilm.com">fotufilm.com</a></td><td>The film model and film data, under CC BY-SA 4.0</td></tr>
<tr><td>Kodak, Fujifilm and Ilford datasheets</td><td>The published film data that Fotufilm digitised (not redistributed here)</td></tr>
<tr><td><a href="https://github.com/LvClFER/Lut-to-Canon-Picture-Style">Style Studio format research</a></td><td>Understanding Canon's PF3 file format (the code here is independent)</td></tr>
<tr><td>DPReview (dpreview.com)</td><td>A G7 X Mark III studio photo, used to reproduce the Canon Standard style for “Original” (not redistributed)</td></tr>
<tr><td>Repository owner</td><td>All example photos</td></tr>
</tbody></table>
<p><a href="@@REPO@@/blob/main/README.md">README</a> · <a href="@@REPO@@/blob/main/examples/source/CREDITS.md">Photo credits</a> · <a href="@@REPO@@/blob/main/DATA-LICENSE.md">Data licence</a> · <a href="@@REPO@@/blob/main/docs/BUILD.md">Build it yourself</a></p>

<footer>Not affiliated with Canon, Kodak, Fujifilm, Ilford, Fotufilm or DPReview. Film profile data and derived LUT/PF3 files: CC BY-SA 4.0. Code: MIT.</footer>
</main><script>
const data=@@DATA@@;
const $=id=>document.getElementById(id), left=$('left'), right=$('right'), photo=$('photo'), box=$('compare');
const ORIGINAL={id:'original',name:'Original',option:'Original (Canon Standard)',summary:"The camera's default Canon Standard."};
const versions=[ORIGINAL,...data.looks], version=id=>versions.find(x=>x.id===id);
for(const side of [left,right])for(const x of versions)side.append(new Option(x.option||x.name,x.id));
for(const x of data.photos)photo.append(new Option(x.name,x.id));
const params=new URLSearchParams(location.hash.slice(1));
// "look" is the older link format: that look against the original.
const pick=(select,value,fallback)=>{select.value=[...select.options].some(o=>o.value===value)?value:fallback};
pick(left,params.get('left'),ORIGINAL.id);pick(right,params.get('right')||params.get('look'),data.looks[0].id);pick(photo,params.get('photo'),data.photos[0].id);
const file=(v,p)=>v===ORIGINAL?`examples/standard/${p.id}.jpg`:`examples/rendered/${v.id}/${p.id}.jpg`;
let request=0;
function show(){const l=version(left.value),r=version(right.value),p=data.photos.find(x=>x.id===photo.value),current=++request;
 $('loading').style.display='block';let n=2;const done=()=>{if(current===request&&--n===0)$('loading').style.display='none'};
 for(const [id,v] of [['before',l],['after',r]]){const img=$(id);img.onload=img.onerror=done;img.src=file(v,p);img.alt=`${p.name}: ${v.name}`}
 $('leftTag').textContent=l.name;$('rightTag').textContent=r.name;
 $('summary').replaceChildren(...[...new Set([l,r])].filter(v=>v!==ORIGINAL).map(v=>{const d=document.createElement('div'),b=document.createElement('strong');b.textContent=v.name+': ';d.append(b,v.summary);return d}));
 history.replaceState(null,'',`#left=${l.id}&right=${r.id}&photo=${p.id}`)}
let split=50;
function setSplit(v){v=split=Math.max(0,Math.min(100,v));box.style.setProperty('--split',v+'%');box.setAttribute('aria-valuenow',Math.round(v))}
function fromEvent(e){const r=box.getBoundingClientRect();setSplit((e.clientX-r.left)/r.width*100)}
box.addEventListener('pointerdown',e=>{box.setPointerCapture(e.pointerId);fromEvent(e)});
box.addEventListener('pointermove',e=>{if(e.buttons||e.pointerType==='touch')fromEvent(e)});
box.addEventListener('keydown',e=>{const v=split;
 if(e.key==='ArrowLeft'){setSplit(v-5);e.preventDefault()}if(e.key==='ArrowRight'){setSplit(v+5);e.preventDefault()}});
for(const x of [left,right,photo])x.addEventListener('change',show);
$('swap').addEventListener('click',()=>{[left.value,right.value]=[right.value,left.value];show()});show();
</script></body></html>
'''

if __name__ == "__main__":
    main()

#!/usr/bin/env node
/* Print one local, script-free HTML poster with Chromium. All sizes are physical. */
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const {createRequire} = require("node:module");
const {parseArgs} = require("node:util");
const {spawnSync} = require("node:child_process");

function inspect([width, height, minPt, minDpi]) {
  const problems = [], images = [], fonts = [];
  const posters = document.querySelectorAll("main.poster");
  if (posters.length !== 1) throw Error("expected exactly one main.poster");
  const poster = posters[0];
  const bounds = poster.getBoundingClientRect();
  const fail = (test, msg) => { if (test) problems.push(msg); };
  const what = el => el.id || el.getAttribute("alt") || el.textContent.trim().slice(0, 36) || el.tagName;
  const outside = (rect, parent) => rect.left < parent.left - 1 || rect.top < parent.top - 1 ||
    rect.bottom > parent.bottom + 1 || rect.right > parent.right + 1;
  fail(Math.abs(bounds.top) > 1 || Math.abs(bounds.left) > 1 ||
       Math.abs(bounds.width - width) > 1 || Math.abs(bounds.height - height) > 1, "wrong poster box");
  const blocks = [];
  const lines = [];
  const anchors = [];
  for (const el of [poster, ...poster.querySelectorAll("*")]) {
    const style = getComputedStyle(el), rect = el.getBoundingClientRect();
    const name = what(el);
    const essential = el.hasAttribute("data-required") || el.tagName === "IMG";
    let invisible = style.visibility !== "visible" || !rect.width || !rect.height || !el.getClientRects().length;
    for (let parent = el; parent && !invisible; parent = parent.parentElement) {
      const css = getComputedStyle(parent);
      invisible = css.display === "none" || Number(css.opacity) === 0 || css.contentVisibility === "hidden";
    }
    if (invisible) {
      fail(essential, "hidden content " + name);
      continue;
    }
    fail(outside(rect, bounds), "outside page " + name);
    if (style.display !== "inline") {
      fail(el.scrollWidth > el.clientWidth + 2 || el.scrollHeight > el.clientHeight + 2,
        "overflow " + name + " (" + (el.scrollWidth - el.clientWidth) + " × " +
        (el.scrollHeight - el.clientHeight) + " px)");
    }
    if (el.hasAttribute("data-block")) blocks.push({el, rect, name});
    if (el.hasAttribute("data-required")) {
      const copy = el.innerText.trim();
      fail(!copy, "empty required text " + name);
      if (copy) anchors.push(copy);
    }
    for (const text of el.childNodes) {
      if (text.nodeType !== Node.TEXT_NODE || !text.textContent.trim()) continue;
      const pt = parseFloat(style.fontSize) * .75;
      fonts.push(pt);
      fail(pt < minPt - .05, "small type " + name + " (" + pt.toFixed(1) + " pt)");
      const range = document.createRange();
      range.selectNodeContents(text);
      for (const box of range.getClientRects()) {
        fail(outside(box, bounds), "clipped text " + name);
        if (box.width > 1) lines.push({el, rect:box, name});
      }
    }
    if (el.tagName !== "IMG") continue;
    fail(!el.naturalWidth || !el.complete || !rect.width || !rect.height, "unloaded image " + name);
    const sx = rect.width / el.naturalWidth, sy = rect.height / el.naturalHeight;
    fail((style.objectFit === "cover" || style.objectFit === "fill") && Math.abs(sx / sy - 1) > .01,
         "crop or stretch " + name);
    const scale = style.objectFit === "contain" ? Math.min(sx, sy) : Math.max(sx, sy);
    const dpi = 96 / scale;
    const center = style.objectPosition === "50% 50%" && style.transform === "none"
      ? [rect.left + rect.width/2, rect.top + rect.height/2].map(px=>px*.75) : null;
    images.push({name, dpi: Math.round(dpi), center});
    fail(!Number.isFinite(dpi) || dpi < minDpi, "insufficient resolution " + name);
  }
  function intersect(a,b) {
    return Math.min(a.right,b.right)-Math.max(a.left,b.left) > 2 &&
           Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top) > 2;
  }
  for (let i=0; i<blocks.length; i++) {
    const a = blocks[i];
    for (const b of blocks.slice(i+1)) {
      if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
      fail(intersect(a.rect,b.rect), "overlap " + a.name + " / " + b.name);
    }
  }
  for (const a of lines) for (const b of blocks) {
    if (!b.el.contains(a.el) && !a.el.contains(b.el))
      fail(intersect(a.rect, b.rect), "text over adjacent block " + a.name);
  }
  fail(!blocks.length || !anchors.length || !fonts.length, "mark layout regions with data-block and critical text with data-required");
  if (problems.length) throw Error([...new Set(problems)].join("\n"));
  return {anchors, images, blocks:blocks.length, smallestPt: Math.min(...fonts).toFixed(1)};
}

// Check the produced file as well as the browser layout. Text anchors catch lost content.
const verify = `
import fitz, json, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
doc = fitz.open(sys.argv[1])
if len(doc) != 1:
    raise ValueError("poster must print to one page")
page = doc[0]
size = [round(v * 25.4 / 72, 2) for v in (page.rect.width, page.rect.height)]
if any(abs(v - float(goal)) > .55 for v, goal in zip(size, sys.argv[2:4])):
    raise ValueError(f"unexpected PDF dimensions {size} mm")
def norm(s):
    return "".join(unicodedata.normalize("NFKC", s).casefold().split())
printed = norm(page.get_text())
if not printed or "\ufffd" in printed:
    raise ValueError("missing or unreadable PDF text")
report = json.loads(sys.stdin.buffer.read())
spans = [s for b in page.get_text("dict", flags=0)["blocks"]
         for line in b.get("lines", []) for s in line["spans"] if s["text"].strip()]
if not spans or min(s["size"] for s in spans) < float(report["minPt"]) - .1:
    raise ValueError("printed font below the specified minimum")
images = list(page.get_image_info())
for item in report["images"]:
    if not item["center"]:
        continue
    cx, cy = item["center"]
    nearest = min(images, default=None, key=lambda img: abs(sum(img["bbox"][::2])/2-cx)
                  + abs(sum(img["bbox"][1::2])/2-cy))
    if not nearest:
        raise ValueError("missing printed image " + item["name"])
    box = fitz.Rect(nearest["bbox"])
    if max(abs((box.x0+box.x1)/2-cx), abs((box.y0+box.y1)/2-cy)) > 4:
        raise ValueError("image moved during printing " + item["name"])
    if min(nearest["width"]/box.width, nearest["height"]/box.height) * 72 < report["minDpi"] - .5:
        raise ValueError("low effective resolution in PDF " + item["name"])
    images.remove(nearest)
for anchor in report["anchors"]:
    if norm(anchor) not in printed:
        raise ValueError("missing printed text " + anchor[:50])
if len(sys.argv) > 4:
    scale = 1780 / max(page.rect.width, page.rect.height)
    page.get_pixmap(matrix=fitz.Matrix(scale, scale)).save(sys.argv[4])
print(json.dumps(size))
`;

function playwright() {
  try { return require("playwright"); }
  catch { return createRequire(path.join(process.cwd(), "poster.cjs"))("playwright"); }
}

function localResource(root, source, url) {
  const u = new URL(url);
  if (u.origin !== "https://poster.invalid") return null;
  if (u.pathname === "/") return source;
  const relative = decodeURIComponent(u.pathname.slice(1));
  if (!/\.(png|jpe?g|webp|css|woff2?|ttf|otf)$/i.test(relative) || /[\\:\0]/.test(relative)) return null;
  const file = fs.realpathSync(path.resolve(root, relative));
  const rel = path.relative(root, file);
  if (rel.startsWith("..") || path.isAbsolute(rel)) return null;
  return file;
}

async function main() {
  const {values: opt, positionals} = parseArgs({allowPositionals:true, options:{
    width:{type:"string"}, height:{type:"string"}, pdf:{type:"string"}, preview:{type:"string"},
    browser:{type:"string"}, python:{type:"string",default:"python"}, "min-pt":{type:"string"},
    "min-dpi":{type:"string"}, help:{type:"boolean"}
  }});
  if (opt.help) {
    console.log("node print_poster.cjs source.html --width MM --height MM --pdf poster.pdf [--preview proof.png] [--min-pt N] [--min-dpi N] [--browser PATH] [--python PATH]");
    return;
  }
  const w = Number(opt.width), h = Number(opt.height);
  const minPt = Number(opt["min-pt"] ?? 0), minDpi = Number(opt["min-dpi"] ?? 0);
  if (!w || !h || ![w,h,minPt,minDpi].every(x=> Number.isFinite(x) && x>=0) ||
      positionals.length !== 1 || !/\.html?$/i.test(positionals[0]) ||
      !/\.pdf$/i.test(opt.pdf || "") || opt.preview && !/\.png$/i.test(opt.preview))
    throw Error("supply an HTML source, physical dimensions and separate PDF and optional PNG targets");
  const source = fs.realpathSync(positionals[0]);
  const root = path.dirname(source), assets = new Set([source]);
  const width = w * 96 / 25.4, height = h * 96 / 25.4;
  const browser = await playwright().chromium.launch({headless:true, executablePath:opt.browser});
  const timer = setTimeout(() => browser.close().catch(() => {}), 90000);
  const staged = [];
  function target(filename) {
    const dest = path.resolve(filename);
    fs.mkdirSync(path.dirname(dest), {recursive:true});
    if (fs.existsSync(dest) && (assets.has(fs.realpathSync(dest)) || !fs.lstatSync(dest).isFile()))
      throw Error("refusing to overwrite an input or link " + filename);
    const dir = fs.mkdtempSync(path.join(path.dirname(dest), ".ccfa-poster-"));
    const file = path.join(dir, path.basename(dest));
    staged.push({dir, file, dest});
    return file;
  }
  try {
    const page = await browser.newPage({serviceWorkers:"block",
      viewport:{width:Math.ceil(width),height:Math.ceil(height)}});
    const rules = "<style>@page{size:"+w+"mm "+h+"mm;margin:0}html,body{padding:0!important;margin:0!important}"+
      "main.poster{width:"+w+"mm!important;height:"+h+"mm!important;box-sizing:border-box!important}</style>";
    const missing = [];
    await page.route("**/*", async route => {
      const url = route.request().url();
      try {
        const file = localResource(root, source, url);
        if (file) {
          assets.add(file);
          if (file === source) return await route.fulfill({
            contentType:"text/html; charset=utf-8", body:fs.readFileSync(file, "utf8") + rules,
            headers:{"Content-Security-Policy":"default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; base-uri 'none'; form-action 'none'"}
          });
          return await route.fulfill({path:file});
        }
      } catch { /* report the unresolved dependency below */ }
      missing.push(url);
      await route.abort();
    });
    await page.emulateMedia({media:"print"});
    await page.goto("https://poster.invalid/", {waitUntil:"load"});
    await page.evaluate(async () => {
      await Promise.all([...document.images].map(async im=>{
        try { await im.decode(); }
        catch { throw Error("missing or unreadable image " + im.getAttribute("src")); }
      }));
      await document.fonts.ready;
    });
    if (missing.length) throw Error("unavailable or external resource " + missing[0]);
    const info = await page.evaluate(inspect, [width, height, minPt, minDpi]);
    const pdf = target(opt.pdf);
    const preview = opt.preview && target(opt.preview);
    await page.pdf({path:pdf, width:w+"mm", height:h+"mm", printBackground:true, preferCSSPageSize:true});
    const checked = spawnSync(opt.python,
      ["-X","utf8","-c",verify,pdf,String(w),String(h), ...preview ? [preview] : []],
      {input:JSON.stringify({...info, minPt, minDpi}),encoding:"utf8",windowsHide:true});
    if (checked.status !== 0) throw Error(checked.error?.message || checked.stderr || "PDF check failed");
    const size = JSON.parse(checked.stdout);
    // Update the preview first, keeping a restorable copy until the PDF is committed.
    const cover = opt.preview && staged[1];
    if (cover) {
      if (fs.existsSync(cover.dest)) {
        cover.backup = path.join(cover.dir, "previous");
        fs.copyFileSync(cover.dest, cover.backup);
      }
      fs.renameSync(cover.file, cover.dest);
    }
    try {
      fs.renameSync(staged[0].file, staged[0].dest);
    } catch (error) {
      if (cover?.backup) fs.renameSync(cover.backup, cover.dest);
      else if (cover) fs.unlinkSync(cover.dest);
      throw error;
    }
    console.log(JSON.stringify({page_mm:size, checked_text:info.anchors.length,
      regions:info.blocks, smallest_pt:info.smallestPt, images:info.images.map(({name,dpi})=>({name,dpi}))}));
  } finally {
    clearTimeout(timer);
    await browser.close();
    for (const {dir, file, backup} of staged) {
      if (fs.existsSync(file)) fs.unlinkSync(file);
      if (backup && fs.existsSync(backup)) fs.unlinkSync(backup);
      fs.rmdirSync(dir);
    }
  }
}

if (require.main === module) main().catch(err=>{ console.error(err.message); process.exitCode=1; });
module.exports = {localResource};

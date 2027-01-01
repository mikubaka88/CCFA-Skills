"""Rebuild the independent synthetic angular-sampling study, its poster source and silent film."""
from __future__ import annotations

import argparse
from functools import lru_cache
import json
import math
from pathlib import Path
from string import Template
import sys

import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "python"))
from ccfa_analysis_panels import paper_style, save_figure
from ccfa_results import dot_plot, latex, validate
from demo_video import encode

INK, PAPER, TEAL, RUST = "#102D38", "#F8F6EE", "#00786E", "#B73C20"
NIGHT, SEA, FLARE, FAINT = "#082330", "#62E6D1", "#FF995F", "#A9CBD1"
SPEEDS = np.arange(5, 360, 10)
GAPS = (2, 1, .75, .5, .25)


def rates(gap, sectors):
    """Score the shorter turn between two quantized bearings, with half credit for ties."""
    angle, phase, sign = np.meshgrid(SPEEDS, np.arange(360) + .5, [-1, 1], indexing="ij")
    step = 360 / sectors
    first = np.floor(phase / step)
    last = np.floor((phase + sign * angle * gap) / step)
    delta = (last - first) % sectors
    tie = (delta == 0) | (2 * delta == sectors)
    return 100 * np.where(tie, .5, (2 * delta < sectors) == (sign == 1)).mean(axis=(1, 2))


def results():
    metrics = [{"group": "Turn per base interval", "name": f"{i}-{i+90}°", "direction": "up",
                "domain": [0, 100]} for i in range(0, 360, 90)]
    metrics.append({"group": "All rates", "name": "Score (%)", "direction": "up", "domain": [0, 100]})
    blocks = []
    for sectors in [12, 36]:
        rows = []
        for gap in GAPS:
            r = rates(gap, sectors)
            values = [*r.reshape(4, -1).mean(axis=1), r.mean()]
            rows.append([f"{gap:g} T", *(f"{x:.1f}" for x in values)])
        blocks.append({"name": f"{sectors} angular sectors", "rows": rows})
    return validate({"stub": "Interval", "metrics": metrics, "blocks": blocks,
                     "note": "Synthetic scores (%). T is the base interval. Ambiguous turns earn half credit. Bold marks leaders within each block."})


def plot(path):
    with paper_style(font_size=10):
        fig, ax = plt.subplots(figsize=(7.35, 4.58))
        fig.subplots_adjust(left=.103, right=.965, bottom=.18, top=.9)
        ax.set(xlim=(0, 360), ylim=(-5, 107), xticks=np.arange(0, 361, 60), yticks=[0,25,50,75,100],
               xlabel="True rotation per base interval (degrees)", ylabel="Direction score (%)")
        ax.tick_params(length=3, color=INK)
        ax.spines[["top", "right"]].set_visible(False)
        ax.axvspan(180, 360, color="#FCF0E8", ec="none")
        ax.grid(axis="y", color="#CCD3D1", lw=.58)
        ax.axhline(50, ls=(0,(4,4)), color="#77959A", lw=.95)
        ax.axvline(180, color="#8D5841", lw=1.0, ls=(0,(3,3)))
        for gap, color, marker in [(1, RUST, "o"), (.5, TEAL, "s")]:
            ax.plot(SPEEDS, rates(gap, 12), lw=1.95, color=color, marker=marker,
                    mfc="white", ms=4.0, mew=1.1, zorder=4)
        for x,y,label,color in [(215,89,"Half interval",TEAL),(226,11,"Full interval",RUST),
                                (195,55,"Chance",INK),(187,111,"180°",RUST)]:
            ax.text(x,y,label,weight="bold",color=color,fontsize=10)
        fig.patch.set_facecolor(PAPER)
        ax.set_facecolor(PAPER)
        with matplotlib.rc_context({"savefig.facecolor": PAPER}):
            save_figure(fig, path, dpi=480)
        plt.close(fig)

@lru_cache(maxsize=80)
def face(size, role="sans"):
    families = {"sans": ["Source Sans Pro", "DejaVu Sans"], "serif":["Times New Roman","Liberation Serif","DejaVu Serif"],
                "number": ["Source Sans Pro", "DejaVu Sans"], "code": ["Consolas", "DejaVu Sans Mono"]}
    options = font_manager.FontProperties(family=families[role], weight="bold" if role != "code" else "normal")
    return ImageFont.truetype(font_manager.findfont(options), size)


def text(draw, x, y, value, size, color=PAPER, role="sans", anchor="lm"):
    draw.text((x, y), value, font=face(round(size), role), fill=color, anchor=anchor)


def bearing(x, y, r, degrees):
    phi = math.radians(degrees)
    return (x + r * math.sin(phi), y - r * math.cos(phi))


def mix(a, b, t):
    return tuple(round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in (1,3,5))


def dial(draw, x, y, r, arcs, *, rim=True):
    """Draw actual angular positions around a 12-sector bearing scale."""
    unit = r / 340
    line = lambda a,b,c,k: draw.line([a,b],fill=c,width=max(1,round(k*unit)))
    for radius in (.31, .56, .79, 1):
        draw.circle((x, y), r*radius, outline="#244653", width=max(1,round(1.4*unit)))
    for i in range(0,360,2):
        if i % 30 == 0:
            line(bearing(x,y,.08*r,i), bearing(x,y,r,i), "#28505C", 1.3)
        high = 1.07 if i % 30 == 0 else 1.045 if i % 10 == 0 else 1.025
        line(bearing(x,y,1.01*r,i),bearing(x,y,high*r,i),"#86AFB5" if i%30==0 else "#49707C",2)
    if rim:
        for i in (0, 90, 180, 270):
            px,py=bearing(x,y,1.19*r,i)
            text(draw,px,py,str(i)+"°",22*unit,FAINT,"code","mm")
    for arc, color in arcs:
        for i in range(max(0, math.floor(abs(arc)))+1):
            degree = math.copysign(i,arc)
            strength = (i / max(1,abs(arc))) ** 1.6
            p = bearing(x,y,r*.918,degree)
            line(bearing(x,y,r*(.80-.36*strength),degree),p,mix(NIGHT,color,.12+.77*strength),6)
            if i % 4 == 0:
                line(bearing(x,y,.29*r,degree),bearing(x,y,.905*r,degree),mix(NIGHT,color,.17+.6*strength),1.3)
        if abs(arc) > 0:
            points = [bearing(x,y,.934*r,a) for a in np.linspace(0,arc,max(2, int(abs(arc)*2)))]
            draw.line(points,fill=color,width=max(2,round(unit*4)))
        for i in range(0,math.ceil(abs(arc)),30):
            draw.circle(bearing(x,y,.934*r,math.copysign(i,arc)),6.8*unit,fill=NIGHT,outline=color,width=max(1,round(unit*2)))
        end=bearing(x,y,r*.934,arc)
        line((x,y),end,color,3)
        draw.circle(end,14*unit,fill=color,outline=PAPER,width=max(1,round(unit*3)))
    line((x,y),bearing(x,y,.934*r,0),PAPER,2)
    draw.circle(bearing(x,y,.934*r,0),11*unit,fill=PAPER)
    draw.circle((x,y),9*unit,fill=PAPER,outline=NIGHT,width=max(1,round(unit*3)))


def exposure(path):
    im=Image.new("RGB",(4200,2400),NIGHT)
    d=ImageDraw.Draw(im)
    dial(d, 1360,1200,895,[(240,SEA),(-120,FLARE)])
    for i,(number, direction, title, color) in enumerate([
        ("+240°","Clockwise", "PHYSICAL TURN", SEA),
        ("−120°","Counterclockwise", "SHORTER ARC", FLARE)]):
        y=460+915*i
        text(d,2720,y,title,67,FAINT,"code")
        text(d,2705,y+255,number,305,color,"serif")
        text(d,2720,y+507,direction,117,PAPER)
    d.line((2720,1170,3940,1170),fill="#3B6068",width=4)
    im.save(path)


def poster(grid):
    by_gap = {row[0]: row for row in grid["blocks"][0]["rows"]}
    full, half, quarter = (by_gap[key] for key in ("1 T", "0.5 T", "0.25 T"))
    rows = []
    for gap, row in zip(("T", "T / 2", "T / 4"), (full, half, quarter)):
        cells = "".join(f"<td>{x}</td>" for x in row[1:])
        rows.append(f"<tr><th>{gap}</th>{cells}</tr>")
    page = Template((HERE / "poster.html").read_text(encoding="utf-8"))
    return page.substitute(full=full[-1], half=half[-1], rows="\n".join(rows))


def _fraction(value):
    return min(1.0, max(0.0, value))


def _test_chart(d, t, curves, means):
    text(d, 104, 248, "Across 36 speeds", 92, PAPER, "serif")
    text(d, 104, 380, "Mean direction score", 40, FAINT)
    x0, y0, w, h = 915, 770, 875, 460
    for tick in (0, 25, 50, 75, 100):
        y = y0 - tick*h/100
        d.line((x0, y, x0+w, y), fill="#375965", width=2)
        text(d, x0-24, y, f"{tick}%", 26, FAINT, "code", "rm")
    for angle in range(0, 361, 90):
        x = x0 + angle*w/360
        text(d, x, y0+48, f"{angle}°", 27, FAINT, "code", "mm")
    d.line((x0+w/2, y0-h, x0+w/2, y0), fill="#A17C67", width=3)
    text(d, x0+w/2, y0+116, "True turn per base interval", 35, PAPER, "sans", "mm")
    text(d, x0, y0-h-66, "Direction score", 36)
    for j, (gap, color) in enumerate([("Full interval", FLARE), ("Half interval", SEA)]):
        start = j*1.32
        if t < start:
            continue
        y = 496 + 194*j
        text(d, 108, y, gap, 36, color)
        text(d, 102, y+94, means[j]+"%", 107, color, "serif")
        n = 1 + int(35*_fraction((t-start)/2.44))
        points = [(x0+v*w/360, y0-score*h/100) for v, score in zip(SPEEDS[:n], curves[j])]
        if n > 1:
            d.line(points, fill=color, width=6)
        for pt in points:
            d.circle(pt, 8 if j == 0 else 5, fill=NIGHT if j == 0 else color, outline=color, width=3)
        if n < 36:
            d.circle(points[-1], 11, fill=color, outline=PAPER, width=3)


def _breakdown(d, t, pair):
    text(d, 104, 231, "The same average hides a trade-off", 93, PAPER, "serif")
    text(d, 108, 374, "Mean score", 37, FAINT)
    text(d, 100, 500, pair[0][-1]+"%", 153, SEA, "serif")
    text(d, 108, 655, "Both intervals", 42)
    text(d, 108, 744, "Slow turns often stay", 39, FAINT)
    text(d, 108, 800, "in a single sector.", 39, FAINT)
    x0, length = 1000, 617
    text(d, x0, 360, "Half interval", 35, SEA)
    quarter = "#C9B8FF"
    text(d, x0+336, 360, "Quarter interval", 35, quarter)
    for k, (band, col) in enumerate([("0°–90°", 1), ("270°–360°", 4)]):
        top = 480+243*k
        text(d, x0-50, top+45, band, 38, PAPER, "sans", "rm")
        for j, color in enumerate((SEA, quarter)):
            y = top + j*89
            value = pair[j][col]
            stage = _fraction((t-.55*k-.2*j)/.86)
            d.line((x0, y, x0+length, y), fill="#284956", width=18)
            if stage:
                stop = x0 + float(value)*length/100
                d.line((x0, y, x0+(stop-x0)*stage, y), fill=color, width=18)
            if stage >= 1:
                text(d, 1815, y, value+"%", 39, color, "number", "rm")
    text(d, x0, 900, "Direction score by true turn per interval", 33, FAINT)


def movie_frames(grid, fps=30):
    rows = {row[0]: row for row in grid["blocks"][0]["rows"]}
    curves = [rates(gap, 12) for gap in (1, .5)]
    stages = ["THE TURN", "THE EXTRA FRAME", "THE TEST", "THE TRADE-OFF"]
    for i in range(24*fps):
        scene, offset = divmod(i, 6*fps)
        t = offset/fps
        frame = Image.new("RGB", (1920, 1080), NIGHT)
        d = ImageDraw.Draw(frame)
        text(d, 108, 79, "CCFA-SKILLS   /   SYNTHETIC STUDY", 29, FAINT, "code")
        text(d, 1812, 79, f"0{scene+1}    {stages[scene]}", 29, FAINT, "code", "rm")
        d.line((108, 135, 1812, 135), fill="#395966", width=2)
        if scene == 0:
            text(d, 104, 264, "Which way did", 104, PAPER, "serif")
            text(d, 104, 375, "the wheel turn?", 104, PAPER, "serif")
            turn = 240*_fraction(t/2.0)
            arcs = [(turn, SEA)]
            text(d, 109, 565, f"+{round(turn)}°  clockwise", 54, SEA)
            if t >= 2.3:
                shorter = -120*_fraction((t-2.3)/1.12)
                arcs.append((shorter, FLARE))
                text(d, 109, 655, f"−{round(-shorter)}°  counterclockwise", 54, FLARE)
            if t > 3.52:
                text(d, 109, 812, "The two paths end at the same mark.", 40, FAINT)
            dial(d, 1370, 550, 326, arcs)
        elif scene == 1:
            text(d, 104, 264, "Add one frame", 102, PAPER, "serif")
            text(d, 104, 375, "halfway through", 102, PAPER, "serif")
            turn = 240*_fraction(t/2.0)
            dial(d, 1370, 550, 326, [(turn, SEA)])
            if t >= 1:
                point = bearing(1370, 550, .934*326, 120)
                d.circle(point, 18, fill=FLARE, outline=PAPER, width=3)
                text(d, 108, 554, "First turn", 55, PAPER)
                text(d, 710, 554, "+120°", 55, SEA, "sans", "rm")
            if t >= 2:
                text(d, 108, 644, "Second turn", 55, PAPER)
                text(d, 710, 644, "+120°", 55, SEA, "sans", "rm")
                text(d, 108, 810, "Each shorter arc points clockwise.", 40, FAINT)
        elif scene == 2:
            _test_chart(d, t, curves, [rows[g][-1] for g in ("1 T", "0.5 T")])
        else:
            _breakdown(d, t, (rows["0.5 T"], rows["0.25 T"]))
        d.line((108, 958, 1812, 958), fill="#365764", width=3)
        d.line((108, 958, 108+1704*(i+1)/(24*fps), 958), fill=SEA, width=3)
        footer = ("Track a single mark on the rim." if scene == 0 else
                  "The wheel spins at the same speed." if scene == 1 else
                  "12 sectors   /   25,920 trials per gap   /   Half credit for ties")
        text(d, 108, 1008, footer, 28, FAINT, "code")
        text(d, 1812, 1008, f"00:{i//fps:02}  /  00:24", 28, FAINT, "code", "rm")
        yield frame


def movie(path, grid):
    return encode(movie_frames(grid), path, (1920, 1080), 30, 720)


def main():
    import os
    import tempfile
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, required=True, help="a dedicated example directory")
    parser.add_argument("--movie", action="store_true", help="also render the silent 1080p study with FFmpeg")
    parser.add_argument("--replace-example", action="store_true", help="update previous example files in place")
    args = parser.parse_args()
    out = args.out_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)
    names = ["results.json", "table.tex", "comparison.png", "response.png", "turn.png", "poster.html"]
    if args.movie:
        names.append("rotation.mp4")
    for name in names:
        target = out / name
        if (out == HERE or target.is_symlink() or
                (target.exists() and (not args.replace_example or not target.is_file()))):
            parser.error(f"choose a separate example folder, refusing to overwrite {name}")
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        root = Path(tmp)
        grid = results()
        (root / "results.json").write_text(json.dumps(grid, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (root / "table.tex").write_text(latex(grid), encoding="utf-8")
        fig = dot_plot(grid)
        save_figure(fig, root / "comparison.png", dpi=360)
        plt.close(fig)
        plot(root / "response.png")
        exposure(root / "turn.png")
        (root / "poster.html").write_text(poster(grid), encoding="utf-8")
        if args.movie:
            print(json.dumps(movie(root / "rotation.mp4", grid)))
        for name in names:
            os.replace(root / name, out / name)


if __name__ == "__main__":
    main()

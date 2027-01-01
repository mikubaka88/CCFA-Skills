"""Regression checks for comparing results and delivering print / motion media."""

from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / "resources"
PRESENTATION = ROOT / "presentation"
sys.path[:0] = [str(ROOT / "python"), str(PRESENTATION)]
import motion_study as study
import ccfa_results as grid
import demo_video as video
import matplotlib.pyplot as plt
from PIL import Image


def example():
    return {
        "metrics": [
            {"group":"Test", "direction":"up", "name":"Top (%)", "domain":[0,100]},
            {"group":"Test", "direction":"down", "name":"ms", "interval":"Range"},
            {"name":"Size", "direction":"none"}
        ],
        "blocks": [
            {"name":"Matched", "rows":[["A_1", "40.0", {"value":8, "low":6, "high":9}, 5],
                                        ["B & C", 50, 7, 9], ["D", "50.00", 10, 3],
                                        ["E", 0, None, "N/A"]]},
            {"name":"Other split", "rank":False, "rows":[["F", 88, 2, 3], ["G", 90, 1, 8]]}
        ]
    }


class Workspace(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / "input.json"
        self.data.write_text(json.dumps(example()), encoding="utf-8")


class Tables(Workspace):
    def test_roles_precision_and_escaping(self):
        comparison = grid.read_grid(self.data)
        fragment = grid.latex(comparison)
        for tag in [r"A\_1", r"B \& C", r"Top (\%)", r"\textbf{50.00}", r"\textbf{7}",
                    r"\underline{40.0}", r"\underline{8 [6, 9]}", r"\textemdash{}", "N/A"]:
            self.assertIn(tag, fragment)
        self.assertEqual(fragment.count(r"\cellcolor"), 5)
        self.assertNotIn(r"\cellcolor", fragment.split("Other split")[-1])
        self.assertNotIn("color", grid.latex(comparison, "ink"))
        bars = grid.latex(comparison, "bars")
        self.assertIn(r"\cmidrule(lr){2-4}", bars)
        self.assertIn(r"\rule{1.00000em}", bars)
        self.assertIn(r"\rule{0.00000em}", bars)
        self.assertEqual(grid._ranks({"rows":[["a",2],["b","2.0"]]}, comparison["metrics"][:1]), [{}])

    def test_validation(self):
        for cell in [-1, 101, "NaN", float("inf"), False, "1.4.3", {"value":5,"low":3,"high":7}]:
            data = example()
            data["blocks"][0]["rows"][0][1] = cell
            with self.assertRaises(ValueError):
                grid.validate(data)
        data = example()
        data["blocks"][0]["rows"][0][2]["low"] = 8.5
        with self.assertRaises(ValueError):
            grid.validate(data)
        data["blocks"][0]["rows"][0][2] = 8
        with self.assertRaisesRegex(ValueError, "interval"):
            grid.validate(data)
        data = example()
        data["metrics"][0]["domain"] = [-1,100]
        with self.assertRaisesRegex(ValueError, "zero-based"):
            grid.latex(data, "bars")
        self.data.write_text('{"metrics":[], "metrics":[]}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            grid.read_grid(self.data)

    def test_shared_headers_and_inputs(self):
        plot = grid.dot_plot(example())
        self.addCleanup(plt.close, plot)
        labels = [t.get_text() for t in plot.axes[0].texts]
        self.assertIn("50.00", labels)
        self.assertIn("Test · Range", labels)
        self.assertIn("Other split", labels)
        with self.assertRaisesRegex(ValueError, "widen"):
            grid.dot_plot(example(), 20)

    def test_pair_commit_and_rollback(self):
        tex, png = self.root/"table.tex", self.root/"plot.png"
        replace = os.replace

        def reject_image(src, dest):
            if Path(dest) == png:
                raise PermissionError("test lock")
            replace(src, dest)

        png.write_bytes(b"old plot")
        for prior in (None, b"old table"):
            if prior is not None:
                tex.write_bytes(prior)
            with patch.object(grid.os, "replace", reject_image), self.assertRaises(PermissionError):
                grid.export(self.data, tex, png)
            self.assertEqual(png.read_bytes(), b"old plot")
            self.assertEqual(tex.read_bytes() if tex.exists() else None, prior)
        grid.export(self.data, tex, png)
        self.assertIn("50.00", tex.read_text(encoding="utf-8"))
        with Image.open(png) as im:
            im.verify()
        self.assertEqual(len(list(self.root.iterdir())), 3)

    def test_shared_predictions(self):
        data = study.results()
        rows = data["blocks"][0]["rows"]
        self.assertEqual([r[-1] for r in rows], ["50.0", "50.0", "63.9", "91.7", "91.7"])
        self.assertNotEqual(rows[-1][1], rows[-2][1])
        page = study.poster(data)
        self.assertIn("50.0% → 91.7%", page)
        self.assertIn("<td>68.7</td>", page)
        fig = grid.dot_plot(data)
        self.addCleanup(plt.close, fig)
        self.assertEqual([t.get_text() for t in fig.axes[0].texts].count("Turn per base interval"), 1)
        self.assertEqual(len(list_dims(study.movie_frames(data, fps=1))), 24)


def list_dims(frames):
    return [frame.size for frame in frames if frame.mode == "RGB" and frame.size == (1920,1080)]


class Movies(Workspace):
    def test_timeline_and_input_protection(self):
        target = self.root/"demo.mp4"
        target.write_bytes(b"good")
        self.data.write_text('{"shots":[{"seconds":1,"seconds":2}]}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            video.render(self.data, target)
        self.data.write_text('{"shots":[{"asset":"demo.mp4","seconds":2}]}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "replace an input"):
            video.render(self.data, target)
        with self.assertRaisesRegex(ValueError, "even"):
            video.encode([], target, (15,16), 4, 1)
        with self.assertRaisesRegex(ValueError, "focus"):
            video._target({"focus":[1.01, .5, 2]}, (600,400), .5)
        self.assertEqual(video._target({"focus":[.5,.5,2]}, (600,400), 1), (150,100,450,300))
        self.assertEqual(target.read_bytes(), b"good")

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
    def test_assemble_cut_and_recover(self):
        still, clip, out = self.root/"frame.png", self.root/"input.mp4", self.root/"output.mp4"
        Image.new("RGB", (136,88), "#127988").save(still)
        spec = {"fps":10, "size":[160,90], "shots":[{"asset":still.name, "seconds":.33} for _ in range(3)]}
        self.data.write_text(json.dumps(spec), encoding="utf-8")
        info = video.render(self.data, clip)
        self.assertEqual((info["frames"], info["audio_tracks"], info["decoded"]), (10,0,True))
        spec["shots"] = [{"asset":clip.name, "start":.2, "seconds":.4}]
        self.data.write_text(json.dumps(spec), encoding="utf-8")
        self.assertEqual(video.render(self.data, out)["frames"], 4)
        before = out.read_bytes()
        with self.assertRaisesRegex(ValueError, "expected 2 frames, got 1"):
            video.encode([Image.new("RGB", (160,90))], out, (160,90), 10, 2)
        self.assertEqual(out.read_bytes(), before)


@unittest.skipUnless(os.environ.get("CCFA_POSTER_BROWSER"), "set CCFA_POSTER_BROWSER to a Chromium executable")
class Posters(Workspace):
    def render(self, content, good):
        source = self.root / "poster.html"
        source.write_text("<main class='poster' style='font:24pt sans-serif'>"
                          "<h1 data-block data-required>Paper</h1>" + content + "</main>", encoding="utf-8")
        proc = subprocess.run(["node", str(PRESENTATION/"print_poster.cjs"), str(source),
                               "--browser", os.environ["CCFA_POSTER_BROWSER"], "--python", sys.executable,
                               "--pdf", str(self.root/"poster.pdf"), "--preview", str(self.root/"preview.png"),
                               "--width","300","--height","210","--min-pt","18","--min-dpi","100"],
                              encoding="utf-8", capture_output=True, timeout=90)
        self.assertEqual(proc.returncode == 0, good, proc.stderr or proc.stdout)
        return proc

    def test_pdf_and_hidden_content(self):
        Image.new("RGB", (900,300), "#0B7274").save(self.root/"chart.png")
        chart = '<img src="chart.png" style="width:420px" alt="Chart">'
        summary = json.loads(self.render(chart, True).stdout)
        self.assertEqual(len(summary["images"]), 1)
        pdf, preview = self.root/"poster.pdf", self.root/"preview.png"
        prior = pdf.read_bytes(), preview.read_bytes()
        for extra in ['<div style="display:none"><p data-required>Critical</p></div>',
                      '<div style="opacity:0">'+chart+'</div>']:
            self.assertIn("hidden content", self.render(extra, False).stderr)
            self.assertEqual((pdf.read_bytes(), preview.read_bytes()), prior)


if __name__ == "__main__":
    unittest.main()

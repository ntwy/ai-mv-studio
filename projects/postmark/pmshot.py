"""Look up a 60p Postmark frame, without loading an editor, external assets or a network."""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
FPS = 60
STOP = 15546


def parse(value):
    """Use f1117 or 1117 for integer frames. Use 18.62s, 00:18.62 or 00:18:37 for time."""
    t = str(value).lower().strip()
    if re.fullmatch(r"f?\d+", t):
        frame = int(t.lstrip("f"))
    elif re.fullmatch(r"\d+:[0-5]\d:[0-5]\d", t):
        m, s, f = map(int, t.split(":"))
        frame = (m * 60 + s) * FPS + f
    elif re.fullmatch(r"(?:\d+:[0-5]\d(?:\.\d+)?|\d+(?:\.\d+)?s)", t):
        parts = t.rstrip("s").split(":")
        seconds = Decimal(parts[-1]) + (60 * int(parts[0]) if len(parts) == 2 else 0)
        frame = int((seconds * FPS).to_integral_value(rounding=ROUND_HALF_UP))
    else:
        raise ValueError("Use a frame, 18.62s, 00:18.62 or MM:SS:FF")
    if not 0 <= frame < STOP:
        raise ValueError(f"Use frame 0 through {STOP-1}")
    return frame


def timecode(f):
    return "%02d:%02d:%02d" % (f // 3600, f // FPS % 60, f % FPS)


def read_rows(key):
    with (ROOT / "Review" / (key + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def row_frame(row):
    return int(row["master"])


class Index:
    def __init__(self):
        self.cues = sorted(read_rows("Director_Cues"), key=row_frame)
        self.cuts = read_rows("Camera_Map")
        self.plates = {p["scene"]: p for p in json.loads((ROOT / "Review" / "Plate_Map.json").read_text("utf8"))}
        self.chapters = {}
        for row in self.cues:
            self.chapters.setdefault(int(row["chapter"]), []).append(row)
        self.starts = [row_frame(v[0]) for v in self.chapters.values()] + [STOP]
        if len(self.chapters) != 17 or self.starts[0] != 0:
            raise ValueError("Incomplete cue table")
        self.functions = {}
        for module in sorted((ROOT / "Source").glob("ae_*.jsxinc")):
            for n, line in enumerate(module.read_text("utf-8-sig").splitlines(), 1):
                for m in re.finditer(r"\bfunction\s+([A-Za-z0-9_]+)\s*\(", line):
                    self.functions[m.group(1)] = "Source/" + module.name + "#L" + str(n)

    def at(self, where):
        frame = parse(where)
        chapter = next(k for k in self.chapters if frame < self.starts[k])
        rows = self.chapters[chapter]
        first = rows[0]
        nearest = min(rows, key=lambda x: abs(row_frame(x) - frame))
        matches = [r for r in self.cuts if int(r["master_in"]) <= frame < int(r["master_out"])]
        if len(matches) > 1:
            raise ValueError(f"Overlapping primary cameras at {frame}")
        paths = []
        for p in self.plates.values():
            for start, end, local in p["intervals"]:
                if not start <= frame < end:
                    continue
                absolute = local + frame - start
                filebase = "Pass/90_" + Path(p["plate"]).stem
                paths.append({
                    "scene": "Scene/" + p["scene"], "scene_frame": absolute,
                    "script": "Source/" + p["script"], "mode": p["mode"],
                    "master": "Pass/" + p["plate"], "quick": filebase + ".mp4",
                    "alpha": filebase + "_Alpha.mp4" if p["packing"] == "alpha" else None,
                    "media_frame": absolute - p["start"],
                    "primary": bool(matches and p["scene"] == matches[0]["scene"]),
                })
        camera = None
        if matches:
            cut = matches[0]
            primary = next(p for p in paths if p["primary"])
            delta = frame - int(cut["master_in"])
            if (primary["scene_frame"] != int(cut["scene_in"]) + delta
                    or primary["media_frame"] != int(cut["plate_in"]) + delta):
                raise ValueError("Camera and plate tables disagree at f" + str(frame))
            camera = dict(name=cut["camera"], interval=[int(cut["master_in"]), int(cut["master_out"])],
                          projection=cut["projection"], unit=cut["unit"],
                          range_over_cut=[float(cut["low"]), float(cut["high"])], dof=cut["dof"])
        ae = first["ae_function"]
        if ae not in self.functions:
            raise ValueError("Missing source for " + ae)
        return dict(frame=frame, tc=timecode(frame), seconds=round(frame/FPS, 6), fps=FPS,
                    chapter=chapter, comp=first["comp"], chapter_frame=frame-self.starts[chapter-1],
                    chapter_interval=self.starts[chapter-1:chapter+1], entry=self.functions[ae],
                    function=ae, modules=["Source/ae_" + name + ".jsxinc" for name in first["ae_modules"].split()],
                    chapter_art=first["chapter_art"].split(), camera=camera,
                    passes=sorted(paths, key=lambda p: not p["primary"]),
                    cue={"name": nearest["moment"], "frame": row_frame(nearest),
                         "frames_from_cue": frame-row_frame(nearest)})


def pretty(r):
    yield f'f{r["frame"]}    {r["tc"]}    {r["seconds"]:.3f} s'
    yield f'AE   {r["comp"]}    ·    本章 f{r["chapter_frame"]}'
    yield f'     {r["function"]}()    {r["entry"]}'
    cue = r["cue"]
    yield f'附近   {cue["name"]}    f{cue["frame"]}  ({cue["frames_from_cue"]:+} f)'
    if r["camera"]:
        c = r["camera"]
        yield f'机位   {c["name"]}    镜头全段范围 {c["range_over_cut"]} {c["unit"]}'
    else:
        yield "这一帧没有对应的三维主机位，可从合成函数和本章原画查起。"
    for p in r["passes"]:
        yield f'原场景   {p["scene"]}    f{p["scene_frame"]}    {p["script"]}'
        yield f'底片     {p["quick"]}    f{p["media_frame"]}    或 {p["master"]}'
        if p["alpha"]:
            yield f'透明度   {p["alpha"]}'
    yield "本章原画   " + " ".join(r["chapter_art"])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("time", nargs="+", help="Frame, seconds with s, MM:SS.sss or MM:SS:FF")
    ap.add_argument("--json", action="store_true", help="Return one record per requested frame")
    a = ap.parse_args()
    index = Index()
    results = [index.at(value) for value in a.time]
    if a.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print("\n\n".join("\n".join(pretty(one)) for one in results))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, StopIteration) as error:
        print("Frame lookup failed.", error, file=sys.stderr)
        sys.exit(2)

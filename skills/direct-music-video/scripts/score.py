"""Small, offline music editor. Unit of truth is the integer PCM sample.
The estimates deliberately separate attacks, a pulse hypothesis and edit decisions.
"""
from __future__ import annotations
from decimal import Decimal
from fractions import Fraction
import hashlib
import csv
import json
import math
from pathlib import Path
import re
import subprocess
import wave

import numpy as np

SR = 48000
HOP = 480
FFT = 2048


def fps_value(value):
    fps = Fraction(str(value))
    if not 1 <= fps <= 99:
        raise ValueError("Frame rate must be within 1..99")
    return fps


def near(x):
    """Nearest integer, ties towards the later instant."""
    return (x.numerator * 2 + x.denominator) // (2 * x.denominator)


def to_frame(sample, fps):
    return near(Fraction(int(sample), SR) * fps_value(fps))


def to_sample(frame, fps):
    return near(Fraction(int(frame) * SR, 1) / fps_value(fps))


def duration_frames(count, fps):
    return math.ceil(Fraction(int(count), SR) * fps_value(fps))


def table(file, rows, columns):
    with Path(file).open("w", encoding="utf-8-sig", newline="") as h:
        writer = csv.DictWriter(h, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def read_table(file):
    with Path(file).open(encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h))


def write_json(file, v):
    Path(file).write_text(json.dumps(v, indent=2, ensure_ascii=False, allow_nan=False) + "\n", "utf8")


def read_json(file):
    return json.loads(Path(file).read_text("utf-8-sig"))


def sound_id(samples):
    return hashlib.sha256(memoryview(samples).cast("B")).hexdigest()


def pcm(file):
    with wave.open(str(file), "rb") as f:
        if (f.getframerate(), f.getnchannels(), f.getsampwidth()) != (SR, 2, 2):
            raise ValueError("Expected 48 kHz 16-bit stereo PCM")
        return np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2)


def decode(file, dest):
    if not Path(file).is_file():
        raise FileNotFoundError(file)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n",
                    "-i", str(Path(file).resolve()), "-map", "0:a:0", "-vn",
                    "-map_metadata", "-1", "-c:a", "pcm_s16le", "-ac", "2",
                    "-ar", str(SR), str(dest)], check=True)


def smooth(v, n):
    # Preserve length for very short sound effects.
    k = int(max(1, min(len(v), n)))
    return np.convolve(v, np.ones(k) / k, "same")


def features(p):
    if len(p) < SR // 4:
        raise ValueError("Use at least 250 ms of audio")
    # Average channel powers, not waveforms. This also works with opposite-polarity stereo.
    size = (len(p) + HOP - 1) // HOP
    x = np.pad(p, ((FFT // 2, FFT // 2), (0, 0)))
    windows = np.lib.stride_tricks.sliding_window_view(x, FFT, axis=0)[::HOP][:size]
    hz = np.fft.rfftfreq(FFT, 1 / SR)
    cuts = [(hz >= f) & (hz < g) for f, g in [(28, 180), (180, 2400), (2400, 14000)]]
    taper = (np.hanning(FFT) / (32768 * FFT * .25)).astype("f")
    env = np.zeros((size, 7), dtype="f")
    last = np.zeros(len(hz))
    for ix in range(0, size, 320):
        a = windows[ix:ix + 320].astype("f")
        v = np.abs(np.fft.rfft(a * taper, axis=-1))
        power = np.mean(v * v, axis=1)
        logspec = np.log1p(70 * np.sqrt(power))
        delta = np.maximum(np.diff(logspec, axis=0, prepend=last[None, :]), 0)
        last = logspec[-1]
        out = env[ix:ix + len(a)]
        out[:, 0] = np.sqrt(np.mean(a * a, axis=(1, 2))) / 32768
        for band, mask in enumerate(cuts):
            out[:, band + 1] = np.sqrt(power[:, mask].sum(1))
            out[:, band + 4] = delta[:, mask].sum(1)
    raw = env[:, 4:]
    floor = np.percentile(raw, 50, axis=0)
    unit = np.maximum(np.percentile(raw, 98, axis=0) - floor, .05)
    novelty = np.maximum((raw - floor) / unit, 0).clip(0, 5)
    mult = novelty @ np.array([.4, .35, .25])
    peak = mult.max(initial=0)
    deviation = np.maximum(0, mult - .57 * smooth(mult, 29))
    if len(deviation) > 1:
        deviation[:2] = 0
    attacks = []
    for n in range(1, size - 1):
        if deviation[n] <= max(.115, peak * .032) or env[n, 0] < .0005:
            continue
        if deviation[n] < deviation[n - 1] or deviation[n] <= deviation[n + 1]:
            continue
        if attacks and n - attacks[-1] < 7:
            if deviation[n] > deviation[attacks[-1]]:
                attacks[-1] = n
        else:
            attacks.append(n)
    return env, novelty, deviation, attacks


def grid(deviation, attacks, bpm=None, first_beat=None):
    """Local acf, then measure phase coherence. No pulses for unmetered silence."""
    if bpm is not None and not 25 <= bpm <= 360:
        raise ValueError("--bpm is outside 25..360")
    if first_beat is not None and bpm is None:
        raise ValueError("--first-beat requires --bpm")
    if first_beat is not None and not 0 <= float(first_beat) < len(deviation) * HOP / SR:
        raise ValueError("The first beat must be inside this recording")
    x = np.asarray(deviation, float)
    alt = []
    if len(attacks) >= 5 and len(x) >= 200:
        mag = []
        onset_positions = np.asarray(attacks)
        beat_mass = np.minimum(x[onset_positions], 1.28)
        v = smooth(x, 3)
        for lag in range(28, min(len(v)//3, 111)):
            a, b = v[:-lag], v[lag:]
            mag.append((lag, float(a @ b / max(1e-9, np.linalg.norm(a) * np.linalg.norm(b)))))
        for j in range(1, len(mag) - 1):
            k, p = mag[j]
            l, r = mag[j - 1][1], mag[j + 1][1]
            if p < .11 or p <= l or p < r:
                continue
            lag = k + np.clip(.5 * (l-r)/(l-2*p+r), -.5, .5)
            speed = 60 * SR / (lag * HOP)
            # A loud kick on alternate beats can make half-tempo acf the strongest.
            # Prefer grids accounting for both kicks and softer intervening events.
            frac = onset_positions / lag
            folded = np.bincount(np.round(64*frac).astype(int) % 64,
                                 weights=beat_mass, minlength=64)
            centre = sum(np.roll(folded, shift) for shift in range(-4,5)).argmax()/64
            phase_error = np.abs((frac-centre+.5) % 1 - .5)
            aligned = phase_error <= .092
            support = float(beat_mass[aligned].sum() / max(.0001, beat_mass.sum()))
            filled = len(set(np.round(frac[aligned]-centre)))
            coverage = min(1., filled * lag / len(x))
            rank = p * math.exp(-.28 * math.log2(speed / 119) ** 2)
            rank *= (.25 + .75*support) * (.45 + .55*coverage)
            alt.append(dict(bpm=round(float(speed), 3), autocorrelation=round(p, 4),
                            weight=round(rank, 4)))
        alt = sorted(alt, key=lambda row: -row["weight"])[:4]
    info = {"candidates": alt, "basis": "manual" if bpm else "unresolved"}
    if bpm is None:
        if not alt or alt[0]["autocorrelation"] < .2:
            return info, []
        bpm = alt[0]["bpm"]
        info["basis"] = "estimated"
    tick = Fraction(60 * SR, 1) / Fraction(str(bpm))
    # Fold actual attacks onto the candidate grid with a circular soft histogram.
    weight = np.minimum(x[attacks], 2.)
    pos = np.asarray(attacks) * HOP / float(tick) % 1
    hist = np.bincount((pos * 160 + .5).astype(int) % 160, weights=weight, minlength=160)
    hist = sum(np.roll(hist, i)*math.exp(-i*i/45.) for i in range(-24, 25))
    phase = int(hist.argmax())
    if first_beat is None:
        phase_sample = near(tick * phase / 160)
    else:
        phase_sample = near(Fraction(str(first_beat)) * SR)
    phase_fraction = phase_sample / float(tick)
    dist = np.abs((pos-phase_fraction+.5) % 1 - .5)
    support = float(weight[dist < .085].sum() / max(1e-9, weight.sum()))
    info.update(bpm=float(bpm), phase_sample=phase_sample,
                aligned_attack_weight=round(support, 4))
    if bpm and info["basis"] == "estimated" and support < .25:
        info["basis"] = "ambiguous"
        return info, []
    n = max(0, math.ceil((len(x) * HOP-phase_sample) / tick))
    return info, [phase_sample + near(k * tick) for k in range(n)]


def sections(env, total, fps):
    """Suggest boundaries at sustained spectral changes, not at every downbeat."""
    stride = 25
    a = np.log1p(50 * env[:, :4])
    span = max(2, min(150, len(a) // 5))
    s = np.vstack([np.zeros(4), np.cumsum(a, axis=0, dtype=np.float64)])
    c = []
    for n in range(span, len(a)-span, stride):
        d = (s[n+span] - 2*s[n] + s[n-span]) / span
        c.append((float(np.linalg.norm(d)), n))
    minimum = min(6, max(1.5, total / SR / 6))
    indexes = [0, len(a)]
    if c:
        vals = np.array([r[0] for r in c])
        thresh = max(.23, float(np.percentile(vals, 70)))
        for power, i in sorted(c, reverse=True):
            if power < thresh or len(indexes) >= 2 + int(total / SR / 5.5):
                break
            if min(abs(i-j) for j in indexes) < minimum * SR / HOP:
                continue
            indexes.append(i)
    return sorted(set([to_frame(i * HOP, fps) for i in indexes if i < len(a)]
                      + [duration_frames(total, fps)]))


def tempo_map(dev, attacks, cuts, fps, global_info, predicted):
    """Conservative local estimates. No invented beat at a held breath or in a silent tail."""
    spans = []
    ticks = []
    peaks = np.asarray(attacks, int)
    for a,b in zip(cuts,cuts[1:]):
        start = max(0, to_sample(a, fps)//HOP-2)
        end = min(len(dev), to_sample(b, fps)//HOP)
        if end-start < 300:
            continue
        inside = peaks[(peaks >= start) & (peaks < end)]
        if len(inside)<5:
            continue
        h,p = grid(dev[start:end], (inside-start).tolist())
        if h["basis"]!="estimated" or h.get("aligned_attack_weight",0) < .44:
            continue
        p0 = float(h["bpm"])
        spans.append(dict(start=a, end=b, bpm=p0, support=h["aligned_attack_weight"]))
        # A local marker indicates an observed attack near a grid point.
        # Never extrapolate beats across a gap in a multi-tempo arrangement.
        step = SR*60/(p0*HOP)
        for sample in p:
            target = start+sample/HOP
            j = int(inside[np.argmin(np.abs(inside-target))])
            if a <= to_frame(j*HOP,fps) < b and abs(j-target)<min(.12*step,6.8):
                ticks.append(j*HOP)
    global_info["local"] = spans
    if global_info["basis"]=="manual":
        return predicted
    tempos = [s["bpm"] for s in spans]
    different = any(abs(math.log2(u/v)-round(math.log2(u/v))) > .085
                    for u,v in zip(tempos,tempos[1:]))
    if different:
        global_info.update(basis="local attacks", bpm=None, phase_sample=None)
        global_info.pop("aligned_attack_weight",None)
        return sorted(set(ticks))
    if global_info["basis"]!="estimated":
        return predicted
    # A stable pulse is a hypothesis. Do not keep marking the silent lead-out.
    return [p for p in predicted if p>=max(0,(attacks[0]-6)*HOP) and p<=(attacks[-1]+6)*HOP]


def read_lrc(path, fps, n):
    text = Path(path).read_text(encoding="utf-8-sig")
    offset = re.search(r"\[offset:([+-]?\d+)\]", text, flags=re.I)
    ms = int(offset[1]) if offset else 0
    pat = re.compile(r"\[(\d+):(\d{1,2})(?:[.:](\d{1,4}))?\]")
    lines = []
    for s in text.splitlines():
        t = pat.sub("", s).strip()
        if not t:
            continue
        for m in pat.finditer(s):
            if int(m[2]) >= 60:
                raise ValueError("Seconds out of range in LRC time")
            f = Decimal("0." + (m[3] or "0"))
            pos = Decimal(int(m[1])*60+int(m[2])) + f + Decimal(ms)/1000
            frame = near(Fraction(pos) * fps)
            if 0 <= frame < n:
                lines.append(dict(frame=frame, text=t))
    if not lines:
        raise ValueError("No in-range LRC times. Confirm version, UTF-8 and offset.")
    return sorted(lines, key=lambda t: t["frame"])


def analyse(wav, out, fps, bpm=None, first_beat=None, lrc=None, beats=None):
    fps = fps_value(fps)
    x = pcm(wav)
    total = len(x)
    count = duration_frames(total, fps)
    env, novelty, dev, attacks = features(x)
    if beats and (bpm is not None or first_beat is not None):
        raise ValueError("Use a beat CSV or fixed tempo, not both")
    if first_beat is not None and (not math.isfinite(first_beat) or first_beat < 0 or near(Fraction(first_beat) * SR) >= total):
        raise ValueError("The first beat must be inside this recording")
    changes = sections(env, total, fps)
    pulse, samples = grid(dev, attacks, bpm, first_beat)
    samples = tempo_map(dev, attacks, changes, fps, pulse, samples)
    if beats:
        entries = read_table(beats)
        if not entries or "seconds" not in entries[0]:
            raise ValueError("A beat CSV needs a seconds column")
        samples = [near(Fraction(r["seconds"]) * SR) for r in entries]
        if not samples or samples != sorted(set(samples)) or min(samples) < 0 or max(samples) >= total:
            raise ValueError("Manual beats require ascending, distinct seconds inside the track")
        pulse = {"basis": "beat list", "candidates": pulse["candidates"]}
    rows = []
    for kind, track in [("attack", [i*HOP for i in attacks]), ("beat", samples)]:
        for sample in track:
            if not 0 <= sample < total:
                continue
            i = min(len(env)-1, int(round(sample / HOP)))
            rows.append(dict(frame=min(count-1, to_frame(sample, fps)), sample=sample,
                             seconds=f"{sample/SR:.6f}", event=kind,
                             band=["low","body","air"][int(np.argmax(novelty[i]))] if kind=="attack" else "",
                             strength=round(float(dev[i]),4), rms=round(float(env[i,0]),5)))
    rows.sort(key=lambda t: (t["sample"], t["event"]))
    table(out/"events.csv", rows, ["frame","sample","seconds","event","band","strength","rms"])
    lines = read_lrc(lrc, fps, count) if lrc else []
    write_json(out/"cues.json", lines)
    score = dict(schema=1, file="Audio/Mix.wav", fps=str(fps), sample_rate=SR, samples=total,
                 pcm_sha256=sound_id(x),
                 frames=count, grid=pulse, attacks=len(attacks), cues=len(lines),
                 section_starts=changes[:-1],
                 peak=round(float(np.abs(x.astype(np.int32)).max() / 32768.),6))
    write_json(out/"score.json", score)
    return score, rows

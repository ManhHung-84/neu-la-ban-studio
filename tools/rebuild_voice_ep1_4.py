#!/usr/bin/env python3
"""
Regenerates Northern Vietnamese male neural voice (vi-VN-NamMinhNeural) at +11% rate
(1.05x faster than previous +6%) for Episodes 1, 2, 3, 4 using a single clean
edge-tts request per episode (with WordBoundary timestamps -> exact sentence SRTs)
and fast O(N) -14 LUFS master.wav mixing.
"""
import asyncio
import json
import os
import subprocess
import sys
import wave
import edge_tts
import numpy as np

sys.path.insert(0, r"C:\Users\AN\.gemini\config\plugins\explainer-video\core\audio")
import mix_master
from synth_audio import SR

def fast_moving_avg(x, win):
    cs = np.concatenate(([0.0], np.cumsum(x, dtype=np.float64)))
    half = win // 2
    idx = np.arange(len(x))
    lo = np.clip(idx - half, 0, len(x))
    hi = np.clip(idx - half + win, 0, len(x))
    return (cs[hi] - cs[lo]) / np.maximum(1, hi - lo)

def fast_ducking(voice, total_n, duck_db=-9.0):
    env = np.ones(total_n, dtype=np.float64)
    if voice is None or len(voice) == 0:
        return env
    vlen = min(len(voice), total_n)
    mono_abs = np.max(np.abs(voice[:vlen]), axis=1)
    level = fast_moving_avg(mono_abs, max(1, int(0.12 * SR)))
    active = (level > 0.015).astype(np.float64)
    smooth = fast_moving_avg(active, max(1, int(0.22 * SR)))
    duck_gain = 10.0 ** (duck_db / 20.0)
    env[:vlen] = 1.0 - np.clip(smooth * 1.25, 0.0, 1.0) * (1.0 - duck_gain)
    return env

mix_master.compute_ducking_envelope = fast_ducking

STUDIO = r"C:\Users\AN\.gemini\antigravity\scratch\neu-la-ban-studio"
EP_LIST = [
    ("ep01-quay-lai-cap-3", "01"),
    ("ep02-chon-toc-do-moi-sang", "02"),
    ("ep03-thanh-pho-cam-ngu", "03"),
    ("ep04-quay-nguoc-60-giay", "04"),
]

def fmt_srt(sec):
    ms = max(0, int(round(sec * 1000)))
    h, r = divmod(ms, 3600000); m, r = divmod(r, 60000); s, ms = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def write_srt(items, path):
    lines = []
    for i, c in enumerate(items, 1):
        lines += [str(i), f"{fmt_srt(c['start'])} --> {fmt_srt(c['end'])}", c["text"], ""]
    open(path, "w", encoding="utf-8").write("\n".join(lines))

def parse_srt_texts(path):
    if not os.path.exists(path):
        return []
    blocks = open(path, encoding="utf-8").read().strip().split("\n\n")
    out = []
    for b in blocks:
        ls = [l.strip() for l in b.splitlines() if l.strip()]
        if len(ls) >= 3:
            out.append(" ".join(ls[2:]))
    return out

async def synth_full_episode(text, out_mp3):
    for attempt in range(1, 9):
        try:
            comm = edge_tts.Communicate(text, voice="vi-VN-NamMinhNeural", rate="+11%", boundary="WordBoundary")
            words = []
            with open(out_mp3, "wb") as f:
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        f.write(chunk["data"])
                    elif chunk["type"] == "WordBoundary":
                        s = chunk["offset"] / 1e7
                        d = chunk["duration"] / 1e7
                        words.append({"text": chunk["text"], "start": round(s, 3), "end": round(s + d, 3)})
            if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 4096:
                return words
        except Exception as e:
            print(f"  [retry {attempt}/8] edge-tts: {e}", flush=True)
            await asyncio.sleep(min(12.0, 3.0 * attempt))
    raise RuntimeError("Failed to synthesize vi-VN-NamMinhNeural after 8 attempts")

def map_lines_to_words(lines, words, total_dur):
    # Map each narration line proportionally to word timestamps for rock-solid sentence timings
    line_word_counts = [max(1, len(l.split())) for l in lines]
    total_w = sum(line_word_counts)
    cues = []
    if len(words) >= len(lines):
        acc = 0
        for idx, (line, wc) in enumerate(zip(lines, line_word_counts)):
            i0 = min(len(words) - 1, int(round(acc / total_w * len(words))))
            acc += wc
            i1 = min(len(words) - 1, max(i0, int(round(acc / total_w * len(words))) - 1))
            s = words[i0]["start"] if idx > 0 else words[0]["start"]
            e = words[i1]["end"] if idx < len(lines) - 1 else total_dur
            cues.append({"text": line, "start": round(s, 3), "end": round(max(s + 0.5, e), 3)})
    else:
        acc = 0
        for line, wc in zip(lines, line_word_counts):
            s = acc / total_w * total_dur
            acc += wc
            e = acc / total_w * total_dur
            cues.append({"text": line, "start": round(s, 3), "end": round(e, 3)})
    return cues

async def main():
    timings_path = os.path.join(STUDIO, "tools", "ep2_5_timings.json")
    timings = json.load(open(timings_path, encoding="utf-8")) if os.path.exists(timings_path) else {}

    for ep_id, num in EP_LIST:
        ep_dir = os.path.join(STUDIO, "episodes", ep_id)
        out_dir = os.path.join(ep_dir, "out")
        cap_path = os.path.join(out_dir, "captions.json")
        if os.path.exists(cap_path):
            prev = json.load(open(cap_path, encoding="utf-8"))
            if prev.get("voice") == "vi-VN-NamMinhNeural" and prev.get("rate") == "+11%":
                print(f"SKIP {ep_id} (already vi-VN-NamMinhNeural +11%, total={prev.get('total_duration')}s)", flush=True)
                timings[ep_id] = {"dur": prev["duration"], "total_dur": prev["total_duration"], "cues": len(prev["cues"]), "starts": [c["start"] for c in prev["cues"]]}
                continue
        narration_lines = [l.strip() for l in open(os.path.join(ep_dir, "narration.txt"), encoding="utf-8") if l.strip()]
        full_text = " ".join(narration_lines)

        out_mp3 = os.path.join(out_dir, "voice.mp3")
        out_wav = os.path.join(out_dir, "voice.wav")
        print(f"Synthesizing {ep_id} (vi-VN-NamMinhNeural, +11%)...", flush=True)
        words = await synth_full_episode(full_text, out_mp3)

        subprocess.run(["ffmpeg", "-y", "-i", out_mp3, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(out_wav, "rb") as wf:
            dur = round(wf.getnframes() / wf.getframerate(), 3)
        total_dur = round(dur + 1.2, 1)

        # Preserve existing EN lines if present
        en_srt_path = os.path.join(out_dir, f"ep{num}_en.srt")
        en_lines = parse_srt_texts(en_srt_path)

        cues = map_lines_to_words(narration_lines, words, dur)
        write_srt(cues, os.path.join(out_dir, f"ep{num}_vi.srt"))
        if en_lines:
            en_cues = [{"start": c["start"], "end": c["end"], "text": en_lines[i] if i < len(en_lines) else c["text"]}
                       for i, c in enumerate(cues)]
            write_srt(en_cues, en_srt_path)

        json.dump({"duration": dur, "total_duration": total_dur, "voice": "vi-VN-NamMinhNeural", "rate": "+11%", "cues": cues},
                  open(os.path.join(out_dir, "captions.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)

        sfx_cycle = ["chime", "whoosh", "pop", "riser", "sub_drop", "whoosh", "chime", "pop"]
        events = [{"t": 0.15, "sfx": "chime", "gain": 0.45}]
        for idx, c in enumerate(cues[1:], 1):
            events.append({"t": round(c["start"], 2), "sfx": sfx_cycle[idx % len(sfx_cycle)], "gain": 0.46})
        json.dump(events, open(os.path.join(out_dir, "events.json"), "w", encoding="utf-8"), indent=2)

        mix_master.build_master_mix(
            duration=total_dur,
            out_wav=os.path.join(out_dir, "master.wav"),
            bgm_style="editorial_pulse",
            bgm_gain=0.22,
            events=events,
            voice_path=out_wav,
        )

        timings[ep_id] = {"dur": dur, "total_dur": total_dur, "cues": len(cues), "starts": [c["start"] for c in cues]}
        print(f"  DONE {ep_id}: voice={dur}s (vi-VN-NamMinhNeural +11%), total={total_dur}s", flush=True)
        await asyncio.sleep(5.0)

    json.dump(timings, open(timings_path, "w", encoding="utf-8"), indent=2)
    print("ALL 4 EPISODES NORTHERN MALE VOICE (+11%) DONE!", flush=True)

asyncio.run(main())

#!/usr/bin/env python3
"""
Batch builder for Episodes 2, 3, 4, 5:
1. Writes narration.txt, events.json, publish_meta.json
2. Generates vi-VN-NamMinhNeural voice.wav, captions.json, epXX_vi.srt, epXX_en.srt
3. Fast-mixes -14 LUFS master.wav (voice + ducked BGM + Foley SFX)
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

# O(N) fast moving-average ducking envelope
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

EPISODES = [
    {
        "id": "ep02-chon-toc-do-moi-sang",
        "num": "02",
        "publish_at": "2026-12-26T19:00:00+07:00",
        "bgm": "editorial_pulse",
        "title": "Nếu Mỗi Sáng Bạn Được Tự Chọn TỐC ĐỘ Của Mình Thì Sao?",
        "description": "Sáng nay bạn xoay chiếc đồng hồ trên cổ tay sang mức 500 km/h. Đối thủ vừa bước được 3 bước thì bạn đã về đích và đứng cầm dây chờ sẵn.\n\nNhưng giữa tốc độ nhanh nhất thế giới và tốc độ chậm nhất... đâu mới là lựa chọn khiến bạn hạnh phúc nhất? Bình luận mức tốc độ bạn sẽ chọn sáng mai nhé!",
        "tags": ["nếu là bạn", "chọn tốc độ mỗi sáng", "siêu năng lực tốc độ", "sẽ ra sao nếu", "hoạt hình kể chuyện", "what if you"],
        "pin_comment": "Sáng mai thức dậy, nếu được xoay đồng hồ chọn tốc độ cho cả ngày, bạn chọn mức nào?\n⚡ 100x — Xong việc trong 5 phút, đi khắp thế giới\n🐢 0.5x — Kéo dài khoảnh khắc bên người thương\n🎯 Tùy tình huống (kể việc đầu tiên bạn làm ở bên dưới nhé!) 👇",
        "vi_lines": [
            "Nếu mỗi sáng thức dậy, bạn được xoay một chiếc đồng hồ để tự chọn tốc độ của mình trong ngày hôm đó. Sáng nay, bạn chọn 500 kilômét một giờ.",
            "Trên đường chạy thể dục, cậu bạn hay bắt nạt mới bước được ba bước, thì bạn đã chạy xong cả vòng sân và đứng cầm dây về đích chờ sẵn.",
            "Cả trường chết lặng nhìn đồng hồ bấm giờ: hai phẩy chín giây, trong khi người về nhì mất tới năm mươi hai giây.",
            "Những ngày sau đó, bạn làm bài kiểm tra trong mười giây, dọn sạch nhà trong nửa phút, và đi khắp thành phố trước khi ly cà phê kịp nguội.",
            "Mọi thứ đều nhanh hơn, nhưng kỳ lạ thay, bạn bắt đầu thấy thế giới xung quanh đứng im lạnh lẽo, và không ai theo kịp câu chuyện của bạn.",
            "Cho đến một buổi tối, bạn thử xoay kim đồng hồ ngược lại về mức không phẩy năm lần, chậm hơn bình thường một nửa.",
            "Lần đầu tiên sau nhiều năm, bạn nghe rõ tiếng cười trong bữa cơm tối, và nhận ra: siêu năng lực thật sự không phải là đi thật nhanh, mà là biết lúc nào nên chậm lại.",
            "Còn bạn, nếu sáng mai được chọn tốc độ cho riêng mình, bạn sẽ chọn nhanh gấp trăm lần hay chậm lại một nửa? Kể lại bên dưới nhé!"
        ],
        "en_lines": [
            "What if every morning when you woke up, you could turn a dial to choose your speed for the day? Today, you chose 500 kilometers per hour.",
            "On the school running track, the bully had barely taken three steps before you finished the whole lap and stood holding the finish tape.",
            "The entire school froze staring at the stopwatch: 2.9 seconds, while second place took 52 seconds.",
            "Over the next few days, you finished exams in ten seconds, cleaned the whole house in half a minute, and crossed the city before your coffee cooled.",
            "Everything was faster, yet strangely, the world around you started feeling frozen and lonely, and nobody could keep up with you.",
            "Until one evening, you turned the dial backward to 0.5x, half of normal speed.",
            "For the first time in years, you truly heard the laughter at family dinner, and realized: the real superpower isn't moving fast, it's knowing when to slow down.",
            "What about you — if you could choose your speed tomorrow morning, would you go 100x faster or half as slow? Tell us below!"
        ]
    },
    {
        "id": "ep03-thanh-pho-cam-ngu",
        "num": "03",
        "publish_at": "2026-12-27T19:00:00+07:00",
        "bgm": "editorial_pulse",
        "title": "Ở Thành Phố Này, Ai NGỦ QUÁ 10 PHÚT Sẽ Bị Đuổi Khỏi Nhà...",
        "description": "Chào mừng đến với thành phố không bao giờ tắt đèn — nơi đồng hồ trên cổ tay bạn sẽ hú còi báo động nếu mắt bạn nhắm quá 10 phút.\n\nNhưng đằng sau luật cấm ngủ điên rồ ấy là một bí mật không ai ngờ tới. Bạn trụ được bao lâu ở thành phố này? Bình luận bên dưới nhé!",
        "tags": ["nếu là bạn", "thành phố cấm ngủ", "ở thành phố này", "sẽ ra sao nếu", "hoạt hình kể chuyện", "what if you"],
        "pin_comment": "Thử tưởng tượng bạn sống ở thành phố CẤM NGỦ quá 10 phút — bạn nghĩ mình trụ được bao lâu?\n☕ 1 ngày là gục\n🔥 3 ngày nhờ cà phê đặc\n🕵️ Tìm ngay căn phòng bí mật để ngủ trộm (comment cách sinh tồn của bạn nhé!) 👇",
        "vi_lines": [
            "Ở thành phố này, có một điều luật kỳ lạ: bất kỳ ai ngủ quá mười phút liên tục sẽ lập tức bị đuổi khỏi nhà.",
            "Trên cổ tay mỗi người đều gắn một chiếc vòng đo nhịp tim. Chỉ cần bạn nhắm mắt đến phút thứ chín, đèn đỏ sẽ nhấp nháy và còi báo động vang lên khắp phố.",
            "Chính quyền nói rằng không ngủ giúp thành phố giàu gấp đôi thế giới bên ngoài. Quán cà phê mở cửa hai mươi bốn giờ, và giường ngủ bị cấm bán hoàn toàn.",
            "Nhưng đến ngày thứ ba, bạn bắt đầu thấy mọi người đi lại như những cái bóng: không ai còn cười, không ai còn nhớ giấc mơ là gì.",
            "Đêm hôm đó, bạn vô tình phát hiện một cánh cửa bí mật dưới tầng hầm thư viện cũ, nơi hàng trăm người đang lặng lẽ thay phiên nhau canh gác để người khác được ngủ trọn một tiếng.",
            "Và người đứng gác ngoài cửa đêm ấy lại chính là thị trưởng, kẻ đã ký luật cấm ngủ năm xưa.",
            "Ông mỉm cười buồn bã nói rằng: tiền bạc có thể mua được ánh đèn sáng suốt đêm, nhưng không gì mua nổi một giấc ngủ bình yên.",
            "Nếu bạn bị đưa đến thành phố cấm ngủ này, bạn nghĩ mình sẽ trụ được bao nhiêu tiếng? Bình luận bên dưới nhé!"
        ],
        "en_lines": [
            "In this city, there is one strange law: anyone who sleeps for more than ten minutes straight is immediately evicted from their home.",
            "Every citizen wears a heartbeat bracelet. The moment your eyes close for nine minutes, red lights flash and sirens echo down the street.",
            "The authorities claim sleeplessness makes the city twice as rich as the outside world. Coffee shops stay open 24 hours, and beds are completely banned.",
            "By day three, however, everyone begins walking like hollow shadows: nobody smiles anymore, and nobody remembers what a dream feels like.",
            "That night, you accidentally discover a secret door beneath the old library basement, where hundreds quietly take turns standing watch so others can sleep one full hour.",
            "And the person guarding the door that night turns out to be the mayor himself, the very man who signed the sleep ban.",
            "He smiles sadly and says: money can keep the streetlights glowing all night, but nothing can buy a peaceful night's sleep.",
            "If you were dropped into this sleepless city, how many hours do you think you'd last? Comment below!"
        ]
    },
    {
        "id": "ep04-quay-nguoc-60-giay",
        "num": "04",
        "publish_at": "2026-12-28T19:00:00+07:00",
        "bgm": "editorial_pulse",
        "title": "Sẽ Ra Sao Nếu Bạn Quay Ngược Thời Gian Được Đúng 60 GIÂY Mỗi Ngày?",
        "description": "Mỗi ngày bạn chỉ có đúng 1 lần bấm nút quay ngược 60 giây. Nghe tưởng nhỏ, nhưng chỉ 1 phút thôi cũng đủ thay đổi cả cuộc đời bạn.\n\nNếu hôm nay nút 60 giây sáng lên trên tay bạn, bạn sẽ giữ nó cho khoảnh khắc nào? Bình luận bên dưới nhé!",
        "tags": ["nếu là bạn", "quay ngược thời gian 60 giây", "siêu năng lực thời gian", "sẽ ra sao nếu", "hoạt hình kể chuyện", "what if you"],
        "pin_comment": "Nếu hôm nay bạn có đúng 1 lần bấm nút quay ngược 60 GIÂY, bạn sẽ dùng vào việc gì?\n😂 Né 1 pha quê độ / lỡ miệng\n📈 Chốt 1 quyết định quan trọng\n❤️ Gặp hoặc nói lời quan trọng với 1 người (kể bên dưới nhé!) 👇",
        "vi_lines": [
            "Sẽ ra sao nếu mỗi ngày bạn có đúng một lần bấm nút quay ngược thời gian sáu mươi giây?",
            "Tuần đầu tiên, bạn dùng nó cho những chuyện nhỏ nhặt: cứu ly trà sữa vừa rơi xuống đất, né vũng nước bắn lên áo, hay rút lại một câu lỡ miệng trước cả lớp.",
            "Bạn bắt đầu nghĩ rằng mình là người hoàn hảo nhất thế giới, vì chẳng bao giờ phạm sai lầm nữa.",
            "Cho đến một chiều mưa ở nhà ga, bạn mải nhìn điện thoại mà không kịp ôm người thân trước khi cánh cửa tàu đóng sập lại.",
            "Con tàu lăn bánh, và bạn chợt nhớ ra: hôm nay bạn đã lỡ dùng mất sáu mươi giây hồi sáng chỉ để tránh một pha trượt chân nhỏ.",
            "Lần đầu tiên, nút bấm trên cổ tay bạn tối đen, và bạn đứng lặng nhìn chuyến tàu khuất dần sau màn mưa.",
            "Từ ngày hôm sau, bạn không còn vội bấm nút tua ngược nữa. Bạn học cách sống thật trọn vẹn trong từng phút hiện tại, để chẳng bao giờ phải hối tiếc.",
            "Còn bạn, nếu hôm nay có đúng một lần quay ngược sáu mươi giây, bạn sẽ giữ nó cho khoảnh khắc nào? Kể lại bên dưới nhé!"
        ],
        "en_lines": [
            "What if every single day, you had exactly one button press to rewind time by sixty seconds?",
            "During the first week, you use it for tiny things: catching a dropped milk tea, dodging a muddy puddle, or taking back an awkward slip of the tongue.",
            "You start thinking you're the most flawless person alive, because you never make a mistake anymore.",
            "Until one rainy afternoon at the train station, you're too busy looking at your phone to hug someone you love before the train doors slam shut.",
            "The train pulls away, and it hits you: you already wasted today's sixty seconds this morning just to avoid a tiny stumble.",
            "For the very first time, the button on your wrist stays completely dark as you watch the train vanish into the rain.",
            "From the next day on, you stop rushing to hit rewind. You learn to live fully in every present minute so you never have to regret it.",
            "What about you — if you had one 60-second rewind today, which moment would you save it for? Tell us below!"
        ]
    },
    {
        "id": "ep05-nghe-thay-suy-nghi",
        "num": "05",
        "publish_at": "2026-12-29T19:00:00+07:00",
        "bgm": "editorial_pulse",
        "title": "Sẽ Ra Sao Nếu Bạn Nghe Thấy SUY NGHĨ THẬT Của Mọi Người Trong 5 Mét?",
        "description": "Mỗi khi ai đó bước vào vòng tròn 5 mét quanh bạn, mọi suy nghĩ giấu kín của họ đều vang lên rõ mồn một.\n\nBạn tưởng đó là siêu năng lực đọc vị thiên hạ — cho đến khi bạn bước ra phố đông. Bạn có dám sở hữu năng lực này không? Bình luận bên dưới nhé!",
        "tags": ["nếu là bạn", "đọc suy nghĩ người khác", "siêu năng lực tâm trí", "sẽ ra sao nếu", "hoạt hình kể chuyện", "what if you"],
        "pin_comment": "Nếu được tặng năng lực nghe thấy SUY NGHĨ THẬT trong bán kính 5 mét (nhưng KHÔNG TẮT ĐƯỢC), bạn có nhận không?\n✅ Nhận ngay — biết hết ai thật lòng\n❌ Từ chối — nghe nhiều quá sẽ mệt đầu\nBình luận lựa chọn của bạn nhé! 👇",
        "vi_lines": [
            "Sẽ ra sao nếu từ sáng nay, bạn nghe thấy toàn bộ suy nghĩ thật của bất kỳ ai đứng trong bán kính năm mét quanh mình?",
            "Người đồng nghiệp cười tươi khen chiếc áo mới của bạn đẹp quá, nhưng trong đầu họ lại vang lên câu: màu này chói thật đấy.",
            "Ban đầu bạn thấy cực kỳ thú vị. Bạn biết trước câu hỏi của sếp, đọc vị được người nói dối, và chẳng ai có thể qua mặt bạn nữa.",
            "Nhưng chỉ sau ba ngày, năng lực ấy biến thành cơn ác mộng. Giữa con phố đông người, hàng trăm dòng suy nghĩ lo âu, ghen tị và mệt mỏi ập vào đầu bạn không cách nào tắt được.",
            "Bạn trốn vào góc quán vắng, ước gì mình chưa từng nghe thấy điều gì cả.",
            "Đúng lúc đó, một người bạn cũ bước tới đặt ly nước ấm xuống bàn và hỏi thăm bạn có ổn không.",
            "Và kỳ diệu thay, trong đầu họ vang lên đúng y hệt một câu duy nhất: mình mong cậu thật sự ổn. Giữa thế giới đầy mặt nạ, một người thật lòng là đủ rồi.",
            "Còn bạn, nếu được chọn sở hữu năng lực đọc suy nghĩ trong năm mét nhưng không thể tắt đi, bạn có dám nhận không? Bình luận bên dưới nhé!"
        ],
        "en_lines": [
            "What if starting this morning, you could hear every true thought of anyone standing within five meters of you?",
            "A coworker smiles brightly and compliments your new shirt, while their mind echoes: that color is way too loud.",
            "At first it feels incredible. You predict your boss's questions, spot every liar instantly, and nobody can fool you anymore.",
            "Yet after just three days, the gift turns into a nightmare. On a crowded street, hundreds of anxious, jealous, exhausted thoughts flood your head with no off switch.",
            "You hide in the corner of a quiet cafe, wishing you had never heard a single thought.",
            "Right then, an old friend walks over, sets down a warm cup, and asks if you're doing okay.",
            "And miraculously, their mind echoes the exact same single sentence: I truly hope you're okay. In a world full of masks, one genuine person is enough.",
            "What about you — if you could read minds within five meters with no way to turn it off, would you still take it? Comment below!"
        ]
    }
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

async def _edge_stream(text, out_mp3):
    comm = edge_tts.Communicate(text, voice="vi-VN-NamMinhNeural", rate="+6%", boundary="WordBoundary")
    with open(out_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])

async def synth_sentence(text, out_mp3):
    for attempt in range(1, 3):
        try:
            await asyncio.wait_for(_edge_stream(text, out_mp3), timeout=10.0)
            if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 512:
                return "vi-VN-NamMinhNeural"
        except Exception:
            await asyncio.sleep(0.5)
    # Fast, reliable fallback: gTTS Vietnamese
    from gtts import gTTS
    gTTS(text=text, lang="vi").save(out_mp3)
    return "gTTS-vi"

async def synth_episode_lines(vi_lines, out_wav):
    import tempfile
    parts = []
    cues = []
    cur_t = 0.0
    pause_s = 0.32
    pause_samples = np.zeros((int(pause_s * SR), 2), dtype=np.int16)
    with tempfile.TemporaryDirectory() as td:
        for i, line in enumerate(vi_lines):
            mp3_p = os.path.join(td, f"s_{i}.mp3")
            wav_p = os.path.join(td, f"s_{i}.wav")
            await synth_sentence(line, mp3_p)
            subprocess.run(["ffmpeg", "-y", "-i", mp3_p, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", wav_p],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            with wave.open(wav_p, "rb") as wf:
                raw = wf.readframes(wf.getnframes())
                arr = np.frombuffer(raw, dtype=np.int16).reshape(-1, 2)
            dur = len(arr) / SR
            cues.append({"text": line, "start": round(cur_t, 3), "end": round(cur_t + dur, 3)})
            parts.append(arr)
            cur_t += dur
            if i < len(vi_lines) - 1:
                parts.append(pause_samples)
                cur_t += pause_s
    full = np.concatenate(parts, axis=0)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(full.tobytes())
    return cues, round(len(full) / SR, 3)

async def main():
    summary = {}
    for ep in EPISODES:
        ep_dir = os.path.join(STUDIO, "episodes", ep["id"])
        out_dir = os.path.join(ep_dir, "out")
        os.makedirs(out_dir, exist_ok=True)

        narration_text = "\n".join(ep["vi_lines"]) + "\n"
        open(os.path.join(ep_dir, "narration.txt"), "w", encoding="utf-8").write(narration_text)

        out_wav = os.path.join(out_dir, "voice.wav")
        cues, dur = await synth_episode_lines(ep["vi_lines"], out_wav)
        total_dur = round(dur + 1.2, 1)

        # Write VI & EN SRTs
        write_srt(cues, os.path.join(out_dir, f"ep{ep['num']}_vi.srt"))
        en_cues = []
        for i, c in enumerate(cues):
            en_text = ep["en_lines"][i] if i < len(ep["en_lines"]) else c["text"]
            en_cues.append({"start": c["start"], "end": c["end"], "text": en_text})
        write_srt(en_cues, os.path.join(out_dir, f"ep{ep['num']}_en.srt"))

        # Save captions.json
        json.dump({"duration": dur, "total_duration": total_dur, "voice": "vi-VN-NamMinhNeural", "cues": cues},
                  open(os.path.join(out_dir, "captions.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)

        # Build synced Foley events at sentence transitions
        sfx_cycle = ["chime", "whoosh", "pop", "riser", "sub_drop", "whoosh", "chime", "pop"]
        events = [{"t": 0.15, "sfx": "chime", "gain": 0.45}]
        for idx, c in enumerate(cues[1:], 1):
            events.append({"t": round(c["start"], 2), "sfx": sfx_cycle[idx % len(sfx_cycle)], "gain": 0.46})
        json.dump(events, open(os.path.join(out_dir, "events.json"), "w", encoding="utf-8"), indent=2)

        # Mix -14 LUFS master.wav
        mix_master.build_master_mix(
            duration=total_dur,
            out_wav=os.path.join(out_dir, "master.wav"),
            bgm_style=ep["bgm"],
            bgm_gain=0.22,
            events=events,
            voice_path=out_wav,
        )

        # Write publish_meta.json
        meta = {
            "episode_id": ep["id"],
            "video_path": f"out/{ep['id']}-1080p.mp4",
            "thumbnail_path": "out/poster.jpg",
            "title": ep["title"],
            "description": ep["description"],
            "tags": ep["tags"],
            "category_id": "24",
            "default_language": "vi",
            "default_audio_language": "vi",
            "made_for_kids": False,
            "publish_at": ep["publish_at"],
            "subtitles": [
                {"lang": "vi", "name": "Tiếng Việt", "path": f"out/ep{ep['num']}_vi.srt"},
                {"lang": "en", "name": "English", "path": f"out/ep{ep['num']}_en.srt"},
            ],
            "pin_comment": ep["pin_comment"],
        }
        json.dump(meta, open(os.path.join(ep_dir, "publish_meta.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)

        summary[ep["id"]] = {"dur": dur, "total_dur": total_dur, "cues": len(cues), "starts": [c["start"] for c in cues]}
        print(f"DONE {ep['id']}: voice={dur}s, total={total_dur}s, cues={len(cues)}")

    json.dump(summary, open(os.path.join(STUDIO, "tools", "ep2_5_timings.json"), "w", encoding="utf-8"), indent=2)

asyncio.run(main())

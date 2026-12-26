---
name: neu-la-ban-director
description: >-
  Production, illustration, and storytelling skill for the Vietnamese POV YouTube channel "NẾU LÀ BẠN" (@BanChuyenKe).
  Use when scripting, illustrating backgrounds/thumbnails, animating the Coral-Hoodie Mascot, generating Vietnamese Edge-TTS narration + soft multilingual .srt subtitles, mixing -14 LUFS Foley/BGM audio, and rendering 16:9 1080p MP4 episodes modeled on @TOI-Histoire's global storytelling formula.
---

# NẾU LÀ BẠN — Channel Production & Illustration Skill

## 1. Brand & Mascot Bible
- **Channel:** `NẾU LÀ BẠN` (`@BanChuyenKe`)
- **Format:** `16:9` (`1920×1080`, 30 fps) widescreen storytelling.
- **Signature Mascot (`BẠN`):**
  - Pure-white round head (`#FFFFFF`), thick dark-navy outlines (`#141B38`, 4–5px at 1080p).
  - Large expressive anime-influenced eyes (supports states: `normal`, `smirk`, `shock`, `warm`, `closed_happy`, `blink`).
  - Signature **Coral-Orange Hoodie (`#FF6B2B`)** with darker fold shading (`#D94E14`) and crisp white drawstrings.
  - Blank-slate protagonist so every viewer projects themselves into `"BẠN"`.
- **Visual Style (Hybrid 2D Cartoon + Painterly Storybook):**
  - Painterly daytime/golden-hour 16:9 illustrated backgrounds (zero text in backgrounds, soft depth-of-field bokeh, vibrant warm palette).
  - Live-animated 2D Mascot & interactive props (clocks, exam sheets, paper airplanes, glowing petals, UI callouts) composited on HiDPI Canvas over parallax-moving backgrounds.
- **Global Localization Rule (CRITICAL):**
  - **NEVER burn hardcoded subtitles** into the 16:9 video frame.
  - Always export clean soft subtitle tracks (`epXX_vi.srt` + `epXX_en.srt`) so YouTube Multi-Language Audio Dubbing and auto-translated titles work worldwide.

## 2. Storytelling Formula (POV Ngôi Thứ 2)
1. **0:00–0:08 (In-Medias-Res Hook):** State the `"Nếu bạn có thể..."` premise immediately and drop straight into the most vivid visual turning point.
2. **Act Escalation:** Structure into 4–5 distinct emotional/dramatic beats (Wonder → Regret/Challenge → Action/Change → Unexpected Twist → Heartwarming Payoff).
3. **4th-Wall Micro-CTA (Mid/Late):** Playful, in-character nod to the viewer behind the screen rather than a robotic "please like and subscribe".
4. **Vietnamese Narration Pacing:** Natural conversational tone (`vi-VN-NamMinhNeural`, rate `+4%` to `+8%`), short punchy sentences with clear emotional pauses.

## 3. Standard Production Pipeline
1. **Script & Voiceover:** Write `narration.txt` → run `core/audio/tts_align.py --voice vi-VN-NamMinhNeural --rate +6%` using Python 3.12 (`EXPLAINER_PYTHON`) to produce `voice.wav`, `captions.json`, and `epXX_vi.srt`.
2. **Illustrated Backgrounds:** Generate cohesive 16:9 painterly backgrounds (`assets/bg_*.jpg`) with zero embedded text and soft bokeh.
3. **Deterministic Scene HTML:** Build `index.html` using `explainer-video` runtime (`stage.js`, `motion.js`, `cinema.js`) with `window.seekTo(t)`, parallax backgrounds, animated `drawMascot(...)`, particles, and `events` for procedural Foley.
4. **QA Gate:** Run `node core/render/readcheck.mjs <project/index.html> --aspect 16:9` and confirm `"passed": true`.
5. **Audio Master & 1080p MP4 Render:** Mix Foley + ducked ambient BGM + voiceover to `-14 LUFS` via `mix_master.py`, then render H.264 1080p MP4 via `render-video.mjs`.
6. **Visual Verification:** Extract 3 representative PNG frames with `ffmpeg` and inspect visually before delivery.
7. **Auto-Publish, Schedule & Pin Comment:**
   - Prepare `publish_meta.json` (`title`, `description`, `tags`, `publish_at` ISO-8601 `+07:00`, `poster.jpg` 1280×720, `epXX_vi.srt` & `epXX_en.srt`, and `pin_comment`).
   - Run `python tools/youtube_publish.py --meta <episode>/publish_meta.json --dry-run`, then upload & schedule via YouTube Data API v3 (`tools/youtube_publish.py`).
   - Register the one-shot auto-comment task via `tools/register_comment_task.ps1` (`publish_at + 2 min`), then pin the comment via YouTube Studio / browser agent once live (YouTube Data API v3 does not expose a pin endpoint).

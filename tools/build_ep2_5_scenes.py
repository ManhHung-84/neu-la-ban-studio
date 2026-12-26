#!/usr/bin/env python3
"""
Generates 4 bespoke, self-contained 16:9 1080p animated HTML scenes for Episodes 2, 3, 4, 5
using exact voiceover timings from tools/ep2_5_timings.json.
"""
import json
import os

STUDIO = r"C:\Users\AN\.gemini\antigravity\scratch\neu-la-ban-studio"
TIMINGS = json.load(open(os.path.join(STUDIO, "tools", "ep2_5_timings.json"), encoding="utf-8"))

SHARED_JS = r"""
import { ExplainerStage } from "/core/runtime/stage.js";
import { clamp, lerp, smoothstep, Easing, createRng } from "/core/runtime/motion.js";

function rrect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
}

// Perfected NẾU LÀ BẠN Signature Mascot (bust-up flush to bottom, outward raised hand, pointing hand)
function drawMascot(ctx, cx, cy, scale, t, opts = {}) {
  const {
    mood = "normal", // normal | shock | smirk | warm | determined | sad
    raiseHand = 0,
    pointFront = 0,
    tilt = 0,
    lookX = 0,
    lookY = 0
  } = opts;

  const breath = Math.sin(t * 2.6) * 4.5;
  const bob = Math.sin(t * 2.0) * 3.0;
  const blinkCycle = t % 3.4;
  const isBlinking = blinkCycle > 3.24 && blinkCycle < 3.36 && mood !== "shock";

  ctx.save();
  ctx.translate(cx, cy + bob);
  ctx.scale(scale, scale);
  ctx.rotate(tilt);

  const NAVY = "#141B38";
  const HOODIE = "#FF6B2B";
  const HOODIE_DARK = "#D94E14";
  const HOODIE_LIGHT = "#FF8B52";

  // --- TORSO ---
  ctx.save();
  ctx.translate(0, breath * 0.5);

  ctx.fillStyle = HOODIE_DARK;
  ctx.strokeStyle = NAVY;
  ctx.lineWidth = 7;
  ctx.beginPath();
  ctx.ellipse(0, 74, 88, 34, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = HOODIE;
  ctx.beginPath();
  ctx.moveTo(-106, 270);
  ctx.quadraticCurveTo(-114, 120, -68, 76);
  ctx.lineTo(68, 76);
  ctx.quadraticCurveTo(114, 120, 106, 270);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = HOODIE_LIGHT;
  ctx.beginPath();
  ctx.ellipse(-42, 108, 26, 12, -0.35, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = HOODIE_DARK;
  ctx.beginPath();
  ctx.moveTo(-58, 224);
  ctx.lineTo(-44, 152);
  ctx.lineTo(44, 152);
  ctx.lineTo(58, 224);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = HOODIE;
  ctx.beginPath();
  ctx.moveTo(-58, 76);
  ctx.quadraticCurveTo(0, 108, 58, 76);
  ctx.quadraticCurveTo(0, 92, -58, 76);
  ctx.fill();
  ctx.stroke();

  ctx.strokeStyle = NAVY;
  ctx.lineWidth = 10;
  ctx.lineCap = "round";
  ctx.beginPath();
  ctx.moveTo(-22, 94); ctx.quadraticCurveTo(-26, 122, -20, 146);
  ctx.moveTo(22, 94);  ctx.quadraticCurveTo(26, 122, 20, 146);
  ctx.stroke();
  ctx.strokeStyle = "#FFFFFF";
  ctx.lineWidth = 5;
  ctx.beginPath();
  ctx.moveTo(-22, 94); ctx.quadraticCurveTo(-26, 122, -20, 146);
  ctx.moveTo(22, 94);  ctx.quadraticCurveTo(26, 122, 20, 146);
  ctx.stroke();

  // Left arm (positive angle raises outward & upward)
  ctx.save();
  ctx.translate(-86, 106);
  const armAngle = lerp(0.28, 2.35, Easing.easeOutBack(clamp(raiseHand, 0, 1)));
  ctx.rotate(armAngle);
  ctx.fillStyle = HOODIE;
  ctx.strokeStyle = NAVY;
  ctx.lineWidth = 7;
  rrect(ctx, -20, -14, 42, 94, 20);
  ctx.fill();
  ctx.stroke();
  ctx.fillStyle = "#FFFFFF";
  ctx.beginPath();
  ctx.arc(0, 88, 22, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();
  ctx.restore();

  // Right arm (pointing forward when pointFront > 0)
  ctx.save();
  ctx.translate(86, 106);
  if (pointFront > 0.05) {
    const p = Easing.easeOutBack(clamp(pointFront, 0, 1));
    ctx.rotate(lerp(-0.28, -0.85, p));
    ctx.fillStyle = HOODIE;
    ctx.strokeStyle = NAVY;
    ctx.lineWidth = 7;
    rrect(ctx, -22, -14, 42, 84, 20);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#FFFFFF";
    ctx.beginPath();
    ctx.arc(4, 78, 24, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    rrect(ctx, -4, 86, 18, 28, 9);
    ctx.fill();
    ctx.stroke();
  } else {
    ctx.rotate(-0.28 + Math.sin(t * 2.2) * 0.04);
    ctx.fillStyle = HOODIE;
    ctx.strokeStyle = NAVY;
    ctx.lineWidth = 7;
    rrect(ctx, -22, -14, 42, 90, 20);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#FFFFFF";
    ctx.beginPath();
    ctx.arc(0, 84, 21, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  }
  ctx.restore();
  ctx.restore(); // end torso

  // --- HEAD ---
  ctx.save();
  ctx.translate(0, -28 + breath * 0.35);

  ctx.fillStyle = "#FFFFFF";
  ctx.strokeStyle = NAVY;
  ctx.lineWidth = 8;
  ctx.beginPath();
  ctx.arc(0, 0, 96, 0, Math.PI * 2);
  ctx.fill();

  ctx.save();
  ctx.clip();
  ctx.fillStyle = "#E2E8F0";
  ctx.beginPath();
  ctx.arc(24, 16, 94, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.beginPath();
  ctx.arc(-8, -8, 92, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  ctx.strokeStyle = NAVY;
  ctx.lineWidth = 8;
  ctx.beginPath();
  ctx.arc(0, 0, 96, 0, Math.PI * 2);
  ctx.stroke();

  ctx.fillStyle = "rgba(255, 107, 43, 0.18)";
  ctx.beginPath();
  ctx.ellipse(-48, 22, 16, 9, 0, 0, Math.PI * 2);
  ctx.ellipse(48, 22, 16, 9, 0, 0, Math.PI * 2);
  ctx.fill();

  for (const dir of [-1, 1]) {
    ctx.save();
    ctx.translate(dir * 34 + lookX * 5, -4 + lookY * 4);
    if (isBlinking || mood === "warm") {
      ctx.strokeStyle = NAVY;
      ctx.lineWidth = 6.5;
      ctx.lineCap = "round";
      ctx.beginPath();
      if (mood === "warm" && !isBlinking) {
        ctx.arc(0, 4, 16, Math.PI * 1.12, Math.PI * 1.88);
      } else {
        ctx.moveTo(-16, 2); ctx.quadraticCurveTo(0, 8, 16, 2);
      }
      ctx.stroke();
    } else {
      const eyeR = mood === "shock" ? 21 : 18;
      ctx.fillStyle = "#FFFFFF";
      ctx.strokeStyle = NAVY;
      ctx.lineWidth = 5;
      ctx.beginPath();
      ctx.ellipse(0, 0, eyeR, mood === "smirk" ? 13 : eyeR * 1.08, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = "#1E293B";
      ctx.beginPath();
      ctx.arc(lookX * 3, lookY * 2 + (mood === "smirk" ? 2 : 0), mood === "shock" ? 8 : 11, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = "#FFFFFF";
      ctx.beginPath();
      ctx.arc(lookX * 3 - 4, lookY * 2 - 4, 4.2, 0, Math.PI * 2);
      ctx.fill();

      if (mood === "smirk") {
        ctx.fillStyle = "#FFFFFF";
        ctx.fillRect(-20, -22, 40, 14);
        ctx.strokeStyle = NAVY;
        ctx.lineWidth = 5.5;
        ctx.beginPath();
        ctx.moveTo(-19, -8); ctx.lineTo(19, -8);
        ctx.stroke();
      }
    }

    ctx.strokeStyle = NAVY;
    ctx.lineWidth = 5.5;
    ctx.lineCap = "round";
    ctx.beginPath();
    if (mood === "shock") {
      ctx.moveTo(-16, -30); ctx.quadraticCurveTo(0, -39, 16, -30);
    } else if (mood === "determined") {
      ctx.moveTo(-16, dir === -1 ? -28 : -22); ctx.lineTo(16, dir === -1 ? -22 : -28);
    } else if (mood === "sad") {
      ctx.moveTo(-16, dir === -1 ? -22 : -30); ctx.lineTo(16, dir === -1 ? -30 : -22);
    } else {
      ctx.moveTo(-15, -26); ctx.quadraticCurveTo(0, -32, 15, -26);
    }
    ctx.stroke();
    ctx.restore();
  }

  ctx.strokeStyle = NAVY;
  ctx.lineWidth = 5.5;
  ctx.lineCap = "round";
  ctx.beginPath();
  if (mood === "shock") {
    ctx.fillStyle = "#991B1B";
    ctx.ellipse(0, 34, 13, 16, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  } else if (mood === "smirk") {
    ctx.moveTo(-18, 30); ctx.quadraticCurveTo(6, 40, 26, 22); ctx.stroke();
  } else if (mood === "warm") {
    ctx.moveTo(-22, 26); ctx.quadraticCurveTo(0, 46, 22, 26); ctx.stroke();
  } else if (mood === "sad") {
    ctx.moveTo(-16, 36); ctx.quadraticCurveTo(0, 24, 16, 36); ctx.stroke();
  } else {
    ctx.moveTo(-16, 30); ctx.quadraticCurveTo(0, 38, 16, 28); ctx.stroke();
  }

  ctx.restore();
  ctx.restore();
}

function drawStoryCard(ctx, x, y, w, h, title, subtitle, accentColor, scale = 1, rot = 0, alpha = 1) {
  if (alpha <= 0.01 || scale <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(x, y);
  ctx.rotate(rot);
  ctx.scale(scale, scale);

  ctx.fillStyle = "rgba(15, 23, 42, 0.28)";
  rrect(ctx, -w / 2 + 8, -h / 2 + 12, w, h, 24);
  ctx.fill();

  ctx.fillStyle = "#FFFFFF";
  ctx.strokeStyle = "#141B38";
  ctx.lineWidth = 6;
  rrect(ctx, -w / 2, -h / 2, w, h, 24);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = accentColor;
  rrect(ctx, -w / 2 + 12, -h / 2 + 12, w - 24, 16, 8);
  ctx.fill();

  ctx.fillStyle = "#0F172A";
  ctx.font = '900 42px "Segoe UI", Inter, sans-serif';
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(title, 0, -6);

  if (subtitle) {
    ctx.fillStyle = "#475569";
    ctx.font = '700 23px "Segoe UI", Inter, sans-serif';
    ctx.fillText(subtitle, 0, 38);
  }
  ctx.restore();
}

function drawWarmFlash(ctx, W, H, t, cutTime, dur = 0.38) {
  const dt = Math.abs(t - cutTime);
  if (dt < dur) {
    ctx.fillStyle = `rgba(255, 247, 237, ${(1 - dt / dur) * 0.62})`;
    ctx.fillRect(0, 0, W, H);
  }
}
"""

def wrap_html(title, body_js):
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
</head>
<body>
<script type="module">
{SHARED_JS}
{body_js}
</script>
</body>
</html>
"""

# ================= EPISODE 2: CHỌN TỐC ĐỘ MỖI SÁNG =================
t2 = TIMINGS["ep02-chon-toc-do-moi-sang"]
s2 = t2["starts"]
d2 = t2["total_dur"]
ep2_js = f"""
const DURATION = {d2};
const S = {json.dumps(s2)};
const st = new ExplainerStage({{ id: "ep02-speed", title: "Chọn Tốc Độ Mỗi Sáng", duration: DURATION, fps: 30, bg: "#0EA5E9" }});
const rng = createRng(202602);
const LINES = Array.from({{ length: 40 }}, () => ({{ y: rng() * 1080, len: 120 + rng() * 260, sp: 900 + rng() * 1400, x0: rng() * 1920 }}));

function drawSpeedDial(ctx, cx, cy, r, speedRatio, label) {{
  ctx.save();
  ctx.translate(cx, cy);
  ctx.fillStyle = "#FFFFFF";
  ctx.strokeStyle = "#141B38";
  ctx.lineWidth = 8;
  ctx.beginPath(); ctx.arc(0, 0, r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

  // Arc gauge
  ctx.lineWidth = 18;
  ctx.lineCap = "round";
  ctx.strokeStyle = "#E2E8F0";
  ctx.beginPath(); ctx.arc(0, 0, r - 28, Math.PI * 0.75, Math.PI * 2.25); ctx.stroke();

  const endA = lerp(Math.PI * 0.75, Math.PI * 2.25, clamp(speedRatio, 0, 1));
  ctx.strokeStyle = speedRatio > 0.6 ? "#FF6B2B" : "#0EA5E9";
  ctx.beginPath(); ctx.arc(0, 0, r - 28, Math.PI * 0.75, endA); ctx.stroke();

  // Needle
  ctx.save();
  ctx.rotate(endA);
  ctx.strokeStyle = "#141B38";
  ctx.lineWidth = 8;
  ctx.beginPath(); ctx.moveTo(-16, 0); ctx.lineTo(r - 44, 0); ctx.stroke();
  ctx.restore();

  ctx.fillStyle = "#141B38";
  ctx.beginPath(); ctx.arc(0, 0, 14, 0, Math.PI * 2); ctx.fill();

  ctx.fillStyle = "#0F172A";
  ctx.font = '900 36px "Segoe UI", Inter, sans-serif';
  ctx.textAlign = "center";
  ctx.fillText(label, 0, r * 0.56);
  ctx.restore();
}}

st.start((t, s) => {{
  const ctx = s.ctx, W = s.W, H = s.H;
  const cut1 = S[1] || 8.0, cut2 = S[3] || 22.0, cut3 = S[5] || 38.0, cut4 = S[7] || 52.0;

  if (t < cut1) {{
    // Act 1: Bright morning sky + Giant Speed Dial spinning to 500 km/h
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#38BDF8"); g.addColorStop(0.65, "#BAE6FD"); g.addColorStop(1, "#FEF3C7");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // Moving clouds
    ctx.fillStyle = "rgba(255,255,255,0.75)";
    for (let i = 0; i < 5; i++) {{
      const cx = ((i * 440 + t * 35) % (W + 300)) - 150;
      ctx.beginPath(); ctx.ellipse(cx, 180 + (i % 3) * 70, 140, 44, 0, 0, Math.PI * 2); ctx.fill();
    }}

    const dialP = Easing.easeOutCubic(clamp((t - 1.2) / 3.2, 0, 1));
    const kmh = Math.round(lerp(5, 500, dialP));
    drawSpeedDial(ctx, W * 0.28, H * 0.52, 195, dialP, `${{kmh}} KM/H`);
    st.drawChip("MỖI SÁNG · TỰ CHỌN TỐC ĐỘ", W * 0.28, H * 0.11, {{
      bg: "#FF6B2B", color: "#FFFFFF", size: 34, padX: 30, padY: 14, align: "center",
      family: '"Segoe UI", Inter, sans-serif'
    }});
    drawMascot(ctx, W * 0.72, H * 0.78, 1.54, t, {{ mood: t > 3.5 ? "smirk" : "normal", raiseHand: clamp((t - 4.0)/0.6, 0, 1), lookX: -0.5 }});
  }} else if (t < cut2) {{
    // Act 2: Stylized 3D-perspective Orange School Track + 2.9s vs 52s Scoreboard
    const lt = t - cut1;
    const sky = ctx.createLinearGradient(0, 0, 0, H * 0.48);
    sky.addColorStop(0, "#0284C7"); sky.addColorStop(1, "#BAE6FD");
    ctx.fillStyle = sky; ctx.fillRect(0, 0, W, H * 0.48);

    // Green stadium field
    ctx.fillStyle = "#22C55E"; ctx.fillRect(0, H * 0.46, W, H * 0.54);

    // Perspective orange running track trapezoid
    ctx.fillStyle = "#EA580C";
    ctx.beginPath();
    ctx.moveTo(W * 0.38, H * 0.46); ctx.lineTo(W * 0.62, H * 0.46);
    ctx.lineTo(W * 1.15, H); ctx.lineTo(-W * 0.15, H);
    ctx.closePath(); ctx.fill();

    // Animated lane lines
    ctx.strokeStyle = "rgba(255,255,255,0.82)";
    ctx.lineWidth = 6;
    for (let i = -2; i <= 2; i++) {{
      ctx.beginPath();
      ctx.moveTo(W * 0.5 + i * 52, H * 0.46);
      ctx.lineTo(W * 0.5 + i * 320, H);
      ctx.stroke();
    }}

    // Speed lines streaking across
    ctx.strokeStyle = "rgba(255,255,255,0.45)";
    ctx.lineWidth = 4;
    for (const l of LINES) {{
      const x = ((l.x0 - t * l.sp) % (W + 400) + (W + 400)) % (W + 400) - 200;
      ctx.beginPath(); ctx.moveTo(x, l.y); ctx.lineTo(x + l.len, l.y); ctx.stroke();
    }}

    // Scoreboard cards
    const scPop = Easing.easeOutBack(clamp((lt - 2.0) / 0.6, 0, 1));
    drawStoryCard(ctx, W * 0.24, H * 0.28, 390, 145, "HẠNG 1 · 2,9 GIÂY", "BẠN (500 KM/H)", "#FF6B2B", scPop, -0.03, 1);
    drawStoryCard(ctx, W * 0.76, H * 0.28, 390, 145, "HẠNG 2 · 52 GIÂY", "ĐỐI THỦ BẮT NẠT", "#64748B", scPop, 0.03, 1);

    drawMascot(ctx, W * 0.50, H * 0.79, 1.52, t, {{ mood: "smirk", raiseHand: clamp((lt - 1.5)/0.6, 0, 1) }});
  }} else if (t < cut3) {{
    // Act 3: Frozen blue-slate city (everything too fast, world stands still)
    const lt = t - cut2;
    const isLonely = t > (S[4] || (cut2 + 7.5));
    const g = ctx.createLinearGradient(0, 0, 0, H);
    if (isLonely) {{
      g.addColorStop(0, "#1E293B"); g.addColorStop(1, "#334155");
    }} else {{
      g.addColorStop(0, "#0EA5E9"); g.addColorStop(1, "#E0F2FE");
    }}
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // Stylized city skyline silhouettes
    ctx.fillStyle = isLonely ? "#0F172A" : "#0369A1";
    for (let i = 0; i < 14; i++) {{
      const bw = 110 + (i % 3) * 45;
      const bh = 220 + ((i * 97) % 340);
      ctx.fillRect(i * 145 - 20, H - bh, bw, bh);
    }}

    st.drawChip(isLonely ? "THẾ GIỚI ĐỨNG IM LẠNH LẼO..." : "10 GIÂY XONG BÀI · 30 GIÂY DỌN NHÀ", W * 0.50, H * 0.13, {{
      bg: isLonely ? "#141B38" : "#FF6B2B", color: isLonely ? "#94A3B8" : "#FFFFFF",
      size: 36, padX: 34, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});

    drawStoryCard(ctx, W * 0.24, H * 0.42, 370, 134, isLonely ? "0 NGƯỜI THEO KỊP" : "100x TỐC ĐỘ", isLonely ? "CÔ ĐƠN GIỮA ĐÁM ĐÔNG" : "MỌI THỨ TRONG CHỚP MẮT", isLonely ? "#64748B" : "#F59E0B", 1, -0.02, 1);
    drawMascot(ctx, W * 0.66, H * 0.79, 1.54, t, {{ mood: isLonely ? "sad" : "smirk", lookX: -0.4 }});
  }} else {{
    // Act 4 & Finale: Warm golden family dinner sunset + Dial turned to 0.5x!
    const lt = t - cut3;
    const isFinalQ = t >= cut4;
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#F97316"); g.addColorStop(0.45, "#FDBA74"); g.addColorStop(1, "#FEF3C7");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // Warm bokeh lights
    for (let i = 0; i < 24; i++) {{
      const bx = ((i * 197 + t * 14) % W);
      const by = ((i * 131 - t * 12) % H + H) % H;
      ctx.fillStyle = "rgba(255, 255, 255, 0.35)";
      ctx.beginPath(); ctx.arc(bx, by, 10 + (i % 4) * 8, 0, Math.PI * 2); ctx.fill();
    }}

    if (!isFinalQ) {{
      drawSpeedDial(ctx, W * 0.25, H * 0.50, 175, 0.12, "0.5x CHẬM LẠI");
      st.drawChip("BIẾT LÚC NÀO NÊN CHẬM LẠI", W * 0.58, H * 0.14, {{
        bg: "#141B38", color: "#FDE047", size: 38, padX: 34, padY: 16, align: "center",
        family: '"Segoe UI", Inter, sans-serif'
      }});
      drawMascot(ctx, W * 0.66, H * 0.79, 1.54, t, {{ mood: "warm", lookX: -0.2 }});
    }} else {{
      const pop = Easing.easeOutBack(clamp((t - cut4) / 0.55, 0, 1));
      drawStoryCard(ctx, W * 0.50, H * 0.22, 780, 152, "100x NHANH  hay  0.5x CHẬM?", "SÁNG MAI BẠN CHỌN TỐC ĐỘ NÀO? · NẾU LÀ BẠN", "#FF6B2B", pop, 0, 1);
      drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {{ mood: "smirk", pointFront: clamp((t - cut4) / 0.6, 0, 1) }});
    }}

    if (t > DURATION - 0.8) {{
      ctx.fillStyle = `rgba(15, 23, 42, ${{clamp((t - (DURATION - 0.8)) / 0.8, 0, 1)}})`;
      ctx.fillRect(0, 0, W, H);
    }}
  }}

  drawWarmFlash(ctx, W, H, t, cut1);
  drawWarmFlash(ctx, W, H, t, cut2);
  drawWarmFlash(ctx, W, H, t, cut3);
}});
"""

# ================= EPISODE 3: THÀNH PHỐ CẤM NGỦ =================
t3 = TIMINGS["ep03-thanh-pho-cam-ngu"]
s3 = t3["starts"]
d3 = t3["total_dur"]
ep3_js = f"""
const DURATION = {d3};
const S = {json.dumps(s3)};
const st = new ExplainerStage({{ id: "ep03-no-sleep", title: "Thành Phố Cấm Ngủ", duration: DURATION, fps: 30, bg: "#0F172A" }});

function drawSleeplessCity(ctx, W, H, t, alertPulse = 0) {{
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, "#0F172A"); g.addColorStop(0.6, "#1E1B4B"); g.addColorStop(1, "#312E81");
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

  // Sweeping searchlight beams
  for (let i = 0; i < 3; i++) {{
    ctx.save();
    ctx.translate(W * (0.2 + i * 0.3), H);
    ctx.rotate(Math.sin(t * 0.7 + i * 2.1) * 0.35);
    const lg = ctx.createLinearGradient(0, 0, 0, -H);
    lg.addColorStop(0, alertPulse > 0.2 ? "rgba(239,68,68,0.22)" : "rgba(56,189,248,0.18)");
    lg.addColorStop(1, "rgba(56,189,248,0)");
    ctx.fillStyle = lg;
    ctx.beginPath(); ctx.moveTo(-40, 0); ctx.lineTo(-180, -H); ctx.lineTo(180, -H); ctx.lineTo(40, 0); ctx.fill();
    ctx.restore();
  }}

  // Glowing buildings (100% lights ON 24/7)
  for (let i = 0; i < 13; i++) {{
    const bx = i * 155 - 10;
    const bw = 128;
    const bh = 280 + ((i * 113) % 360);
    const by = H - bh;
    ctx.fillStyle = "#1E293B";
    ctx.strokeStyle = "#334155";
    ctx.lineWidth = 3;
    ctx.fillRect(bx, by, bw, bh);
    ctx.strokeRect(bx, by, bw, bh);

    // Lit windows
    for (let r = 0; r < Math.floor(bh / 36) - 1; r++) {{
      for (let c = 0; c < 4; c++) {{
        ctx.fillStyle = ((r + c + i) % 5 === 0) ? "#38BDF8" : "#FDE047";
        ctx.fillRect(bx + 14 + c * 27, by + 18 + r * 32, 16, 18);
      }}
    }}
  }}
}}

st.start((t, s) => {{
  const ctx = s.ctx, W = s.W, H = s.H;
  const cut1 = S[2] || 15.0, cut2 = S[4] || 30.0, cut3 = S[6] || 46.0, cut4 = S[7] || 54.0;

  if (t < cut1) {{
    // Act 1: Sleepless City + Red Alert Countdown 09:59 -> 00:01
    const alertPulse = t > (S[1] || 7.0) ? (0.5 + 0.5 * Math.sin(t * 9.0)) : 0;
    drawSleeplessCity(ctx, W, H, t, alertPulse);

    if (alertPulse > 0) {{
      ctx.fillStyle = `rgba(239, 68, 68, ${{alertPulse * 0.16}})`;
      ctx.fillRect(0, 0, W, H);
    }}

    st.drawChip("THÀNH PHỐ CẤM NGỦ · QUÁ 10 PHÚT = ĐUỔI KHỎI NHÀ", W * 0.50, H * 0.10, {{
      bg: alertPulse > 0.5 ? "#DC2626" : "#FF6B2B", color: "#FFFFFF",
      size: 32, padX: 30, padY: 14, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});

    const rem = Math.max(1, Math.round(lerp(599, 540, clamp(t / cut1, 0, 1))));
    const mm = String(Math.floor(rem / 60)).padStart(2, "0");
    const ss = String(rem % 60).padStart(2, "0");
    drawStoryCard(ctx, W * 0.25, H * 0.44, 410, 150, `${{mm}}:${{ss}}`, "VÒNG TAY CẢNH BÁO NGỦ", "#EF4444", 1, -0.02, 1);

    drawMascot(ctx, W * 0.70, H * 0.79, 1.54, t, {{ mood: t > (S[1] || 7.0) ? "shock" : "determined", lookX: -0.4 }});
  }} else if (t < cut2) {{
    // Act 2: 24/7 Coffee vs Hollow Shadows
    const isShadow = t > (S[3] || (cut1 + 7.5));
    drawSleeplessCity(ctx, W, H, t, 0);
    if (isShadow) {{
      ctx.fillStyle = "rgba(15, 23, 42, 0.55)";
      ctx.fillRect(0, 0, W, H);
    }}

    st.drawChip(isShadow ? "NGÀY THỨ 3 · KHÔNG AI CÒN CƯỜI..." : "CÀ PHÊ 24/7 · CẤM BÁN GIƯỜNG NGỦ", W * 0.50, H * 0.12, {{
      bg: isShadow ? "#334155" : "#F59E0B", color: "#FFFFFF",
      size: 35, padX: 34, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});

    drawStoryCard(ctx, W * 0.24, H * 0.42, 380, 140, isShadow ? "0 GIẤC MƠ" : "GIÀU GẤP 2", isShadow ? "ĐI LẠI NHƯ NHỮNG CÁI BÓNG" : "NHƯNG CẤM NHẮM MẮT", isShadow ? "#64748B" : "#F59E0B", 1, -0.03, 1);
    drawMascot(ctx, W * 0.68, H * 0.79, 1.54, t, {{ mood: isShadow ? "sad" : "shock", lookX: -0.3 }});
  }} else if (t < cut3) {{
    // Act 3: Secret Underground Library Sanctuary (Warm Golden Lantern Glow!)
    const g = ctx.createRadialGradient(W * 0.5, H * 0.45, 60, W * 0.5, H * 0.5, W * 0.7);
    g.addColorStop(0, "#FEF3C7"); g.addColorStop(0.45, "#F59E0B"); g.addColorStop(1, "#1E293B");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // Floating warm lantern orbs
    for (let i = 0; i < 18; i++) {{
      const lx = (i * 125 + Math.sin(t + i) * 30) % W;
      const ly = 140 + (i % 5) * 140 + Math.cos(t * 0.8 + i) * 18;
      ctx.fillStyle = "rgba(255, 251, 235, 0.55)";
      ctx.beginPath(); ctx.arc(lx, ly, 12 + (i % 3) * 8, 0, Math.PI * 2); ctx.fill();
    }}

    const isMayor = t > (S[5] || (cut2 + 8.0));
    st.drawChip(isMayor ? "NGƯỜI ĐỨNG GÁC: CHÍNH LÀ THỊ TRƯỞNG!" : "CĂN PHÒNG BÍ MẬT DƯỚI THƯ VIỆN CŨ", W * 0.50, H * 0.12, {{
      bg: "#141B38", color: "#FDE047", size: 36, padX: 34, padY: 16, align: "center",
      family: '"Segoe UI", Inter, sans-serif'
    }});

    drawStoryCard(ctx, W * 0.76, H * 0.44, 410, 146, isMayor ? "BÍ MẬT THỊ TRƯỞNG" : "1 TIẾNG NGỦ TRỘM", isMayor ? "KẺ KÝ LUẬT CẤM NGỦ" : "THAY PHIÊN NHAU CANH GÁC", "#FF6B2B", 1, 0.03, 1);
    drawMascot(ctx, W * 0.34, H * 0.79, 1.54, t, {{ mood: isMayor ? "shock" : "warm", lookX: 0.4 }});
  }} else {{
    // Act 4: Peaceful Starry Night + Final Question
    const isFinalQ = t >= cut4;
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#0F172A"); g.addColorStop(0.55, "#1E3A8A"); g.addColorStop(1, "#38BDF8");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // Twinkling stars
    for (let i = 0; i < 45; i++) {{
      const sx = (i * 193) % W;
      const sy = (i * 97) % (H * 0.65);
      const a = 0.3 + 0.7 * Math.abs(Math.sin(t * 2.0 + i));
      ctx.fillStyle = `rgba(255, 255, 255, ${{a}})`;
      ctx.beginPath(); ctx.arc(sx, sy, 2 + (i % 3), 0, Math.PI * 2); ctx.fill();
    }}

    if (!isFinalQ) {{
      st.drawChip("KHÔNG GÌ MUA NỔI MỘT GIẤC NGỦ BÌNH YÊN", W * 0.50, H * 0.15, {{
        bg: "#141B38", color: "#FDE047", size: 38, padX: 36, padY: 16, align: "center",
        family: '"Segoe UI", Inter, sans-serif'
      }});
      drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {{ mood: "warm" }});
    }} else {{
      const pop = Easing.easeOutBack(clamp((t - cut4) / 0.55, 0, 1));
      drawStoryCard(ctx, W * 0.50, H * 0.22, 780, 152, "BẠN TRỤ ĐƯỢC BAO NHIÊU TIẾNG?", "Ở THÀNH PHỐ CẤM NGỦ · NẾU LÀ BẠN", "#FF6B2B", pop, 0, 1);
      drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {{ mood: "smirk", pointFront: clamp((t - cut4) / 0.6, 0, 1) }});
    }}

    if (t > DURATION - 0.8) {{
      ctx.fillStyle = `rgba(15, 23, 42, ${{clamp((t - (DURATION - 0.8)) / 0.8, 0, 1)}})`;
      ctx.fillRect(0, 0, W, H);
    }}
  }}

  drawWarmFlash(ctx, W, H, t, cut1);
  drawWarmFlash(ctx, W, H, t, cut2);
  drawWarmFlash(ctx, W, H, t, cut3);
}});
"""

# ================= EPISODE 4: QUAY NGƯỢC 60 GIÂY =================
t4 = TIMINGS["ep04-quay-nguoc-60-giay"]
s4 = t4["starts"]
d4 = t4["total_dur"]
ep4_js = f"""
const DURATION = {d4};
const S = {json.dumps(s4)};
const st = new ExplainerStage({{ id: "ep04-rewind60", title: "Quay Ngược 60 Giây", duration: DURATION, fps: 30, bg: "#0F172A" }});
const rng = createRng(202604);
const RAIN = Array.from({{ length: 90 }}, () => ({{ x0: rng() * 1920, y0: rng() * 1080, sp: 750 + rng() * 450, len: 26 + rng() * 24 }}));

st.start((t, s) => {{
  const ctx = s.ctx, W = s.W, H = s.H;
  const cut1 = S[3] || 20.0, cut2 = S[6] || 42.0, cut3 = S[7] || 50.0;

  if (t < cut1) {{
    // Act 1: Bright Daylight Golden-Cyan Rewind Portal + Glowing 60s Button
    const g = ctx.createRadialGradient(W * 0.5, H * 0.5, 40, W * 0.5, H * 0.5, W * 0.7);
    g.addColorStop(0, "#FFFBEB"); g.addColorStop(0.35, "#7DD3FC"); g.addColorStop(1, "#0369A1");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // Spinning rewind rings
    for (let i = 0; i < 5; i++) {{
      ctx.save();
      ctx.translate(W * 0.5, H * 0.5);
      ctx.rotate(-t * (0.4 + i * 0.12));
      ctx.strokeStyle = i % 2 === 0 ? "rgba(255,255,255,0.45)" : "rgba(255,107,43,0.4)";
      ctx.lineWidth = 5; ctx.setLineDash([30, 18]);
      ctx.beginPath(); ctx.arc(0, 0, 180 + i * 140, 0, Math.PI * 2); ctx.stroke();
      ctx.restore();
    }}

    const isWeek1 = t > (S[1] || 5.0);
    st.drawChip("QUAY NGƯỢC 60 GIÂY · CHỈ 1 LẦN MỖI NGÀY", W * 0.50, H * 0.11, {{
      bg: "#FF6B2B", color: "#FFFFFF", size: 35, padX: 34, padY: 16, align: "center",
      family: '"Segoe UI", Inter, sans-serif'
    }});

    drawStoryCard(ctx, W * 0.24, H * 0.42, 390, 144, "↺ 60 GIÂY", isWeek1 ? "CỨU LY TRÀ SỮA · NÉ LỠ MIỆNG" : "NÚT BẤM TRÊN CỔ TAY", "#0EA5E9", 1, -0.04, 1);
    if (t > (S[2] || 14.0)) {{
      drawStoryCard(ctx, W * 0.77, H * 0.42, 390, 144, "0 SAI LẦM!", "HOÀN HẢO TUYỆT ĐỐI?", "#F59E0B", 1, 0.04, 1);
    }}
    drawMascot(ctx, W * 0.50, H * 0.79, 1.54, t, {{ mood: "smirk", raiseHand: isWeek1 ? 1 : 0 }});
  }} else if (t < cut2) {{
    // Act 2: Rainy Evening Train Station + Train Departing + Darkened 0/1 Button!
    const lt = t - cut1;
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#0F172A"); g.addColorStop(0.55, "#1E293B"); g.addColorStop(1, "#334155");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // Passing departing train silhouette with glowing amber windows
    const trainX = lerp(W * 0.1, -W * 0.9, clamp(lt / (cut2 - cut1), 0, 1));
    ctx.fillStyle = "#1E293B";
    ctx.strokeStyle = "#475569";
    ctx.lineWidth = 4;
    rrect(ctx, trainX, H * 0.44, W * 1.4, 210, 24);
    ctx.fill(); ctx.stroke();
    for (let i = 0; i < 12; i++) {{
      ctx.fillStyle = "rgba(253, 224, 71, 0.72)";
      rrect(ctx, trainX + 45 + i * 210, H * 0.48, 140, 88, 12);
      ctx.fill();
    }}

    // Platform floor
    ctx.fillStyle = "#0F172A"; ctx.fillRect(0, H * 0.65, W, H * 0.35);

    // Animated diagonal rain streaks
    ctx.strokeStyle = "rgba(186, 230, 253, 0.35)";
    ctx.lineWidth = 2.5;
    for (const r of RAIN) {{
      const rx = ((r.x0 - t * 180) % W + W) % W;
      const ry = ((r.y0 + t * r.sp) % H);
      ctx.beginPath(); ctx.moveTo(rx, ry); ctx.lineTo(rx - 10, ry + r.len); ctx.stroke();
    }}

    const isEmpty = t > (S[4] || (cut1 + 7.5));
    st.drawChip(isEmpty ? "NÚT BẤM TỐI ĐEN · 0/1 LƯỢT HÔM NAY" : "CHIỀU MƯA NHÀ GA · CÁNH CỬA ĐÓNG SẬP", W * 0.50, H * 0.12, {{
      bg: isEmpty ? "#334155" : "#DC2626", color: "#FFFFFF", size: 35, padX: 34, padY: 16, align: "center",
      family: '"Segoe UI", Inter, sans-serif'
    }});

    drawStoryCard(ctx, W * 0.74, H * 0.36, 410, 144, isEmpty ? "ĐÃ HẾT LƯỢT!" : "CHUYẾN TÀU CUỐI", isEmpty ? "DÙNG MẤT HỒI SÁNG RỒI..." : "KHÔNG KỊP ÔM NGƯỜI THÂN", "#64748B", 1, 0.02, 1);
    drawMascot(ctx, W * 0.32, H * 0.79, 1.54, t, {{ mood: isEmpty ? "sad" : "shock", lookX: 0.4 }});
  }} else {{
    // Act 3: Warm Golden Sunrise + Live Fully in the Present + Final Question
    const isFinalQ = t >= cut3;
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#FB923C"); g.addColorStop(0.5, "#FDE68A"); g.addColorStop(1, "#E0F2FE");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // Rising sun glow
    ctx.fillStyle = "rgba(255, 255, 255, 0.55)";
    ctx.beginPath(); ctx.arc(W * 0.5, H * 0.65, 240, 0, Math.PI * 2); ctx.fill();

    if (!isFinalQ) {{
      st.drawChip("SỐNG TRỌN VẸN TRONG TỪNG PHÚT HIỆN TẠI", W * 0.50, H * 0.15, {{
        bg: "#141B38", color: "#FDE047", size: 38, padX: 36, padY: 16, align: "center",
        family: '"Segoe UI", Inter, sans-serif'
      }});
      drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {{ mood: "warm" }});
    }} else {{
      const pop = Easing.easeOutBack(clamp((t - cut3) / 0.55, 0, 1));
      drawStoryCard(ctx, W * 0.50, H * 0.22, 780, 152, "BẠN SẼ GIỮ 60 GIÂY CHO AI?", "NẾU HÔM NAY CÓ 1 LẦN TUA NGƯỢC · NẾU LÀ BẠN", "#FF6B2B", pop, 0, 1);
      drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {{ mood: "smirk", pointFront: clamp((t - cut3) / 0.6, 0, 1) }});
    }}

    if (t > DURATION - 0.8) {{
      ctx.fillStyle = `rgba(15, 23, 42, ${{clamp((t - (DURATION - 0.8)) / 0.8, 0, 1)}})`;
      ctx.fillRect(0, 0, W, H);
    }}
  }}

  drawWarmFlash(ctx, W, H, t, cut1);
  drawWarmFlash(ctx, W, H, t, cut2);
}});
"""

# ================= EPISODE 5: NGHE THẤY SUY NGHĨ TRONG 5 MÉT =================
t5 = TIMINGS["ep05-nghe-thay-suy-nghi"]
s5 = t5["starts"]
d5 = t5["total_dur"]
ep5_js = f"""
const DURATION = {d5};
const S = {json.dumps(s5)};
const st = new ExplainerStage({{ id: "ep05-mindread", title: "Nghe Thấy Suy Nghĩ Trong 5 Mét", duration: DURATION, fps: 30, bg: "#0EA5E9" }});

const NOISE_BUBBLES = [
  {{ x: 0.16, y: 0.28, txt: "MỆT QUÁ ĐI..." }},
  {{ x: 0.82, y: 0.26, txt: "SAO NÓ GIỎI THẾ?" }},
  {{ x: 0.22, y: 0.52, txt: "TRỄ GIỜ RỒI!" }},
  {{ x: 0.78, y: 0.50, txt: "ĐỪNG NHÌN MÌNH..." }},
  {{ x: 0.48, y: 0.22, txt: "TIỀN ĐÂU MÀ TRẢ?" }},
  {{ x: 0.14, y: 0.72, txt: "GHÉT THẬT SỰ!" }},
  {{ x: 0.85, y: 0.72, txt: "CHẲNG AI HIỂU..." }}
];

st.start((t, s) => {{
  const ctx = s.ctx, W = s.W, H = s.H;
  const cut1 = S[3] || 22.0, cut2 = S[5] || 38.0, cut3 = S[7] || 52.0;

  if (t < cut1) {{
    // Act 1: Bright Office/Daylight + Pulsing 5m Telepathy Radar Waves + Spoken vs Thought Contrast
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#E0F2FE"); g.addColorStop(1, "#BAE6FD");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // Concentric pulsing 5m radar circles around Mascot
    for (let i = 0; i < 4; i++) {{
      const p = (t * 0.55 + i * 0.25) % 1;
      ctx.strokeStyle = `rgba(2, 132, 199, ${{(1 - p) * 0.55}})`;
      ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.arc(W * 0.5, H * 0.72, 120 + p * 780, 0, Math.PI * 2);
      ctx.stroke();
    }}

    st.drawChip("BÁN KÍNH 5 MÉT · NGHE THẤY MỌI SUY NGHĨ THẬT", W * 0.50, H * 0.10, {{
      bg: "#0284C7", color: "#FFFFFF", size: 34, padX: 34, padY: 16, align: "center",
      family: '"Segoe UI", Inter, sans-serif'
    }});

    if (t > (S[1] || 6.0)) {{
      drawStoryCard(ctx, W * 0.24, H * 0.38, 410, 142, '"ÁO MỚI ĐẸP QUÁ!"', "LỜI KHEN NGOÀI MIỆNG", "#10B981", 1, -0.03, 1);
      drawStoryCard(ctx, W * 0.76, H * 0.38, 410, 142, '"CHÓI THẬT ĐẤY..."', "SUY NGHĨ THẬT TRONG ĐẦU", "#EF4444", 1, 0.03, 1);
    }}

    drawMascot(ctx, W * 0.50, H * 0.79, 1.54, t, {{ mood: t > (S[2] || 14.0) ? "smirk" : "shock" }});
  }} else if (t < cut2) {{
    // Act 2: Overwhelming Mind Noise Storm (Dark Indigo + Shaking Thought Bubbles)
    const lt = t - cut1;
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#1E1B4B"); g.addColorStop(1, "#312E81");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // Floating chaotic thought clouds
    for (let i = 0; i < NOISE_BUBBLES.length; i++) {{
      const b = NOISE_BUBBLES[i];
      const bx = W * b.x + Math.sin(t * 2.5 + i) * 18;
      const by = H * b.y + Math.cos(t * 2.1 + i) * 14;
      drawStoryCard(ctx, bx, by, 350, 102, b.txt, null, "#EF4444", 0.88, (i % 2 === 0 ? -1 : 1) * 0.04, 0.92);
    }}

    st.drawChip("KHÔNG CÁCH NÀO TẮT ĐƯỢC TIẾNG ỒN...", W * 0.50, H * 0.09, {{
      bg: "#DC2626", color: "#FFFFFF", size: 35, padX: 34, padY: 16, align: "center",
      family: '"Segoe UI", Inter, sans-serif'
    }});

    drawMascot(ctx, W * 0.50, H * 0.80, 1.54, t, {{ mood: "sad", tilt: Math.sin(t * 6.0) * 0.03 }});
  }} else {{
    // Act 3: Quiet Golden Cafe Glow + One Pure Genuine Thought + Final Question
    const isFinalQ = t >= cut3;
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#FDBA74"); g.addColorStop(0.5, "#FEF3C7"); g.addColorStop(1, "#FFFBEB");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // Soft warm light motes
    for (let i = 0; i < 22; i++) {{
      const mx = (i * 181 + t * 18) % W;
      const my = ((i * 113 - t * 14) % H + H) % H;
      ctx.fillStyle = "rgba(255, 107, 43, 0.22)";
      ctx.beginPath(); ctx.arc(mx, my, 8 + (i % 4) * 6, 0, Math.PI * 2); ctx.fill();
    }}

    if (!isFinalQ) {{
      st.drawChip("MỘT NGƯỜI THẬT LÒNG LÀ ĐỦ RỒI", W * 0.50, H * 0.12, {{
        bg: "#141B38", color: "#FDE047", size: 38, padX: 36, padY: 16, align: "center",
        family: '"Segoe UI", Inter, sans-serif'
      }});
      drawStoryCard(ctx, W * 0.50, H * 0.34, 720, 146, '"MÌNH MONG CẬU THẬT SỰ ỔN"', "LỜI NÓI = SUY NGHĨ THẬT · 100%", "#10B981", 1, 0, 1);
      drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {{ mood: "warm" }});
    }} else {{
      const pop = Easing.easeOutBack(clamp((t - cut3) / 0.55, 0, 1));
      drawStoryCard(ctx, W * 0.50, H * 0.22, 780, 152, "BẠN CÓ DÁM NHẬN NĂNG LỰC NÀY?", "ĐỌC SUY NGHĨ 5M (KHÔNG TẮT ĐƯỢC) · NẾU LÀ BẠN", "#FF6B2B", pop, 0, 1);
      drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {{ mood: "smirk", pointFront: clamp((t - cut3) / 0.6, 0, 1) }});
    }}

    if (t > DURATION - 0.8) {{
      ctx.fillStyle = `rgba(15, 23, 42, ${{clamp((t - (DURATION - 0.8)) / 0.8, 0, 1)}})`;
      ctx.fillRect(0, 0, W, H);
    }}
  }}

  drawWarmFlash(ctx, W, H, t, cut1);
  drawWarmFlash(ctx, W, H, t, cut2);
}});
"""

FILES = [
    ("ep02-chon-toc-do-moi-sang", "NẾU LÀ BẠN · Tập 2: Chọn Tốc Độ Mỗi Sáng", ep2_js),
    ("ep03-thanh-pho-cam-ngu", "NẾU LÀ BẠN · Tập 3: Thành Phố Cấm Ngủ", ep3_js),
    ("ep04-quay-nguoc-60-giay", "NẾU LÀ BẠN · Tập 4: Quay Ngược 60 Giây", ep4_js),
    ("ep05-nghe-thay-suy-nghi", "NẾU LÀ BẠN · Tập 5: Nghe Thấy Suy Nghĩ 5m", ep5_js),
]

for ep_id, title, js_code in FILES:
    out_html = os.path.join(STUDIO, "episodes", ep_id, "index.html")
    open(out_html, "w", encoding="utf-8").write(wrap_html(title, js_code))
    print(f"Wrote {out_html}")

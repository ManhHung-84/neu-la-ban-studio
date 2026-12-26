#!/usr/bin/env python3
"""
Builds native 9:16 (1080x1920) YouTube Shorts versions of Episodes 1, 2, 3, 4:
- Native vertical Three.js 3D scenes & 2.5D parallax plates (never cropped 16:9)
- Strictly respects YouTube Shorts mobile UI safe zones (top margin >= 140px, bottom captions at y=1440 above UI bar, right margin clear of action buttons)
- Crisp burned-in Vietnamese kinetic phrase captions synced to vi-VN-NamMinhNeural (+11%) captions.json
- Generates publish_short_meta.json scheduled 26/12 -> 29/12 at 19:00+07:00
"""
import json
import os

STUDIO = r"C:\Users\AN\.gemini\antigravity\scratch\neu-la-ban-studio"

SHORT_COMMON_JS = r"""
import * as THREE from "/node_modules/three/build/three.module.js";
import { ExplainerStage } from "/core/runtime/stage.js";
import { clamp, lerp, smoothstep, Easing, createRng } from "/core/runtime/motion.js";

function rrect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
}

function initThree(st) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(st.W, st.H, false);
  renderer.domElement.style.width = "100%";
  renderer.domElement.style.height = "100%";
  renderer.domElement.style.display = "block";
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  st.glContainer.innerHTML = "";
  st.glContainer.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(56, st.W / st.H, 0.1, 400);
  return { renderer, scene, camera };
}

function drawMascot(ctx, cx, cy, scale, t, opts = {}) {
  const { mood = "normal", raiseHand = 0, pointFront = 0, tilt = 0, lookX = 0, lookY = 0, rimColor = "rgba(255,240,200,0.28)" } = opts;
  const breath = Math.sin(t * 2.6) * 4.5;
  const bob = Math.sin(t * 2.0) * 3.0;
  const blinkCycle = t % 3.4;
  const isBlinking = blinkCycle > 3.24 && blinkCycle < 3.36 && mood !== "shock";

  ctx.save();
  ctx.translate(cx, cy + bob);
  ctx.scale(scale, scale);
  ctx.rotate(tilt);

  const NAVY = "#141B38", HOODIE = "#FF6B2B", HOODIE_DARK = "#D94E14", HOODIE_LIGHT = "#FF8B52";

  const aura = ctx.createRadialGradient(0, 20, 40, 0, 20, 230);
  aura.addColorStop(0, rimColor); aura.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = aura; ctx.beginPath(); ctx.arc(0, 20, 230, 0, Math.PI * 2); ctx.fill();

  ctx.save();
  ctx.translate(0, breath * 0.5);
  ctx.fillStyle = HOODIE_DARK; ctx.strokeStyle = NAVY; ctx.lineWidth = 7;
  ctx.beginPath(); ctx.ellipse(0, 74, 88, 34, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

  ctx.fillStyle = HOODIE;
  ctx.beginPath();
  ctx.moveTo(-104, 240); ctx.quadraticCurveTo(-114, 120, -68, 76);
  ctx.lineTo(68, 76); ctx.quadraticCurveTo(114, 120, 104, 240);
  ctx.closePath(); ctx.fill(); ctx.stroke();

  ctx.fillStyle = HOODIE_LIGHT;
  ctx.beginPath(); ctx.ellipse(-42, 108, 26, 12, -0.35, 0, Math.PI * 2); ctx.fill();

  ctx.fillStyle = HOODIE_DARK;
  ctx.beginPath();
  ctx.moveTo(-58, 218); ctx.lineTo(-44, 152); ctx.lineTo(44, 152); ctx.lineTo(58, 218);
  ctx.closePath(); ctx.fill(); ctx.stroke();

  ctx.fillStyle = HOODIE;
  ctx.beginPath(); ctx.moveTo(-58, 76); ctx.quadraticCurveTo(0, 108, 58, 76); ctx.quadraticCurveTo(0, 92, -58, 76); ctx.fill(); ctx.stroke();

  ctx.strokeStyle = NAVY; ctx.lineWidth = 10; ctx.lineCap = "round";
  ctx.beginPath(); ctx.moveTo(-22, 94); ctx.quadraticCurveTo(-26, 122, -20, 146); ctx.moveTo(22, 94); ctx.quadraticCurveTo(26, 122, 20, 146); ctx.stroke();
  ctx.strokeStyle = "#FFFFFF"; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.moveTo(-22, 94); ctx.quadraticCurveTo(-26, 122, -20, 146); ctx.moveTo(22, 94); ctx.quadraticCurveTo(26, 122, 20, 146); ctx.stroke();

  ctx.save();
  ctx.translate(-86, 106);
  ctx.rotate(lerp(0.28, 2.35, Easing.easeOutBack(clamp(raiseHand, 0, 1))));
  ctx.fillStyle = HOODIE; ctx.strokeStyle = NAVY; ctx.lineWidth = 7;
  rrect(ctx, -20, -14, 42, 94, 20); ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#FFFFFF"; ctx.beginPath(); ctx.arc(0, 88, 22, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.restore();

  ctx.save();
  ctx.translate(86, 106);
  if (pointFront > 0.05) {
    ctx.rotate(lerp(-0.28, -0.85, Easing.easeOutBack(clamp(pointFront, 0, 1))));
    ctx.fillStyle = HOODIE; ctx.strokeStyle = NAVY; ctx.lineWidth = 7;
    rrect(ctx, -22, -14, 42, 84, 20); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#FFFFFF"; ctx.beginPath(); ctx.arc(4, 78, 24, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    rrect(ctx, -4, 86, 18, 28, 9); ctx.fill(); ctx.stroke();
  } else {
    ctx.rotate(-0.28 + Math.sin(t * 2.2) * 0.04);
    ctx.fillStyle = HOODIE; ctx.strokeStyle = NAVY; ctx.lineWidth = 7;
    rrect(ctx, -22, -14, 42, 90, 20); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#FFFFFF"; ctx.beginPath(); ctx.arc(0, 84, 21, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }
  ctx.restore();
  ctx.restore();

  ctx.save();
  ctx.translate(0, -28 + breath * 0.35);
  ctx.fillStyle = "#FFFFFF"; ctx.strokeStyle = NAVY; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.arc(0, 0, 96, 0, Math.PI * 2); ctx.fill();
  ctx.save(); ctx.clip();
  ctx.fillStyle = "#E2E8F0"; ctx.beginPath(); ctx.arc(24, 16, 94, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#FFFFFF"; ctx.beginPath(); ctx.arc(-8, -8, 92, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
  ctx.strokeStyle = NAVY; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.arc(0, 0, 96, 0, Math.PI * 2); ctx.stroke();

  ctx.fillStyle = "rgba(255, 107, 43, 0.18)";
  ctx.beginPath(); ctx.ellipse(-48, 22, 16, 9, 0, 0, Math.PI * 2); ctx.ellipse(48, 22, 16, 9, 0, 0, Math.PI * 2); ctx.fill();

  for (const dir of [-1, 1]) {
    ctx.save(); ctx.translate(dir * 34 + lookX * 5, -4 + lookY * 4);
    if (isBlinking || mood === "warm") {
      ctx.strokeStyle = NAVY; ctx.lineWidth = 6.5; ctx.lineCap = "round"; ctx.beginPath();
      if (mood === "warm" && !isBlinking) ctx.arc(0, 4, 16, Math.PI * 1.12, Math.PI * 1.88);
      else { ctx.moveTo(-16, 2); ctx.quadraticCurveTo(0, 8, 16, 2); }
      ctx.stroke();
    } else {
      const eyeR = mood === "shock" ? 21 : 18;
      ctx.fillStyle = "#FFFFFF"; ctx.strokeStyle = NAVY; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.ellipse(0, 0, eyeR, mood === "smirk" ? 13 : eyeR * 1.08, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#1E293B"; ctx.beginPath(); ctx.arc(lookX * 3, lookY * 2 + (mood === "smirk" ? 2 : 0), mood === "shock" ? 8 : 11, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#FFFFFF"; ctx.beginPath(); ctx.arc(lookX * 3 - 4, lookY * 2 - 4, 4.2, 0, Math.PI * 2); ctx.fill();
      if (mood === "smirk") {
        ctx.fillStyle = "#FFFFFF"; ctx.fillRect(-20, -22, 40, 14);
        ctx.strokeStyle = NAVY; ctx.lineWidth = 5.5; ctx.beginPath(); ctx.moveTo(-19, -8); ctx.lineTo(19, -8); ctx.stroke();
      }
    }
    ctx.strokeStyle = NAVY; ctx.lineWidth = 5.5; ctx.lineCap = "round"; ctx.beginPath();
    if (mood === "shock") { ctx.moveTo(-16, -30); ctx.quadraticCurveTo(0, -39, 16, -30); }
    else if (mood === "determined") { ctx.moveTo(-16, dir === -1 ? -28 : -22); ctx.lineTo(16, dir === -1 ? -22 : -28); }
    else if (mood === "sad") { ctx.moveTo(-16, dir === -1 ? -22 : -30); ctx.lineTo(16, dir === -1 ? -30 : -22); }
    else { ctx.moveTo(-15, -26); ctx.quadraticCurveTo(0, -32, 15, -26); }
    ctx.stroke(); ctx.restore();
  }
  ctx.strokeStyle = NAVY; ctx.lineWidth = 5.5; ctx.lineCap = "round"; ctx.beginPath();
  if (mood === "shock") { ctx.fillStyle = "#991B1B"; ctx.ellipse(0, 34, 13, 16, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); }
  else if (mood === "smirk") { ctx.moveTo(-18, 30); ctx.quadraticCurveTo(6, 40, 26, 22); ctx.stroke(); }
  else if (mood === "warm") { ctx.moveTo(-22, 26); ctx.quadraticCurveTo(0, 46, 22, 26); ctx.stroke(); }
  else if (mood === "sad") { ctx.moveTo(-16, 36); ctx.quadraticCurveTo(0, 24, 16, 36); ctx.stroke(); }
  else { ctx.moveTo(-16, 30); ctx.quadraticCurveTo(0, 38, 16, 28); ctx.stroke(); }
  ctx.restore();
  ctx.restore();
}

function drawStoryCard(ctx, x, y, w, h, title, subtitle, accentColor, scale = 1, rot = 0, alpha = 1) {
  if (window.__THUMB_CLEAN__ || alpha <= 0.01 || scale <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale);
  ctx.fillStyle = "rgba(15, 23, 42, 0.34)";
  rrect(ctx, -w / 2 + 8, -h / 2 + 12, w, h, 26); ctx.fill();
  ctx.fillStyle = "#FFFFFF"; ctx.strokeStyle = "#141B38"; ctx.lineWidth = 6;
  rrect(ctx, -w / 2, -h / 2, w, h, 26); ctx.fill(); ctx.stroke();
  ctx.fillStyle = accentColor;
  rrect(ctx, -w / 2 + 12, -h / 2 + 12, w - 24, 16, 8); ctx.fill();
  ctx.fillStyle = "#0F172A"; ctx.font = '900 40px "Segoe UI", Inter, sans-serif';
  ctx.textAlign = "center"; ctx.textBaseline = "middle";
  ctx.fillText(title, 0, subtitle ? -8 : 6);
  if (subtitle) {
    ctx.fillStyle = "#475569"; ctx.font = '700 24px "Segoe UI", Inter, sans-serif';
    ctx.fillText(subtitle, 0, 38);
  }
  ctx.restore();
}

// High-retention Shorts kinetic phrase captions (chunked to <= 8 words per beat, safely above YouTube bottom UI!)
function splitToChunks(cues) {
  const out = [];
  for (const c of cues) {
    const words = c.text.trim().split(/\s+/);
    const maxW = 7;
    const nChunks = Math.max(1, Math.ceil(words.length / maxW));
    const dur = Math.max(0.4, c.end - c.start);
    for (let i = 0; i < nChunks; i++) {
      const slice = words.slice(i * maxW, (i + 1) * maxW).join(" ");
      out.push({
        text: slice,
        start: c.start + (i / nChunks) * dur,
        end: c.start + ((i + 1) / nChunks) * dur
      });
    }
  }
  return out;
}

function drawShortsCaption(ctx, st, t, chunks) {
  if (window.__THUMB_CLEAN__) return;
  const active = chunks.find((c) => t >= c.start && t < c.end);
  if (!active) return;
  const enter = Easing.easeOutBack(clamp((t - active.start) / 0.14, 0, 1));
  const exit = clamp((active.end - t) / 0.10, 0, 1);
  const alpha = Math.min(1, exit);
  const y = 1485; // Safely above YouTube Shorts bottom title/channel bar (1620-1920)
  const cx = st.W * 0.47; // Slightly left of center to keep clear of right-side Like/Comment column

  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(cx, y);
  const sc = lerp(0.88, 1.0, enter);
  ctx.scale(sc, sc);

  ctx.font = '900 44px "Segoe UI", Inter, sans-serif';
  // Wrap to max 2 lines within 780px
  const words = active.text.split(" ");
  const lines = [];
  let cur = "";
  for (const w of words) {
    const test = cur ? cur + " " + w : w;
    if (ctx.measureText(test).width > 760 && cur) { lines.push(cur); cur = w; }
    else cur = test;
  }
  if (cur) lines.push(cur);

  const lineH = 56;
  const boxW = Math.min(820, Math.max(...lines.map(l => ctx.measureText(l).width)) + 56);
  const boxH = lines.length * lineH + 30;

  ctx.fillStyle = "rgba(15, 23, 42, 0.88)";
  ctx.strokeStyle = "#FACC15";
  ctx.lineWidth = 4;
  rrect(ctx, -boxW / 2, -boxH / 2, boxW, boxH, 22);
  ctx.fill(); ctx.stroke();

  ctx.textAlign = "center"; ctx.textBaseline = "middle";
  lines.forEach((line, idx) => {
    const ly = (idx - (lines.length - 1) / 2) * lineH;
    ctx.strokeStyle = "#0F172A"; ctx.lineWidth = 8; ctx.lineJoin = "round";
    ctx.strokeText(line, 0, ly);
    ctx.fillStyle = idx === 0 ? "#FFFFFF" : "#FDE047";
    ctx.fillText(line, 0, ly);
  });
  ctx.restore();
}

function drawFilmGrade(ctx, W, H, tint = "rgba(15,23,42,0.34)") {
  const vg = ctx.createRadialGradient(W * 0.5, H * 0.48, W * 0.32, W * 0.5, H * 0.48, H * 0.68);
  vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, tint);
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
}

function drawWarmFlash(ctx, W, H, t, cutTime, dur = 0.35) {
  const dt = Math.abs(t - cutTime);
  if (dt < dur) {
    ctx.fillStyle = `rgba(255, 247, 237, ${(1 - dt / dur) * 0.62})`;
    ctx.fillRect(0, 0, W, H);
  }
}
"""

def load_cap(ep_id):
    return json.load(open(os.path.join(STUDIO, "episodes", ep_id, "out", "captions.json"), encoding="utf-8"))

def wrap_short_html(title, body_js):
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
</head>
<body>
<script type="module">
{SHORT_COMMON_JS}
{body_js}
</script>
</body>
</html>
"""

# ================= EP 1 SHORT (9:16) =================
c1 = load_cap("ep01-quay-lai-cap-3")
d1 = c1["total_duration"]
ep1_short_js = f"""
const DURATION = {d1};
const CUES = {json.dumps(c1["cues"], ensure_ascii=False)};
const CHUNKS = splitToChunks(CUES);
const st = new ExplainerStage({{ id: "ep01-short-9x16", title: "Nếu Quay Lại Cấp III? #shorts", duration: DURATION, fps: 30, aspect: "9:16", bg: "#0F172A" }});
window.READY = false;

const {{ renderer, scene, camera }} = initThree(st);
scene.fog = new THREE.FogExp2(0x0c4a6e, 0.032);
scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x0f172a, 1.15));
const kl = new THREE.DirectionalLight(0xffedd5, 2.2); kl.position.set(6, 12, 10); scene.add(kl);
const rings = [];
const mats = [
  new THREE.MeshStandardMaterial({{ color: 0xfbbf24, metalness: 0.78, roughness: 0.25 }}),
  new THREE.MeshStandardMaterial({{ color: 0x38bdf8, metalness: 0.45, roughness: 0.2, emissive: 0x0369a1, emissiveIntensity: 0.55 }}),
  new THREE.MeshStandardMaterial({{ color: 0xff6b2b, metalness: 0.3, roughness: 0.35 }})
];
for (let i = 0; i < 9; i++) {{
  const m = new THREE.Mesh(new THREE.TorusGeometry(2.0 + i * 0.85, 0.08, 16, 64), mats[i % 3]);
  m.position.z = -i * 2.6; scene.add(m); rings.push(m);
}}

function loadImg(src) {{ return new Promise(r => {{ const i = new Image(); i.crossOrigin = "anonymous"; i.onload = () => r(i); i.onerror = () => r(null); i.src = src; }}); }}
const [bgDesk, bgClassroom, bgHallway, bgSunset] = await Promise.all([
  loadImg("./assets/bg1_desk.jpg"), loadImg("./assets/bg3_classroom.jpg"),
  loadImg("./assets/bg4_hallway.jpg"), loadImg("./assets/bg5_sunset.jpg")
]);

function drawBgV(ctx, img, W, H, zoom, panX, panY) {{
  if (!img) return;
  const dh = H * zoom, dw = dh * (img.width / img.height);
  ctx.drawImage(img, (W - dw) / 2 + panX, (H - dh) / 2 + panY, dw, dh);
}}

const rng = createRng(1010);
const PETALS = Array.from({{ length: 30 }}, () => ({{ x0: rng() * 1080, y0: rng() * 1920, vx: -35 - rng() * 50, vy: 30 + rng() * 45, s: 10 + rng() * 12, r0: rng() * 6.28, vr: (rng()-0.5)*2.5 }}));
function drawPetalsV(ctx, W, H, t, a = 1) {{
  ctx.save(); ctx.globalAlpha = a;
  for (const p of PETALS) {{
    const x = ((p.x0 + p.vx * t) % (W + 80) + W + 80) % (W + 80) - 40;
    const y = ((p.y0 + p.vy * t) % (H + 80) + H + 80) % (H + 80) - 40;
    ctx.save(); ctx.translate(x, y); ctx.rotate(p.r0 + p.vr * t);
    ctx.fillStyle = "#EF4444"; ctx.beginPath(); ctx.ellipse(0, 0, p.s, p.s * 0.5, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }}
  ctx.restore();
}}

st.start((t, s) => {{
  const ctx = s.ctx, W = s.W, H = s.H;
  const c1 = 8.6, c2 = 18.6, c3 = 29.5, c4 = 39.6;
  const inPortal = t >= c1 && t < c2;
  st.glContainer.style.opacity = inPortal ? "1" : "0";

  if (t < c1) {{
    const p = clamp(t / c1, 0, 1);
    drawBgV(ctx, bgDesk, W, H, lerp(1.04, 1.14, p), lerp(30, -40, p), 0);
    const yr = Math.round(lerp(2026, 2016, Easing.easeInOutCubic(clamp((t - 1.0) / 3.2, 0, 1))));
    st.drawChip(`LỚP 12A · ${{yr}}`, W * 0.50, 155, {{ bg: "#FF6B2B", color: "#FFFFFF", size: 42, padX: 36, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif' }});
    drawStoryCard(ctx, W * 0.50, 420, 760, 160, "QUAY LẠI THỜI CẤP III?", "10 NĂM KÝ ỨC · TUỔI 17", "#38BDF8", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: t > 2.0 ? "shock" : "normal", pointFront: t > 6.4 ? clamp((t - 6.4)/0.5, 0, 1) : 0 }});
  }} else if (inPortal) {{
    const lt = t - c1;
    scene.background = new THREE.Color(0x075985);
    camera.position.set(Math.sin(lt * 0.45) * 1.1, Math.cos(lt * 0.35) * 0.6, lerp(7.8, 4.6, clamp(lt / (c2 - c1), 0, 1)));
    camera.lookAt(0, 0, -10);
    rings.forEach((r, i) => {{ r.rotation.z = -lt * (0.45 + i * 0.08) * (i % 2 === 0 ? 1 : -1); }});
    renderer.render(scene, camera);
    drawPetalsV(ctx, W, H, t, 0.7);
    const isTwist = t > 13.0;
    st.drawChip(isTwist ? "KHÔNG PHẢI ĐIỂM SỐ..." : "MUA BITCOIN? 10 ĐIỂM ĐẠI HỌC?", W * 0.50, 155, {{
      bg: "#141B38", color: "#FDE047", size: 36, padX: 30, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    drawStoryCard(ctx, W * 0.50, 400, 720, 148, isTwist ? "THỨ BẠN MUỐN SỬA..." : "BITCOIN 2016 · 10 ĐIỂM", isTwist ? "LẠI KHÔNG PHẢI LÀ ĐIỂM SỐ" : "AI CŨNG NGHĨ ĐẦU TIÊN", isTwist ? "#FF6B2B" : "#F59E0B", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: isTwist ? "determined" : "smirk" }});
  }} else if (t < c3) {{
    const p = clamp((t - c2) / (c3 - c2), 0, 1);
    drawBgV(ctx, bgClassroom, W, H, lerp(1.05, 1.14, p), lerp(-45, 35, p), 0);
    st.drawChip("ĐIỀU #1 · DÁM LÊN TIẾNG", W * 0.50, 155, {{ bg: "#FF6B2B", color: "#FFFFFF", size: 40, padX: 34, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif' }});
    drawStoryCard(ctx, W * 0.50, 410, 740, 152, "DÁM GIƠ TAY · DÁM THỬ SAI", "VÀ CẢM ƠN NGƯỜI THẦY NĂM ẤY", "#10B981", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: t > 26.0 ? "warm" : "smirk", raiseHand: clamp((t - 23.0)/0.6, 0, 1) }});
  }} else if (t < c4) {{
    const p = clamp((t - c3) / (c4 - c3), 0, 1);
    drawBgV(ctx, bgHallway, W, H, lerp(1.04, 1.15, p), lerp(40, -40, p), 0);
    drawPetalsV(ctx, W, H, t, 0.95);
    st.drawChip("ĐIỀU #2 · ĐỪNG QUAY ĐI", W * 0.50, 155, {{ bg: "#E11D48", color: "#FFFFFF", size: 40, padX: 34, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif' }});
    drawStoryCard(ctx, W * 0.50, 410, 740, 152, "LỜI GIẤU SUỐT 3 NĂM...", "TRƯỚC TIẾNG TRỐNG BẾ GIẢNG", "#E11D48", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: "warm" }});
  }} else {{
    const p = clamp((t - c4) / (DURATION - c4), 0, 1);
    drawBgV(ctx, bgSunset, W, H, lerp(1.13, 1.04, p), 0, 0);
    drawPetalsV(ctx, W, H, t, 0.9);
    const isQ = t > 49.0;
    st.drawChip(isQ ? "CÒN BẠN THÌ SAO?" : "2036 ↺ ĐÚNG NGÀY HÔM NAY", W * 0.50, 155, {{ bg: "#141B38", color: "#FDE047", size: 38, padX: 34, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif' }});
    drawStoryCard(ctx, W * 0.50, 415, 780, 160, isQ ? "SỬA ĐIỀU GÌ Ở TUỔI 17?" : "BẠN KHÔNG CẦN CỖ MÁY THỜI GIAN", isQ ? "KỂ LẠI BÊN DƯỚI NHÉ! · NẾU LÀ BẠN" : "10 NĂM SAU BẠN CŨNG ĐANG ƯỚC QUAY LẠI", "#FF6B2B", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: isQ ? "smirk" : "warm", pointFront: isQ ? clamp((t - 49.0)/0.6, 0, 1) : 0 }});
  }}
  drawFilmGrade(ctx, W, H, "rgba(15,23,42,0.26)");
  drawShortsCaption(ctx, st, t, CHUNKS);
  drawWarmFlash(ctx, W, H, t, c1); drawWarmFlash(ctx, W, H, t, c2); drawWarmFlash(ctx, W, H, t, c3); drawWarmFlash(ctx, W, H, t, c4);
}});
"""

# ================= EP 2 SHORT (9:16) =================
c2 = load_cap("ep02-chon-toc-do-moi-sang")
d2 = c2["total_duration"]
s2 = [x["start"] for x in c2["cues"]]
ep2_short_js = f"""
const DURATION = {d2};
const S = {json.dumps(s2)};
const CUES = {json.dumps(c2["cues"], ensure_ascii=False)};
const CHUNKS = splitToChunks(CUES);
const st = new ExplainerStage({{ id: "ep02-short-9x16", title: "Chọn Tốc Độ Mỗi Sáng #shorts", duration: DURATION, fps: 30, aspect: "9:16", bg: "#38BDF8" }});
const {{ renderer, scene, camera }} = initThree(st);
scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x15803d, 1.25));
const sun = new THREE.DirectionalLight(0xfff7ed, 2.0); sun.position.set(14, 24, 16); scene.add(sun);

const trackWorld = new THREE.Group(); scene.add(trackWorld);
const grass = new THREE.Mesh(new THREE.PlaneGeometry(220, 260), new THREE.MeshStandardMaterial({{ color: 0x22c55e, roughness: 0.85 }}));
grass.rotation.x = -Math.PI / 2; trackWorld.add(grass);
const track = new THREE.Mesh(new THREE.PlaneGeometry(14, 260), new THREE.MeshStandardMaterial({{ color: 0xea580c, roughness: 0.7 }}));
track.rotation.x = -Math.PI / 2; track.position.y = 0.02; trackWorld.add(track);
const laneMat = new THREE.MeshBasicMaterial({{ color: 0xffffff }});
for (let i = -2; i <= 2; i++) {{
  const l = new THREE.Mesh(new THREE.PlaneGeometry(0.14, 260), laneMat);
  l.rotation.x = -Math.PI / 2; l.position.set(i * 2.5, 0.04, 0); trackWorld.add(l);
}}
const trunkMat = new THREE.MeshStandardMaterial({{ color: 0x78350f }});
const leafMats = [0xf97316, 0xfacc15, 0x16a34a].map(c => new THREE.MeshStandardMaterial({{ color: c, roughness: 0.7 }}));
const trees = [];
for (let i = 0; i < 32; i++) {{
  const g = new THREE.Group();
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.38, 2.2, 6), trunkMat); tr.position.y = 1.1; g.add(tr);
  const cr = new THREE.Mesh(new THREE.DodecahedronGeometry(1.6, 0), leafMats[i % 3]); cr.position.y = 3.2; g.add(cr);
  const z0 = -i * 7.5; g.position.set((i % 2 === 0 ? -1 : 1) * (9.2 + (i % 2) * 1.8), 0, z0);
  trackWorld.add(g); trees.push({{ g, z0 }});
}}

const cityWorld = new THREE.Group(); scene.add(cityWorld);
const gc = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({{ color: 0x1e293b }}));
gc.rotation.x = -Math.PI / 2; cityWorld.add(gc);
const rc = createRng(202);
const bm1 = new THREE.MeshStandardMaterial({{ color: 0x334155 }}), bm2 = new THREE.MeshStandardMaterial({{ color: 0x0369a1 }});
for (let i = 0; i < 36; i++) {{
  const bh = 6 + rc() * 18;
  const b = new THREE.Mesh(new THREE.BoxGeometry(2.6, bh, 2.6), i % 2 === 0 ? bm1 : bm2);
  const col = (i % 6) - 2.5, row = Math.floor(i / 6);
  b.position.set(col * 5.2 + (col >= 0 ? 2.2 : -2.2), bh / 2, -row * 8.0 - 4);
  cityWorld.add(b);
}}

st.start((t, s) => {{
  const ctx = s.ctx, W = s.W, H = s.H;
  const c1 = S[1] || 7.5, c2 = S[3] || 21.0, c3 = S[5] || 37.0, c4 = S[7] || 50.0;

  if (t < c2) {{
    trackWorld.visible = true; cityWorld.visible = false;
    scene.background = new THREE.Color(0x38bdf8); scene.fog = new THREE.FogExp2(0x7dd3fc, 0.013);
    const speed = t >= c1 ? 46 : 8;
    trees.forEach(tr => {{ tr.g.position.z = ((tr.z0 + t * speed) % 130) - 115; }});
    camera.position.set(Math.sin(t * 1.8) * 0.5, 2.4, 7.5); camera.lookAt(0, 1.8, -36);
    renderer.render(scene, camera);

    const isRace = t >= c1;
    st.drawChip(isRace ? "500 KM/H · VỀ ĐÍCH TRONG 2,9 GIÂY!" : "MỖI SÁNG TỰ CHỌN TỐC ĐỘ?", W * 0.50, 155, {{
      bg: "#FF6B2B", color: "#FFFFFF", size: 36, padX: 30, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    drawStoryCard(ctx, W * 0.50, 410, 760, 156, isRace ? "HẠNG 1: 2,9s  vs  HẠNG 2: 52s" : "XOAY ĐỒNG HỒ: 500 KM/H", isRace ? "ĐỨNG CẦM DÂY CHỜ ĐỐI THỦ!" : "TỐC ĐỘ NHANH NHẤT THẾ GIỚI", "#FF6B2B", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: "smirk", raiseHand: isRace ? 1 : 0 }});
  }} else if (t < c3) {{
    trackWorld.visible = false; cityWorld.visible = true;
    const isLonely = t > (S[4] || (c2 + 7.5));
    scene.background = new THREE.Color(isLonely ? 0x0f172a : 0x0284c7);
    scene.fog = new THREE.FogExp2(isLonely ? 0x1e293b : 0x38bdf8, 0.022);
    const p = clamp((t - c2) / (c3 - c2), 0, 1);
    camera.position.set(Math.sin(p * 1.2) * 3.2, lerp(5.5, 11, p), lerp(5, 17, p)); camera.lookAt(0, 5, -18);
    renderer.render(scene, camera);

    st.drawChip(isLonely ? "THẾ GIỚI ĐỨNG IM LẠNH LẼO..." : "10 GIÂY XONG BÀI · 30 GIÂY DỌN NHÀ", W * 0.50, 155, {{
      bg: isLonely ? "#141B38" : "#F59E0B", color: "#FFFFFF", size: 35, padX: 28, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    drawStoryCard(ctx, W * 0.50, 410, 760, 152, isLonely ? "0 NGƯỜI THEO KỊP BẠN" : "100x TỐC ĐỘ", isLonely ? "CÔ ĐƠN GIỮA THẾ GIỚI ĐÔNG CỨNG" : "MỌI THỨ TRONG CHỚP MẮT", isLonely ? "#64748B" : "#F59E0B", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: isLonely ? "sad" : "smirk" }});
  }} else {{
    trackWorld.visible = false; cityWorld.visible = true;
    const isQ = t >= c4;
    scene.background = new THREE.Color(0xfb923c); scene.fog = new THREE.FogExp2(0xfdba74, 0.024);
    camera.position.set(0, 7.5, lerp(15, 9, clamp((t - c3) / (DURATION - c3), 0, 1))); camera.lookAt(0, 5.5, -20);
    renderer.render(scene, camera);

    st.drawChip(isQ ? "SÁNG MAI BẠN CHỌN MỨC NÀO?" : "XOAY NGƯỢC VỀ 0.5x CHẬM LẠI", W * 0.50, 155, {{
      bg: "#141B38", color: "#FDE047", size: 36, padX: 30, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    drawStoryCard(ctx, W * 0.50, 415, 780, 158, isQ ? "100x NHANH  hay  0.5x CHẬM?" : "BIẾT LÚC NÀO NÊN CHẬM LẠI", isQ ? "BÌNH LUẬN BÊN DƯỚI NHÉ! · NẾU LÀ BẠN" : "NGHE RÕ TIẾNG CƯỜI BÊN BỮA CƠM TỐI", "#FF6B2B", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: isQ ? "smirk" : "warm", pointFront: isQ ? clamp((t - c4)/0.6, 0, 1) : 0 }});
  }}
  drawFilmGrade(ctx, W, H, "rgba(15,23,42,0.24)");
  drawShortsCaption(ctx, st, t, CHUNKS);
  drawWarmFlash(ctx, W, H, t, c1); drawWarmFlash(ctx, W, H, t, c2); drawWarmFlash(ctx, W, H, t, c3);
}});
"""

# ================= EP 3 SHORT (9:16) =================
c3 = load_cap("ep03-thanh-pho-cam-ngu")
d3 = c3["total_duration"]
s3 = [x["start"] for x in c3["cues"]]
ep3_short_js = f"""
const DURATION = {d3};
const S = {json.dumps(s3)};
const CUES = {json.dumps(c3["cues"], ensure_ascii=False)};
const CHUNKS = splitToChunks(CUES);
const st = new ExplainerStage({{ id: "ep03-short-9x16", title: "Thành Phố Cấm Ngủ #shorts", duration: DURATION, fps: 30, aspect: "9:16", bg: "#0F172A" }});
const {{ renderer, scene, camera }} = initThree(st);
scene.add(new THREE.HemisphereLight(0x38bdf8, 0x0f172a, 0.9));
const alertLight = new THREE.DirectionalLight(0xef4444, 0.0); alertLight.position.set(8, 18, 12); scene.add(alertLight);
const warmLight = new THREE.PointLight(0xfbbf24, 0.0, 60); warmLight.position.set(0, 6, 4); scene.add(warmLight);

const winCan = document.createElement("canvas"); winCan.width = 128; winCan.height = 256;
const wctx = winCan.getContext("2d"); wctx.fillStyle = "#1e293b"; wctx.fillRect(0, 0, 128, 256);
for (let r = 0; r < 12; r++) for (let c = 0; c < 4; c++) {{
  wctx.fillStyle = (r + c) % 5 === 0 ? "#38bdf8" : "#fde047"; wctx.fillRect(10 + c * 28, 10 + r * 20, 18, 12);
}}
const winTex = new THREE.CanvasTexture(winCan); winTex.colorSpace = THREE.SRGBColorSpace;
const towerMat = new THREE.MeshStandardMaterial({{ map: winTex, emissiveMap: winTex, emissive: new THREE.Color(0xffffff), emissiveIntensity: 0.72, roughness: 0.45 }});

const cityGroup = new THREE.Group(); scene.add(cityGroup);
const fl = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshStandardMaterial({{ color: 0x0f172a }})); fl.rotation.x = -Math.PI / 2; cityGroup.add(fl);
const r3 = createRng(303);
for (let i = 0; i < 42; i++) {{
  const bh = 9 + r3() * 22;
  const m = new THREE.Mesh(new THREE.BoxGeometry(2.6, bh, 2.6), towerMat);
  const col = (i % 6) - 2.5, row = Math.floor(i / 6);
  m.position.set(col * 4.8 + (col >= 0 ? 2.2 : -2.2), bh / 2, -row * 7.2 - 2);
  cityGroup.add(m);
}}

const lanternGroup = new THREE.Group(); scene.add(lanternGroup);
const lanMat = new THREE.MeshStandardMaterial({{ color: 0xfef3c7, emissive: 0xf59e0b, emissiveIntensity: 1.4 }});
const lanterns = [];
for (let i = 0; i < 32; i++) {{
  const m = new THREE.Mesh(new THREE.SphereGeometry(0.42, 16, 16), lanMat);
  const y0 = 1 + r3() * 14; m.position.set((r3() - 0.5) * 18, y0, -2 - r3() * 20);
  lanternGroup.add(m); lanterns.push({{ m, y0, ph: r3() * 6.28 }});
}}

st.start((t, s) => {{
  const ctx = s.ctx, W = s.W, H = s.H;
  const c1 = S[2] || 13.0, c2 = S[4] || 28.0, c3 = S[6] || 44.0, c4 = S[7] || 50.0;

  if (t < c2) {{
    cityGroup.visible = true; lanternGroup.visible = false;
    const isAlert = t >= (S[1] || 6.0) && t < c1;
    const pulse = isAlert ? (0.5 + 0.5 * Math.sin(t * 9.0)) : 0;
    alertLight.intensity = pulse * 2.5; warmLight.intensity = 0;
    scene.background = new THREE.Color(0x0f172a); scene.fog = new THREE.FogExp2(0x1e1b4b, 0.022);
    const p = clamp(t / c2, 0, 1);
    camera.position.set(Math.sin(p * 2.0) * 2.4, lerp(14, 7, p), lerp(16, 2, p)); camera.lookAt(0, 6.5, -22);
    renderer.render(scene, camera);

    if (pulse > 0) {{ ctx.fillStyle = `rgba(239,68,68,${{pulse * 0.14}})`; ctx.fillRect(0, 0, W, H); }}
    st.drawChip(t < c1 ? "CẤM NGỦ QUÁ 10 PHÚT!" : "CÀ PHÊ 24/7 · CẤM GIƯỜNG NGỦ", W * 0.50, 155, {{
      bg: pulse > 0.5 ? "#DC2626" : "#FF6B2B", color: "#FFFFFF", size: 38, padX: 32, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    const rem = Math.max(1, Math.round(lerp(599, 540, clamp(t / c1, 0, 1))));
    drawStoryCard(ctx, W * 0.50, 415, 740, 154, t < c1 ? `${{String(Math.floor(rem/60)).padStart(2,"0")}}:${{String(rem%60).padStart(2,"0")}} · BÁO ĐỘNG` : "NGÀY THỨ 3: 0 GIẤC MƠ", t < c1 ? "NHẮM MẮT 9 PHÚT = HÚ CÒI!" : "MỌI NGƯỜI ĐI LẠI NHƯ CÁI BÓNG", "#EF4444", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: t > (S[3] || 20) ? "sad" : "shock" }});
  }} else {{
    cityGroup.visible = false; lanternGroup.visible = true;
    alertLight.intensity = 0; warmLight.intensity = 32;
    const isMayor = t >= (S[5] || (c2 + 7.0)) && t < c3;
    const isQ = t >= c4;
    scene.background = new THREE.Color(t >= c3 ? 0x0c1e3d : 0x271c19);
    scene.fog = new THREE.FogExp2(t >= c3 ? 0x1e3a8a : 0x451a03, 0.032);
    lanterns.forEach(l => {{ l.m.position.y = l.y0 + Math.sin(t * 1.4 + l.ph) * 0.8; }});
    camera.position.set(0, 6.8, lerp(12, 6, clamp((t - c2) / (DURATION - c2), 0, 1))); camera.lookAt(0, 7, -14);
    renderer.render(scene, camera);

    st.drawChip(isQ ? "BẠN TRỤ ĐƯỢC BAO LÂU?" : (isMayor ? "NGƯỜI GÁC CỬA: THỊ TRƯỞNG!" : "CĂN PHÒNG NGỦ TRỘM BÍ MẬT"), W * 0.50, 155, {{
      bg: "#141B38", color: "#FDE047", size: 36, padX: 30, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    drawStoryCard(ctx, W * 0.50, 415, 780, 158, isQ ? "BẠN TRỤ ĐƯỢC MẤY TIẾNG?" : (isMayor ? "CHÍNH KẺ KÝ LUẬT CẤM NGỦ" : "1 TIẾNG NGỦ BÌNH YÊN"), isQ ? "BÌNH LUẬN BÊN DƯỚI NHÉ! · NẾU LÀ BẠN" : "TIỀN KHÔNG MUA NỔI GIẤC NGỦ NGON", "#FF6B2B", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: isQ ? "smirk" : (isMayor ? "shock" : "warm"), pointFront: isQ ? clamp((t - c4)/0.6, 0, 1) : 0 }});
  }}
  drawFilmGrade(ctx, W, H, "rgba(15,23,42,0.34)");
  drawShortsCaption(ctx, st, t, CHUNKS);
  drawWarmFlash(ctx, W, H, t, c1); drawWarmFlash(ctx, W, H, t, c2); drawWarmFlash(ctx, W, H, t, c3);
}});
"""

# ================= EP 4 SHORT (9:16) =================
c4 = load_cap("ep04-quay-nguoc-60-giay")
d4 = c4["total_duration"]
s4 = [x["start"] for x in c4["cues"]]
ep4_short_js = f"""
const DURATION = {d4};
const S = {json.dumps(s4)};
const CUES = {json.dumps(c4["cues"], ensure_ascii=False)};
const CHUNKS = splitToChunks(CUES);
const st = new ExplainerStage({{ id: "ep04-short-9x16", title: "Quay Ngược 60 Giây #shorts", duration: DURATION, fps: 30, aspect: "9:16", bg: "#0F172A" }});
const {{ renderer, scene, camera }} = initThree(st);
scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x0f172a, 1.1));
const dl = new THREE.DirectionalLight(0xffedd5, 2.0); dl.position.set(10, 14, 12); scene.add(dl);

const clockGroup = new THREE.Group(); scene.add(clockGroup);
const rmats = [0xfbbf24, 0x38bdf8, 0xff6b2b].map(c => new THREE.MeshStandardMaterial({{ color: c, metalness: 0.6, roughness: 0.25 }}));
const clockRings = [];
for (let i = 0; i < 8; i++) {{
  const r = new THREE.Mesh(new THREE.TorusGeometry(2.0 + i * 0.85, 0.08, 16, 64), rmats[i % 3]);
  r.position.z = -i * 2.5; clockGroup.add(r); clockRings.push(r);
}}

const stationGroup = new THREE.Group(); scene.add(stationGroup);
const plat = new THREE.Mesh(new THREE.BoxGeometry(60, 1, 14), new THREE.MeshStandardMaterial({{ color: 0x1e293b }}));
plat.position.set(0, -0.5, 4); stationGroup.add(plat);
const train = new THREE.Group(); stationGroup.add(train);
const bmat = new THREE.MeshStandardMaterial({{ color: 0x334155 }}), wmat = new THREE.MeshStandardMaterial({{ color: 0xfef08a, emissive: 0xfacc15, emissiveIntensity: 1.5 }});
for (let car = 0; car < 4; car++) {{
  const cx = car * 15 - 12;
  const cm = new THREE.Mesh(new THREE.BoxGeometry(13.8, 3.6, 3.2), bmat); cm.position.set(cx, 2.0, -4.5); train.add(cm);
  for (let w = 0; w < 4; w++) {{
    const wm = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.35), wmat); wm.position.set(cx - 4.5 + w * 3.0, 2.35, -2.88); train.add(wm);
  }}
}}
const r4 = createRng(404);
const RAIN = Array.from({{ length: 75 }}, () => ({{ x0: r4() * 1080, y0: r4() * 1920, sp: 900 + r4() * 450, len: 30 + r4() * 24 }}));

st.start((t, s) => {{
  const ctx = s.ctx, W = s.W, H = s.H;
  const c1 = S[3] || 18.0, c2 = S[6] || 39.0, c3 = S[7] || 46.0;

  if (t < c1) {{
    clockGroup.visible = true; stationGroup.visible = false;
    scene.background = new THREE.Color(0x0284c7); scene.fog = new THREE.FogExp2(0x0369a1, 0.03);
    clockRings.forEach((r, i) => {{ r.rotation.z = -t * (0.5 + i * 0.1) * (i % 2 === 0 ? 1 : -1); }});
    camera.position.set(Math.sin(t * 0.35) * 1.2, Math.cos(t * 0.28) * 0.6, 7.6); camera.lookAt(0, 0, -10);
    renderer.render(scene, camera);

    st.drawChip("QUAY NGƯỢC 60 GIÂY · 1 LẦN/NGÀY", W * 0.50, 155, {{ bg: "#FF6B2B", color: "#FFFFFF", size: 36, padX: 30, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif' }});
    drawStoryCard(ctx, W * 0.50, 415, 760, 154, "↺ 60 GIÂY · 0 SAI LẦM!", "CỨU TRÀ SỮA · RÚT LẠI LỜI LỠ MIỆNG", "#0EA5E9", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: "smirk", raiseHand: t > 4.5 ? 1 : 0 }});
  }} else if (t < c2) {{
    clockGroup.visible = false; stationGroup.visible = true;
    scene.background = new THREE.Color(0x0f172a); scene.fog = new THREE.FogExp2(0x1e293b, 0.032);
    const p = clamp((t - c1) / (c2 - c1), 0, 1);
    train.position.x = lerp(4, -36, Easing.easeInCubic(p));
    camera.position.set(lerp(1.2, -2.0, p), lerp(2.8, 4.4, p), lerp(7.0, 14.0, p)); camera.lookAt(-2, 2.2, -4);
    renderer.render(scene, camera);

    ctx.strokeStyle = "rgba(186,230,253,0.36)"; ctx.lineWidth = 2.5;
    for (const r of RAIN) {{
      const rx = ((r.x0 - t * 180) % W + W) % W, ry = ((r.y0 + t * r.sp) % H);
      ctx.beginPath(); ctx.moveTo(rx, ry); ctx.lineTo(rx - 10, ry + r.len); ctx.stroke();
    }}
    const isEmpty = t > (S[4] || (c1 + 7.0));
    st.drawChip(isEmpty ? "0/1 LƯỢT · NÚT BẤM TỐI ĐEN" : "CHIỀU MƯA NHÀ GA · CHUYẾN TÀU CUỐI", W * 0.50, 155, {{
      bg: isEmpty ? "#334155" : "#DC2626", color: "#FFFFFF", size: 35, padX: 28, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    drawStoryCard(ctx, W * 0.50, 415, 760, 154, isEmpty ? "ĐÃ HẾT LƯỢT HÔM NAY!" : "CÁNH CỬA TÀU ĐÓNG SẬP", isEmpty ? "DÙNG MẤT HỒI SÁNG RỒI..." : "KHÔNG KỊP ÔM NGƯỜI THÂN", "#64748B", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: isEmpty ? "sad" : "shock" }});
  }} else {{
    clockGroup.visible = true; stationGroup.visible = false;
    const isQ = t >= c3;
    scene.background = new THREE.Color(0xfb923c); scene.fog = new THREE.FogExp2(0xfde68a, 0.032);
    clockRings.forEach(r => {{ r.rotation.z = t * 0.12; }});
    camera.position.set(0, 1.0, 9.5); camera.lookAt(0, 0, -10);
    renderer.render(scene, camera);

    st.drawChip(isQ ? "BẠN SẼ GIỮ 60 GIÂY CHO AI?" : "SỐNG TRỌN TỪNG PHÚT HIỆN TẠI", W * 0.50, 155, {{ bg: "#141B38", color: "#FDE047", size: 36, padX: 30, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif' }});
    drawStoryCard(ctx, W * 0.50, 415, 780, 158, isQ ? "GIỮ 60 GIÂY CHO KHOẢNH KHẮC NÀO?" : "ĐỪNG ĐỂ PHẢI HỐI TIẾC", isQ ? "KỂ LẠI BÊN DƯỚI NHÉ! · NẾU LÀ BẠN" : "HIỆN TẠI LÀ QUÝ GIÁ NHẤT", "#FF6B2B", 1, 0, 1);
    drawMascot(ctx, W * 0.48, 1140, 1.55, t, {{ mood: isQ ? "smirk" : "warm", pointFront: isQ ? clamp((t - c3)/0.6, 0, 1) : 0 }});
  }}
  drawFilmGrade(ctx, W, H, "rgba(15,23,42,0.28)");
  drawShortsCaption(ctx, st, t, CHUNKS);
  drawWarmFlash(ctx, W, H, t, c1); drawWarmFlash(ctx, W, H, t, c2);
}});
"""

SHORT_META_UPDATES = [
    ("ep01-quay-lai-cap-3", "NẾU LÀ BẠN · Tập 1 Short", ep1_short_js, "2026-12-26T19:00:00+07:00",
     "Nếu Bạn Có Thể Quay Lại Thời Cấp III, Bạn Sẽ Thay Đổi Gì Đầu Tiên?! 😱 #shorts"),
    ("ep02-chon-toc-do-moi-sang", "NẾU LÀ BẠN · Tập 2 Short", ep2_short_js, "2026-12-27T19:00:00+07:00",
     "Nếu Mỗi Sáng Bạn Được Tự Chọn TỐC ĐỘ 500 km/h Thì Sao?! ⚡ #shorts"),
    ("ep03-thanh-pho-cam-ngu", "NẾU LÀ BẠN · Tập 3 Short", ep3_short_js, "2026-12-28T19:00:00+07:00",
     "Ở Thành Phố Này, Ngủ Quá 10 PHÚT Sẽ Bị Đuổi Khỏi Nhà?! 🚨 #shorts"),
    ("ep04-quay-nguoc-60-giay", "NẾU LÀ BẠN · Tập 4 Short", ep4_short_js, "2026-12-29T19:00:00+07:00",
     "Nếu Bạn Quay Ngược Thời Gian Được Đúng 60 GIÂY Mỗi Ngày?! ⏳ #shorts"),
]

for ep_id, htitle, js, pub_at, yt_title in SHORT_META_UPDATES:
    ep_dir = os.path.join(STUDIO, "episodes", ep_id)
    html_p = os.path.join(ep_dir, "index_short.html")
    open(html_p, "w", encoding="utf-8").write(wrap_short_html(htitle, js))

    base_meta = json.load(open(os.path.join(ep_dir, "publish_meta.json"), encoding="utf-8"))
    short_meta = {
        **base_meta,
        "episode_id": f"{ep_id}-short",
        "video_path": f"out/{ep_id}-short-9x16.mp4",
        "thumbnail_path": None, # Shorts auto-pick frame; no custom 16:9 thumbnail needed
        "title": yt_title,
        "description": base_meta["description"] + "\n\n#shorts #youtubeshorts #neulaban #serasaoneu #hoathinh",
        "tags": list(dict.fromkeys(base_meta.get("tags", []) + ["shorts", "youtubeshorts"])),
        "publish_at": pub_at,
    }
    json.dump(short_meta, open(os.path.join(ep_dir, "publish_short_meta.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"BUILT 9:16 SHORT: {ep_id} -> schedule {pub_at}")

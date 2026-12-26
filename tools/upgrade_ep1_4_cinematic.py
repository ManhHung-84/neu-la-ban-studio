#!/usr/bin/env python3
"""
Upgrades Episodes 1, 2, 3, 4 using newly learned skills:
- `threejs-fundamentals` / `lighting` / `materials`: Real WebGL Three.js 3D scenes mounted in st.glContainer
- `shot-director`: Sealed feeling-driven 3D camera moves (FPV track, Slow Push-In, Quarter Orbit, Lonely Pull-Out, Held Stillness)
- `still-to-film`: 2.5D multi-plane depth-parallax (foreground bokeh/petals + midground Mascot + depth-shifted plates) & warm film grade
"""
import json
import os

STUDIO = r"C:\Users\AN\.gemini\antigravity\scratch\neu-la-ban-studio"
T25 = json.load(open(os.path.join(STUDIO, "tools", "ep2_5_timings.json"), encoding="utf-8"))

COMMON_MASCOT_AND_UI = r"""
import * as THREE from "/node_modules/three/build/three.module.js";
import { ExplainerStage } from "/core/runtime/stage.js";
import { clamp, lerp, smoothstep, Easing, createRng } from "/core/runtime/motion.js";

function rrect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
}

// Create a deterministic Three.js WebGL renderer mounted into st.glContainer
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
  const camera = new THREE.PerspectiveCamera(48, st.W / st.H, 0.1, 400);
  return { renderer, scene, camera };
}

// Perfected NẾU LÀ BẠN Mascot with subtle rim-light grade matching film environment
function drawMascot(ctx, cx, cy, scale, t, opts = {}) {
  const {
    mood = "normal",
    raiseHand = 0,
    pointFront = 0,
    tilt = 0,
    lookX = 0,
    lookY = 0,
    rimColor = "rgba(255, 240, 200, 0.25)"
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

  // Subtle cinematic backlight aura behind character
  const aura = ctx.createRadialGradient(0, 20, 40, 0, 20, 220);
  aura.addColorStop(0, rimColor);
  aura.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = aura;
  ctx.beginPath(); ctx.arc(0, 20, 220, 0, Math.PI * 2); ctx.fill();

  // --- TORSO ---
  ctx.save();
  ctx.translate(0, breath * 0.5);

  ctx.fillStyle = HOODIE_DARK;
  ctx.strokeStyle = NAVY;
  ctx.lineWidth = 7;
  ctx.beginPath(); ctx.ellipse(0, 74, 88, 34, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

  ctx.fillStyle = HOODIE;
  ctx.beginPath();
  ctx.moveTo(-106, 275);
  ctx.quadraticCurveTo(-114, 120, -68, 76);
  ctx.lineTo(68, 76);
  ctx.quadraticCurveTo(114, 120, 106, 275);
  ctx.closePath();
  ctx.fill(); ctx.stroke();

  ctx.fillStyle = HOODIE_LIGHT;
  ctx.beginPath(); ctx.ellipse(-42, 108, 26, 12, -0.35, 0, Math.PI * 2); ctx.fill();

  ctx.fillStyle = HOODIE_DARK;
  ctx.beginPath();
  ctx.moveTo(-58, 224); ctx.lineTo(-44, 152); ctx.lineTo(44, 152); ctx.lineTo(58, 224);
  ctx.closePath(); ctx.fill(); ctx.stroke();

  ctx.fillStyle = HOODIE;
  ctx.beginPath();
  ctx.moveTo(-58, 76); ctx.quadraticCurveTo(0, 108, 58, 76); ctx.quadraticCurveTo(0, 92, -58, 76);
  ctx.fill(); ctx.stroke();

  ctx.strokeStyle = NAVY; ctx.lineWidth = 10; ctx.lineCap = "round";
  ctx.beginPath();
  ctx.moveTo(-22, 94); ctx.quadraticCurveTo(-26, 122, -20, 146);
  ctx.moveTo(22, 94);  ctx.quadraticCurveTo(26, 122, 20, 146);
  ctx.stroke();
  ctx.strokeStyle = "#FFFFFF"; ctx.lineWidth = 5;
  ctx.beginPath();
  ctx.moveTo(-22, 94); ctx.quadraticCurveTo(-26, 122, -20, 146);
  ctx.moveTo(22, 94);  ctx.quadraticCurveTo(26, 122, 20, 146);
  ctx.stroke();

  // Left arm (positive angle raises outward & upward)
  ctx.save();
  ctx.translate(-86, 106);
  const armAngle = lerp(0.28, 2.35, Easing.easeOutBack(clamp(raiseHand, 0, 1)));
  ctx.rotate(armAngle);
  ctx.fillStyle = HOODIE; ctx.strokeStyle = NAVY; ctx.lineWidth = 7;
  rrect(ctx, -20, -14, 42, 94, 20); ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#FFFFFF";
  ctx.beginPath(); ctx.arc(0, 88, 22, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.restore();

  // Right arm (pointing forward when pointFront > 0)
  ctx.save();
  ctx.translate(86, 106);
  if (pointFront > 0.05) {
    const p = Easing.easeOutBack(clamp(pointFront, 0, 1));
    ctx.rotate(lerp(-0.28, -0.85, p));
    ctx.fillStyle = HOODIE; ctx.strokeStyle = NAVY; ctx.lineWidth = 7;
    rrect(ctx, -22, -14, 42, 84, 20); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#FFFFFF";
    ctx.beginPath(); ctx.arc(4, 78, 24, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    rrect(ctx, -4, 86, 18, 28, 9); ctx.fill(); ctx.stroke();
  } else {
    ctx.rotate(-0.28 + Math.sin(t * 2.2) * 0.04);
    ctx.fillStyle = HOODIE; ctx.strokeStyle = NAVY; ctx.lineWidth = 7;
    rrect(ctx, -22, -14, 42, 90, 20); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#FFFFFF";
    ctx.beginPath(); ctx.arc(0, 84, 21, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }
  ctx.restore();
  ctx.restore(); // end torso

  // --- HEAD ---
  ctx.save();
  ctx.translate(0, -28 + breath * 0.35);

  ctx.fillStyle = "#FFFFFF"; ctx.strokeStyle = NAVY; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.arc(0, 0, 96, 0, Math.PI * 2); ctx.fill();

  ctx.save();
  ctx.clip();
  ctx.fillStyle = "#E2E8F0";
  ctx.beginPath(); ctx.arc(24, 16, 94, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.beginPath(); ctx.arc(-8, -8, 92, 0, Math.PI * 2); ctx.fill();
  ctx.restore();

  ctx.strokeStyle = NAVY; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.arc(0, 0, 96, 0, Math.PI * 2); ctx.stroke();

  ctx.fillStyle = "rgba(255, 107, 43, 0.18)";
  ctx.beginPath();
  ctx.ellipse(-48, 22, 16, 9, 0, 0, Math.PI * 2);
  ctx.ellipse(48, 22, 16, 9, 0, 0, Math.PI * 2);
  ctx.fill();

  for (const dir of [-1, 1]) {
    ctx.save();
    ctx.translate(dir * 34 + lookX * 5, -4 + lookY * 4);
    if (isBlinking || mood === "warm") {
      ctx.strokeStyle = NAVY; ctx.lineWidth = 6.5; ctx.lineCap = "round";
      ctx.beginPath();
      if (mood === "warm" && !isBlinking) ctx.arc(0, 4, 16, Math.PI * 1.12, Math.PI * 1.88);
      else { ctx.moveTo(-16, 2); ctx.quadraticCurveTo(0, 8, 16, 2); }
      ctx.stroke();
    } else {
      const eyeR = mood === "shock" ? 21 : 18;
      ctx.fillStyle = "#FFFFFF"; ctx.strokeStyle = NAVY; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.ellipse(0, 0, eyeR, mood === "smirk" ? 13 : eyeR * 1.08, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#1E293B";
      ctx.beginPath(); ctx.arc(lookX * 3, lookY * 2 + (mood === "smirk" ? 2 : 0), mood === "shock" ? 8 : 11, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#FFFFFF";
      ctx.beginPath(); ctx.arc(lookX * 3 - 4, lookY * 2 - 4, 4.2, 0, Math.PI * 2); ctx.fill();
      if (mood === "smirk") {
        ctx.fillStyle = "#FFFFFF"; ctx.fillRect(-20, -22, 40, 14);
        ctx.strokeStyle = NAVY; ctx.lineWidth = 5.5;
        ctx.beginPath(); ctx.moveTo(-19, -8); ctx.lineTo(19, -8); ctx.stroke();
      }
    }
    ctx.strokeStyle = NAVY; ctx.lineWidth = 5.5; ctx.lineCap = "round";
    ctx.beginPath();
    if (mood === "shock") { ctx.moveTo(-16, -30); ctx.quadraticCurveTo(0, -39, 16, -30); }
    else if (mood === "determined") { ctx.moveTo(-16, dir === -1 ? -28 : -22); ctx.lineTo(16, dir === -1 ? -22 : -28); }
    else if (mood === "sad") { ctx.moveTo(-16, dir === -1 ? -22 : -30); ctx.lineTo(16, dir === -1 ? -30 : -22); }
    else { ctx.moveTo(-15, -26); ctx.quadraticCurveTo(0, -32, 15, -26); }
    ctx.stroke();
    ctx.restore();
  }

  ctx.strokeStyle = NAVY; ctx.lineWidth = 5.5; ctx.lineCap = "round";
  ctx.beginPath();
  if (mood === "shock") {
    ctx.fillStyle = "#991B1B"; ctx.ellipse(0, 34, 13, 16, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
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

  ctx.fillStyle = "rgba(15, 23, 42, 0.30)";
  rrect(ctx, -w / 2 + 8, -h / 2 + 12, w, h, 24);
  ctx.fill();

  ctx.fillStyle = "#FFFFFF";
  ctx.strokeStyle = "#141B38";
  ctx.lineWidth = 6;
  rrect(ctx, -w / 2, -h / 2, w, h, 24);
  ctx.fill(); ctx.stroke();

  ctx.fillStyle = accentColor;
  rrect(ctx, -w / 2 + 12, -h / 2 + 12, w - 24, 16, 8);
  ctx.fill();

  ctx.fillStyle = "#0F172A";
  ctx.font = '900 38px "Segoe UI", Inter, sans-serif';
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(title, 0, subtitle ? -8 : 6);

  if (subtitle) {
    ctx.fillStyle = "#475569";
    ctx.font = '700 22px "Segoe UI", Inter, sans-serif';
    ctx.fillText(subtitle, 0, 36);
  }
  ctx.restore();
}

// Cinematic film finish: subtle vignette + warm highlight bloom (from still-to-film)
function drawFilmGrade(ctx, W, H, tint = "rgba(15,23,42,0.34)") {
  const vg = ctx.createRadialGradient(W * 0.5, H * 0.5, W * 0.30, W * 0.5, H * 0.5, W * 0.72);
  vg.addColorStop(0, "rgba(0,0,0,0)");
  vg.addColorStop(1, tint);
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);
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
{COMMON_MASCOT_AND_UI}
{body_js}
</script>
</body>
</html>
"""

# ==============================================================================
# EPISODE 1 UPGRADE: still-to-film 2.5D Depth-Parallax + Three.js 3D Time Portal
# + shot-director sealed camera moves (Slow Push-In, Quarter Orbit, Held Stillness)
# ==============================================================================
t1 = T25.get("ep01-quay-lai-cap-3", {"total_dur": 56.0})
d1 = t1["total_dur"]
ep1_js = f"""
const DURATION = {d1};
const st = new ExplainerStage({{ id: "neu-la-ban-ep01-v2", title: "Nếu bạn có thể quay lại thời cấp III?", duration: DURATION, fps: 30, bg: "#0F172A" }});
""" + r"""
window.READY = false;

// --- REAL THREE.JS 3D TIME-REWIND VORTEX FOR ACT 2 ---
const { renderer, scene, camera } = initThree(st);
scene.fog = new THREE.FogExp2(0x0c4a6e, 0.032);
scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x0f172a, 1.1));
const keyLight = new THREE.DirectionalLight(0xffedd5, 2.2);
keyLight.position.set(8, 12, 10);
scene.add(keyLight);
const rimLight = new THREE.PointLight(0xff6b2b, 30, 40);
rimLight.position.set(-6, 4, 6);
scene.add(rimLight);

const portalGroup = new THREE.Group();
scene.add(portalGroup);

const rings = [];
const goldMat = new THREE.MeshStandardMaterial({ color: 0xfbbf24, metalness: 0.78, roughness: 0.25, emissive: 0x78350f, emissiveIntensity: 0.3 });
const cyanMat = new THREE.MeshStandardMaterial({ color: 0x38bdf8, metalness: 0.45, roughness: 0.2, emissive: 0x0369a1, emissiveIntensity: 0.55 });
const coralMat = new THREE.MeshStandardMaterial({ color: 0xff6b2b, metalness: 0.3, roughness: 0.35, emissive: 0x9a3412, emissiveIntensity: 0.4 });

for (let i = 0; i < 9; i++) {
  const geo = new THREE.TorusGeometry(2.4 + i * 0.95, i % 2 === 0 ? 0.09 : 0.055, 16, 64);
  const mesh = new THREE.Mesh(geo, i % 3 === 0 ? goldMat : (i % 3 === 1 ? cyanMat : coralMat));
  mesh.position.z = -i * 2.8;
  portalGroup.add(mesh);
  rings.push(mesh);
}

const rng3 = createRng(101);
const shards = [];
const shardGeo = new THREE.BoxGeometry(0.45, 0.62, 0.04);
const pageMat = new THREE.MeshStandardMaterial({ color: 0xfffbeb, roughness: 0.6, metalness: 0.05 });
for (let i = 0; i < 48; i++) {
  const m = new THREE.Mesh(shardGeo, i % 4 === 0 ? coralMat : pageMat);
  const ang = rng3() * Math.PI * 2;
  const rad = 2.6 + rng3() * 5.2;
  m.position.set(Math.cos(ang) * rad, Math.sin(ang) * rad, -rng3() * 26);
  m.rotation.set(rng3() * 6, rng3() * 6, rng3() * 6);
  portalGroup.add(m);
  shards.push({ m, ang, rad, z0: m.position.z, sp: 1.5 + rng3() * 2.4 });
}

function loadImg(src) {
  return new Promise((resolve) => {
    const img = new Image();
    img.crossOrigin = "anonymous";
    img.onload = () => resolve(img);
    img.onerror = () => resolve(null);
    img.src = src;
  });
}

const [bgDesk, bgClassroom, bgHallway, bgSunset] = await Promise.all([
  loadImg("./assets/bg1_desk.jpg"),
  loadImg("./assets/bg3_classroom.jpg"),
  loadImg("./assets/bg4_hallway.jpg"),
  loadImg("./assets/bg5_sunset.jpg")
]);

const rng = createRng(20261223);
const PETALS_MID = Array.from({ length: 34 }, () => ({
  x0: rng() * 1920, y0: rng() * 1080, vx: -42 - rng() * 48, vy: 22 + rng() * 34,
  size: 7 + rng() * 10, rot0: rng() * 6.28, vrot: (rng() - 0.5) * 2.2, phase: rng() * 6.28,
  hue: rng() > 0.35 ? "#EF4444" : "#F97316"
}));
// Foreground out-of-focus depth-parallax petals (move 2.4x faster!)
const PETALS_FG = Array.from({ length: 12 }, () => ({
  x0: rng() * 1920, y0: rng() * 1080, vx: -115 - rng() * 75, vy: 50 + rng() * 45,
  size: 22 + rng() * 18, rot0: rng() * 6.28, vrot: (rng() - 0.5) * 3.0, phase: rng() * 6.28
}));

function drawBgParallax(ctx, img, W, H, zoom, panX, panY) {
  if (!img) return;
  const imgR = img.width / img.height, canR = W / H;
  let dw, dh;
  if (imgR > canR) { dh = H * zoom; dw = dh * imgR; }
  else { dw = W * zoom; dh = dw / imgR; }
  ctx.drawImage(img, (W - dw) / 2 + panX, (H - dh) / 2 + panY, dw, dh);
}

function drawDepthPetals(ctx, W, H, t, opacity = 1) {
  if (opacity <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = opacity;
  for (const p of PETALS_MID) {
    const x = ((p.x0 + p.vx * t + Math.sin(t * 1.4 + p.phase) * 30) % (W + 80) + (W + 80)) % (W + 80) - 40;
    const y = ((p.y0 + p.vy * t) % (H + 80) + (H + 80)) % (H + 80) - 40;
    ctx.save(); ctx.translate(x, y); ctx.rotate(p.rot0 + p.vrot * t);
    ctx.fillStyle = p.hue;
    ctx.beginPath(); ctx.ellipse(0, 0, p.size, p.size * 0.52, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
  // Foreground soft bokeh petals for 2.5D depth feel
  ctx.globalAlpha = opacity * 0.38;
  for (const p of PETALS_FG) {
    const x = ((p.x0 + p.vx * t) % (W + 160) + (W + 160)) % (W + 160) - 80;
    const y = ((p.y0 + p.vy * t) % (H + 160) + (H + 160)) % (H + 160) - 80;
    ctx.save(); ctx.translate(x, y); ctx.rotate(p.rot0 + p.vrot * t);
    ctx.fillStyle = "#FB7185";
    ctx.beginPath(); ctx.ellipse(0, 0, p.size, p.size * 0.5, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
  ctx.restore();
}

st.start((t, s) => {
  const ctx = s.ctx, W = s.W, H = s.H;
  const inPortal = t >= 9.15 && t < 19.61;
  st.glContainer.style.opacity = inPortal ? "1" : "0";

  if (t < 9.15) {
    // Act 1 · shot-director: Sealed Slow Push-In (intimate awakening) with 2.5D parallax separation
    const p = Easing.easeInOutCubic(clamp(t / 9.15, 0, 1));
    drawBgParallax(ctx, bgDesk, W, H, lerp(1.04, 1.15, p), lerp(18, -36, p), lerp(8, -10, p));

    // Midground Mascot shifts at 1.4x parallax speed relative to background
    const mascotX = lerp(W * 0.74, W * 0.70, p);
    const mascotScale = lerp(1.46, 1.56, p);
    const mood = t > 2.2 && t < 6.8 ? "shock" : (t >= 6.8 ? "smirk" : "normal");
    drawMascot(ctx, mascotX, H * 0.78, mascotScale, t, {
      mood, lookX: -0.55, pointFront: t > 6.9 ? clamp((t - 6.9) / 0.5, 0, 1) : 0,
      rimColor: "rgba(253, 224, 71, 0.30)"
    });

    const curYear = Math.round(lerp(2026, 2016, Easing.easeInOutCubic(clamp((t - 1.2) / 3.4, 0, 1))));
    st.drawChip(`LỚP 12A · ${curYear}`, W * 0.27, H * 0.13, {
      bg: "#FF6B2B", color: "#FFFFFF", border: "rgba(255,255,255,0.4)",
      family: '"Segoe UI", Inter, sans-serif', size: 38, padX: 34, padY: 16, align: "center",
      alpha: smoothstep(0.3, 0.9, t)
    });
    if (t > 6.9) {
      const qPop = Easing.easeOutBack(clamp((t - 6.9) / 0.5, 0, 1));
      drawStoryCard(ctx, W * 0.30, H * 0.44, 490, 144, "BẠN SẼ LÀM GÌ?", "10 NĂM KÝ ỨC · TUỔI 17", "#38BDF8", qPop, -0.02, 1);
    }
    drawFilmGrade(ctx, W, H, "rgba(15,23,42,0.28)");
  } else if (inPortal) {
    // Act 2 · REAL THREE.JS 3D TIME-REWIND VORTEX (Quarter Orbit + Forward Dolly)
    const lt = t - 9.15;
    scene.background = new THREE.Color(0x075985);
    camera.position.set(Math.sin(lt * 0.45) * 1.4, Math.cos(lt * 0.35) * 0.7, lerp(7.5, 4.2, clamp(lt / 10.46, 0, 1)));
    camera.lookAt(0, 0, -10);
    rings.forEach((r, i) => {
      r.rotation.z = -lt * (0.45 + i * 0.08) * (i % 2 === 0 ? 1 : -1);
      r.rotation.x = Math.sin(lt * 0.6 + i) * 0.12;
    });
    shards.forEach((sh) => {
      sh.m.position.z = ((sh.z0 + lt * sh.sp * 2.2) % 28) - 24;
      sh.m.rotation.x += 0.02;
      sh.m.rotation.y = lt * 1.2 + sh.ang;
    });
    renderer.render(scene, camera);

    // Composite 2D Mascot & Cards cleanly over WebGL canvas
    drawDepthPetals(ctx, W, H, t, 0.75);
    const isTwist = t > 13.6;
    drawMascot(ctx, W * 0.50, H * 0.79, 1.54, t, {
      mood: isTwist ? "determined" : "smirk", lookX: isTwist ? 0 : Math.sin(lt * 1.5) * 0.45,
      rimColor: "rgba(56, 189, 248, 0.38)"
    });

    const btcPop = Easing.easeOutBack(clamp((t - 10.3) / 0.55, 0, 1));
    const dismiss = clamp((t - 14.2) / 0.8, 0, 1);
    drawStoryCard(ctx, lerp(W * 0.21, W * 0.15, dismiss), lerp(H * 0.36, H * 0.42, dismiss), 420, 138,
      "BITCOIN 2016", "GIÀU NHANH?", "#F59E0B", btcPop * lerp(1, 0.78, dismiss), -0.05, lerp(1, 0.30, dismiss));
    const examPop = Easing.easeOutBack(clamp((t - 11.8) / 0.55, 0, 1));
    drawStoryCard(ctx, lerp(W * 0.79, W * 0.85, dismiss), lerp(H * 0.36, H * 0.42, dismiss), 420, 138,
      "10 ĐIỂM ĐẠI HỌC", "ĐÁP ÁN SẴN?", "#10B981", examPop * lerp(1, 0.78, dismiss), 0.05, lerp(1, 0.30, dismiss));

    if (t > 15.0) {
      st.drawChip("KHÔNG PHẢI LÀ ĐIỂM SỐ...", W * 0.50, H * 0.12, {
        bg: "#141B38", color: "#FDE047", border: "rgba(253,224,71,0.45)",
        family: '"Segoe UI", Inter, sans-serif', size: 40, padX: 38, padY: 18, align: "center",
        alpha: smoothstep(15.0, 15.6, t)
      });
    }
    drawFilmGrade(ctx, W, H, "rgba(7,89,133,0.34)");
  } else if (t < 30.90) {
    // Act 3 · Classroom 12A: Sealed Lateral Truck Right + Depth Parallax
    const lt = t - 19.61;
    const p = Easing.easeInOutCubic(clamp(lt / 11.29, 0, 1));
    drawBgParallax(ctx, bgClassroom, W, H, lerp(1.06, 1.14, p), lerp(-28, 28, p), lerp(4, -8, p));

    const chalkA = smoothstep(20.2, 21.4, t);
    ctx.save(); ctx.globalAlpha = chalkA * 0.90;
    ctx.fillStyle = "#F8FAFC"; ctx.font = '700 32px "Segoe UI", Inter, sans-serif'; ctx.textAlign = "center";
    ctx.fillText("LỚP 12A · THÁNG 5", W * 0.835 + lerp(-24, 24, p), H * 0.39);
    if (t > 24.3) {
      ctx.fillStyle = "#FDE047"; ctx.font = '800 25px "Segoe UI", Inter, sans-serif';
      ctx.fillText("✓ DÁM GIƠ TAY · DÁM THỬ SAI", W * 0.835 + lerp(-24, 24, p), H * 0.455);
    }
    ctx.restore();

    st.drawChip("ĐIỀU THỨ NHẤT · DÁM LÊN TIẾNG", W * 0.28, H * 0.10, {
      bg: "#FF6B2B", color: "#FFFFFF", border: "rgba(255,255,255,0.38)",
      family: '"Segoe UI", Inter, sans-serif', size: 34, padX: 30, padY: 14, align: "center",
      alpha: smoothstep(19.7, 20.3, t)
    });

    const raise = clamp((t - 24.2) / 0.65, 0, 1);
    const mood = t > 27.2 ? "warm" : (t > 24.2 ? "smirk" : "determined");
    drawMascot(ctx, lerp(W * 0.32, W * 0.37, p), H * 0.79, 1.56, t, {
      mood, raiseHand: raise, lookX: 0.4, rimColor: "rgba(254, 240, 138, 0.32)"
    });
    drawFilmGrade(ctx, W, H, "rgba(15,23,42,0.22)");
  } else if (t < 41.43) {
    // Act 4 · Sunlit Hallway: Courageous Push-In + 2.5D Depth Petals
    const lt = t - 30.90;
    const p = Easing.easeOutCubic(clamp(lt / 10.53, 0, 1));
    drawBgParallax(ctx, bgHallway, W, H, lerp(1.04, 1.16, p), lerp(24, -30, p), 0);
    drawDepthPetals(ctx, W, H, t, 0.95);

    st.drawChip("ĐIỀU THỨ HAI · ĐỪNG QUAY ĐI", W * 0.27, H * 0.10, {
      bg: "#E11D48", color: "#FFFFFF", border: "rgba(255,255,255,0.38)",
      family: '"Segoe UI", Inter, sans-serif', size: 34, padX: 30, padY: 14, align: "center",
      alpha: smoothstep(31.0, 31.6, t)
    });

    drawMascot(ctx, lerp(W * 0.40, W * 0.45, p), H * 0.78, lerp(1.44, 1.60, p), t, {
      mood: t > 36.2 ? "warm" : "determined", lookX: 0.35, rimColor: "rgba(251, 113, 133, 0.34)"
    });

    if (t > 36.0) {
      const cardPop = Easing.easeOutBack(clamp((t - 36.0) / 0.6, 0, 1));
      drawStoryCard(ctx, W * 0.74, H * 0.42, 460, 146, "LỜI CHƯA NÓI...", "TRƯỚC TIẾNG TRỐNG BẾ GIẢNG", "#E11D48", cardPop, 0.03, 1);
    }
    drawFilmGrade(ctx, W, H, "rgba(15,23,42,0.24)");
  } else {
    // Act 5 · Sunset Courtyard: Held Stillness before Twist -> Gentle Pull-Out Reveal
    const lt = t - 41.43;
    const holdP = clamp((lt - 1.8) / 14.0, 0, 1); // 1.8s held stillness before gentle drift!
    drawBgParallax(ctx, bgSunset, W, H, lerp(1.13, 1.04, Easing.easeInOutCubic(holdP)), 0, lerp(-14, 10, holdP));
    drawDepthPetals(ctx, W, H, t, 0.90);

    const pointP = t > 51.0 ? clamp((t - 51.0) / 0.65, 0, 1) : 0;
    const mood = t < 46.2 ? "shock" : (t < 51.0 ? "warm" : "smirk");
    drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {
      mood, pointFront: pointP, rimColor: "rgba(251, 146, 60, 0.42)"
    });

    if (t > 46.2 && t < 51.4) {
      const a = smoothstep(46.2, 46.8, t) * (1 - smoothstep(50.8, 51.4, t));
      st.drawChip("2036  ↺  ĐÚNG NGÀY HÔM NAY", W * 0.50, H * 0.13, {
        bg: "#141B38", color: "#FDE047", border: "rgba(253,224,71,0.45)",
        family: '"Segoe UI", Inter, sans-serif', size: 42, padX: 40, padY: 18, align: "center", alpha: a
      });
    }
    if (t >= 51.2) {
      const pop = Easing.easeOutBack(clamp((t - 51.2) / 0.6, 0, 1));
      drawStoryCard(ctx, W * 0.50, H * 0.21, 800, 152, "NẾU QUAY VỀ TUỔI 17...", "BẠN MUỐN SỬA ĐIỀU GÌ NHẤT? · NẾU LÀ BẠN", "#FF6B2B", pop, 0, 1);
    }
    drawFilmGrade(ctx, W, H, "rgba(15,23,42,0.28)");
    if (t > DURATION - 0.8) {
      ctx.fillStyle = `rgba(15, 23, 42, ${clamp((t - (DURATION - 0.8)) / 0.8, 0, 1)})`;
      ctx.fillRect(0, 0, W, H);
    }
  }

  drawWarmFlash(ctx, W, H, t, 9.15, 0.40);
  drawWarmFlash(ctx, W, H, t, 19.61, 0.42);
  drawWarmFlash(ctx, W, H, t, 30.90, 0.42);
  drawWarmFlash(ctx, W, H, t, 41.43, 0.48);
});
"""

# ==============================================================================
# EPISODE 2 UPGRADE: REAL THREE.JS 3D LOW-POLY STADIUM TRACK & FROZEN 3D CITY
# ==============================================================================
t2 = T25["ep02-chon-toc-do-moi-sang"]
s2, d2 = t2["starts"], t2["total_dur"]
ep2_js = f"""
const DURATION = {d2};
const S = {json.dumps(s2)};
const st = new ExplainerStage({{ id: "ep02-speed-3d", title: "Chọn Tốc Độ Mỗi Sáng", duration: DURATION, fps: 30, bg: "#38BDF8" }});
const {{ renderer, scene, camera }} = initThree(st);

// Lights
const hemi = new THREE.HemisphereLight(0xe0f2fe, 0x15803d, 1.25);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff7ed, 2.0);
sun.position.set(14, 24, 16);
scene.add(sun);

// --- 3D TRACK WORLD (Act 1 & 2) ---
const trackWorld = new THREE.Group();
scene.add(trackWorld);

const grass = new THREE.Mesh(new THREE.PlaneGeometry(240, 260), new THREE.MeshStandardMaterial({{ color: 0x22c55e, roughness: 0.85 }}));
grass.rotation.x = -Math.PI / 2;
trackWorld.add(grass);

const track = new THREE.Mesh(new THREE.PlaneGeometry(16, 260), new THREE.MeshStandardMaterial({{ color: 0xea580c, roughness: 0.7 }}));
track.rotation.x = -Math.PI / 2; track.position.y = 0.02;
trackWorld.add(track);

// White lane stripes
const laneMat = new THREE.MeshBasicMaterial({{ color: 0xffffff }});
for (let i = -3; i <= 3; i++) {{
  const stripe = new THREE.Mesh(new THREE.PlaneGeometry(0.14, 260), laneMat);
  stripe.rotation.x = -Math.PI / 2; stripe.position.set(i * 2.4, 0.04, 0);
  trackWorld.add(stripe);
}}

// Low-poly stylized autumn/green trees lining both sides of the track (TOI-Histoire aesthetic!)
const trunkMat = new THREE.MeshStandardMaterial({{ color: 0x78350f, roughness: 0.9 }});
const leafMats = [
  new THREE.MeshStandardMaterial({{ color: 0xf97316, roughness: 0.7 }}),
  new THREE.MeshStandardMaterial({{ color: 0xfacc15, roughness: 0.7 }}),
  new THREE.MeshStandardMaterial({{ color: 0x16a34a, roughness: 0.7 }})
];
const trees = [];
for (let i = 0; i < 36; i++) {{
  const side = i % 2 === 0 ? -1 : 1;
  const g = new THREE.Group();
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.38, 2.2, 6), trunkMat);
  trunk.position.y = 1.1; g.add(trunk);
  const crown = new THREE.Mesh(new THREE.DodecahedronGeometry(1.65, 0), leafMats[i % 3]);
  crown.position.y = 3.2; g.add(crown);
  const z0 = -i * 7.2;
  g.position.set(side * (10.5 + (i % 3) * 2.2), 0, z0);
  trackWorld.add(g);
  trees.push({{ g, z0 }});
}}

// --- 3D CITY WORLD (Act 3 & 4) ---
const cityWorld = new THREE.Group();
scene.add(cityWorld);
const groundCity = new THREE.Mesh(new THREE.PlaneGeometry(240, 240), new THREE.MeshStandardMaterial({{ color: 0x1e293b, roughness: 0.9 }}));
groundCity.rotation.x = -Math.PI / 2; cityWorld.add(groundCity);

const rngC = createRng(202);
const bMat1 = new THREE.MeshStandardMaterial({{ color: 0x334155, roughness: 0.65, metalness: 0.2 }});
const bMat2 = new THREE.MeshStandardMaterial({{ color: 0x0369a1, roughness: 0.5, metalness: 0.25 }});
for (let i = 0; i < 42; i++) {{
  const bw = 2.4 + rngC() * 3.0, bh = 5 + rngC() * 18, bd = 2.4 + rngC() * 3.0;
  const b = new THREE.Mesh(new THREE.BoxGeometry(bw, bh, bd), i % 2 === 0 ? bMat1 : bMat2);
  const col = (i % 7) - 3;
  const row = Math.floor(i / 7);
  b.position.set(col * 6.8 + (col >= 0 ? 3.5 : -3.5), bh / 2, -row * 8.5 - 4);
  cityWorld.add(b);
}}

function drawSpeedDial(ctx, cx, cy, r, speedRatio, label) {{
  ctx.save(); ctx.translate(cx, cy);
  ctx.fillStyle = "#FFFFFF"; ctx.strokeStyle = "#141B38"; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.arc(0, 0, r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.lineWidth = 18; ctx.lineCap = "round"; ctx.strokeStyle = "#E2E8F0";
  ctx.beginPath(); ctx.arc(0, 0, r - 28, Math.PI * 0.75, Math.PI * 2.25); ctx.stroke();
  const endA = lerp(Math.PI * 0.75, Math.PI * 2.25, clamp(speedRatio, 0, 1));
  ctx.strokeStyle = speedRatio > 0.6 ? "#FF6B2B" : "#0EA5E9";
  ctx.beginPath(); ctx.arc(0, 0, r - 28, Math.PI * 0.75, endA); ctx.stroke();
  ctx.save(); ctx.rotate(endA); ctx.strokeStyle = "#141B38"; ctx.lineWidth = 8;
  ctx.beginPath(); ctx.moveTo(-16, 0); ctx.lineTo(r - 44, 0); ctx.stroke(); ctx.restore();
  ctx.fillStyle = "#141B38"; ctx.beginPath(); ctx.arc(0, 0, 14, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#0F172A"; ctx.font = '900 34px "Segoe UI", Inter, sans-serif'; ctx.textAlign = "center";
  ctx.fillText(label, 0, r * 0.56); ctx.restore();
}}

st.start((t, s) => {{
  const ctx = s.ctx, W = s.W, H = s.H;
  const cut1 = S[1] || 8.0, cut2 = S[3] || 22.0, cut3 = S[5] || 38.0, cut4 = S[7] || 52.0;

  if (t < cut1) {{
    // Act 1: 3D Sunny Track Establishing Wide + Slow Push-In
    trackWorld.visible = true; cityWorld.visible = false;
    scene.background = new THREE.Color(0x7dd3fc);
    scene.fog = new THREE.FogExp2(0xbae6fd, 0.012);
    const p = clamp(t / cut1, 0, 1);
    camera.position.set(lerp(-3, 0, p), lerp(4.8, 3.2, p), lerp(16, 8, p));
    camera.lookAt(0, 1.5, -24);
    renderer.render(scene, camera);

    const dialP = Easing.easeOutCubic(clamp((t - 1.2) / 3.2, 0, 1));
    drawSpeedDial(ctx, W * 0.26, H * 0.52, 185, dialP, `${{Math.round(lerp(5, 500, dialP))}} KM/H`);
    st.drawChip("MỖI SÁNG · TỰ CHỌN TỐC ĐỘ", W * 0.28, H * 0.10, {{
      bg: "#FF6B2B", color: "#FFFFFF", size: 34, padX: 30, padY: 14, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    drawMascot(ctx, W * 0.72, H * 0.79, 1.54, t, {{ mood: t > 3.5 ? "smirk" : "normal", raiseHand: clamp((t - 4.0)/0.6, 0, 1), lookX: -0.45 }});
  }} else if (t < cut2) {{
    // Act 2: shot-director FPV Low-Altitude 500 km/h Track Sprint!
    trackWorld.visible = true; cityWorld.visible = false;
    scene.background = new THREE.Color(0x38bdf8);
    scene.fog = new THREE.FogExp2(0x7dd3fc, 0.014);
    const lt = t - cut1;
    trees.forEach((tr) => {{
      tr.g.position.z = ((tr.z0 + lt * 46) % 130) - 115;
    }});
    camera.position.set(Math.sin(lt * 2.5) * 0.6, 2.2, 6);
    camera.lookAt(0, 1.6, -40);
    renderer.render(scene, camera);

    const scPop = Easing.easeOutBack(clamp((lt - 1.8) / 0.55, 0, 1));
    drawStoryCard(ctx, W * 0.23, H * 0.25, 430, 144, "HẠNG 1 · 2,9 GIÂY", "BẠN (500 KM/H)", "#FF6B2B", scPop, -0.03, 1);
    drawStoryCard(ctx, W * 0.77, H * 0.25, 430, 144, "HẠNG 2 · 52 GIÂY", "ĐỐI THỦ BẮT NẠT", "#64748B", scPop, 0.03, 1);
    drawMascot(ctx, W * 0.50, H * 0.79, 1.54, t, {{ mood: "smirk", raiseHand: clamp((lt - 1.5)/0.6, 0, 1) }});
  }} else if (t < cut3) {{
    // Act 3: 3D Frozen City (Slow Lonely Pull-Out as world feels cold & frozen)
    trackWorld.visible = false; cityWorld.visible = true;
    const isLonely = t > (S[4] || (cut2 + 7.5));
    scene.background = new THREE.Color(isLonely ? 0x0f172a : 0x0284c7);
    scene.fog = new THREE.FogExp2(isLonely ? 0x1e293b : 0x38bdf8, 0.022);
    const p = clamp((t - cut2) / (cut3 - cut2), 0, 1);
    camera.position.set(Math.sin(p * 1.1) * 4.5, lerp(5.0, 11.0, p), lerp(4.0, 18.0, p));
    camera.lookAt(0, 4.5, -18);
    renderer.render(scene, camera);

    st.drawChip(isLonely ? "THẾ GIỚI ĐỨNG IM LẠNH LẼO..." : "10 GIÂY XONG BÀI · 30 GIÂY DỌN NHÀ", W * 0.50, H * 0.11, {{
      bg: isLonely ? "#141B38" : "#FF6B2B", color: isLonely ? "#94A3B8" : "#FFFFFF",
      size: 36, padX: 34, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    drawStoryCard(ctx, W * 0.24, H * 0.42, 420, 138, isLonely ? "0 NGƯỜI THEO KỊP" : "100x TỐC ĐỘ", isLonely ? "CÔ ĐƠN GIỮA ĐÁM ĐÔNG" : "MỌI THỨ TRONG CHỚP MẮT", isLonely ? "#64748B" : "#F59E0B", 1, -0.02, 1);
    drawMascot(ctx, W * 0.68, H * 0.79, 1.54, t, {{ mood: isLonely ? "sad" : "smirk", lookX: -0.4 }});
  }} else {{
    // Act 4: Warm Golden-Hour Sunset over 3D City (Slow Intimate Push-In at 0.5x)
    trackWorld.visible = false; cityWorld.visible = true;
    const isFinalQ = t >= cut4;
    scene.background = new THREE.Color(0xfb923c);
    scene.fog = new THREE.FogExp2(0xfdba74, 0.024);
    const p = clamp((t - cut3) / (DURATION - cut3), 0, 1);
    camera.position.set(0, lerp(10.0, 6.2, p), lerp(16.0, 9.0, p));
    camera.lookAt(0, 5.0, -22);
    renderer.render(scene, camera);

    if (!isFinalQ) {{
      drawSpeedDial(ctx, W * 0.25, H * 0.50, 175, 0.12, "0.5x CHẬM LẠI");
      st.drawChip("BIẾT LÚC NÀO NÊN CHẬM LẠI", W * 0.58, H * 0.13, {{
        bg: "#141B38", color: "#FDE047", size: 38, padX: 34, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
      }});
      drawMascot(ctx, W * 0.66, H * 0.79, 1.54, t, {{ mood: "warm", lookX: -0.2, rimColor: "rgba(254, 215, 170, 0.45)" }});
    }} else {{
      const pop = Easing.easeOutBack(clamp((t - cut4) / 0.55, 0, 1));
      drawStoryCard(ctx, W * 0.50, H * 0.22, 820, 152, "100x NHANH  hay  0.5x CHẬM?", "SÁNG MAI BẠN CHỌN TỐC ĐỘ NÀO? · NẾU LÀ BẠN", "#FF6B2B", pop, 0, 1);
      drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {{ mood: "smirk", pointFront: clamp((t - cut4) / 0.6, 0, 1) }});
    }}
    if (t > DURATION - 0.8) {{
      ctx.fillStyle = `rgba(15, 23, 42, ${{clamp((t - (DURATION - 0.8)) / 0.8, 0, 1)}})`;
      ctx.fillRect(0, 0, W, H);
    }}
  }}
  drawFilmGrade(ctx, W, H, "rgba(15,23,42,0.26)");
  drawWarmFlash(ctx, W, H, t, cut1); drawWarmFlash(ctx, W, H, t, cut2); drawWarmFlash(ctx, W, H, t, cut3);
}});
"""

# ==============================================================================
# EPISODE 3 UPGRADE: REAL THREE.JS 3D SLEEPLESS NEON METROPOLIS + GOLDEN SANCTUARY
# ==============================================================================
t3 = T25["ep03-thanh-pho-cam-ngu"]
s3, d3 = t3["starts"], t3["total_dur"]
ep3_js = f"""
const DURATION = {d3};
const S = {json.dumps(s3)};
const st = new ExplainerStage({{ id: "ep03-no-sleep-3d", title: "Thành Phố Cấm Ngủ", duration: DURATION, fps: 30, bg: "#0F172A" }});
const {{ renderer, scene, camera }} = initThree(st);

scene.add(new THREE.HemisphereLight(0x38bdf8, 0x0f172a, 0.85));
const alertLight = new THREE.DirectionalLight(0xef4444, 0.0);
alertLight.position.set(8, 18, 12); scene.add(alertLight);
const warmLight = new THREE.PointLight(0xfbbf24, 0.0, 60);
warmLight.position.set(0, 6, 4); scene.add(warmLight);

// Create crisp emissive skyscraper window canvas texture
const winCan = document.createElement("canvas");
winCan.width = 128; winCan.height = 256;
const wctx = winCan.getContext("2d");
wctx.fillStyle = "#1e293b"; wctx.fillRect(0, 0, 128, 256);
for (let r = 0; r < 12; r++) {{
  for (let c = 0; c < 4; c++) {{
    wctx.fillStyle = (r + c) % 5 === 0 ? "#38bdf8" : "#fde047";
    wctx.fillRect(10 + c * 28, 10 + r * 20, 18, 12);
  }}
}}
const winTex = new THREE.CanvasTexture(winCan);
winTex.colorSpace = THREE.SRGBColorSpace;
const towerMat = new THREE.MeshStandardMaterial({{ map: winTex, emissiveMap: winTex, emissive: new THREE.Color(0xffffff), emissiveIntensity: 0.72, roughness: 0.45 }});

const cityGroup = new THREE.Group();
scene.add(cityGroup);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(240, 240), new THREE.MeshStandardMaterial({{ color: 0x0f172a, roughness: 0.8 }}));
floor.rotation.x = -Math.PI / 2; cityGroup.add(floor);

const rng3 = createRng(303);
for (let i = 0; i < 48; i++) {{
  const bw = 2.6 + rng3() * 2.8, bh = 8 + rng3() * 22, bd = 2.6 + rng3() * 2.8;
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(bw, bh, bd), towerMat);
  const col = (i % 8) - 3.5;
  const row = Math.floor(i / 8);
  mesh.position.set(col * 5.8 + (col >= 0 ? 2.5 : -2.5), bh / 2, -row * 7.5 - 2);
  cityGroup.add(mesh);
}}

// Floating 3D Golden Sanctuary Lanterns (Act 3)
const lanternGroup = new THREE.Group();
scene.add(lanternGroup);
const lanMat = new THREE.MeshStandardMaterial({{ color: 0xfef3c7, emissive: 0xf59e0b, emissiveIntensity: 1.4, roughness: 0.3 }});
const lanterns = [];
for (let i = 0; i < 36; i++) {{
  const m = new THREE.Mesh(new THREE.SphereGeometry(0.42, 16, 16), lanMat);
  const x = (rng3() - 0.5) * 26, y = 1 + rng3() * 14, z = -2 - rng3() * 22;
  m.position.set(x, y, z);
  lanternGroup.add(m);
  lanterns.push({{ m, y0: y, ph: rng3() * 6.28 }});
}}

st.start((t, s) => {{
  const ctx = s.ctx, W = s.W, H = s.H;
  const cut1 = S[2] || 15.0, cut2 = S[4] || 30.0, cut3 = S[6] || 46.0, cut4 = S[7] || 54.0;

  if (t < cut1) {{
    // Act 1: 3D Drone Fly-Through of Sleepless Neon Metropolis + Red Alert Pulse
    cityGroup.visible = true; lanternGroup.visible = false;
    const alertPulse = t > (S[1] || 7.0) ? (0.5 + 0.5 * Math.sin(t * 9.0)) : 0;
    alertLight.intensity = alertPulse * 2.5; warmLight.intensity = 0;
    scene.background = new THREE.Color(0x0f172a);
    scene.fog = new THREE.FogExp2(0x1e1b4b, 0.022);
    const p = clamp(t / cut1, 0, 1);
    camera.position.set(Math.sin(p * 1.4) * 3.0, lerp(14, 7.5, p), lerp(16, 2, p));
    camera.lookAt(0, 6, -24);
    renderer.render(scene, camera);

    if (alertPulse > 0) {{ ctx.fillStyle = `rgba(239,68,68,${{alertPulse * 0.14}})`; ctx.fillRect(0, 0, W, H); }}
    st.drawChip("THÀNH PHỐ CẤM NGỦ · QUÁ 10 PHÚT = ĐUỔI KHỎI NHÀ", W * 0.50, H * 0.10, {{
      bg: alertPulse > 0.5 ? "#DC2626" : "#FF6B2B", color: "#FFFFFF", size: 32, padX: 30, padY: 14, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    const rem = Math.max(1, Math.round(lerp(599, 540, p)));
    drawStoryCard(ctx, W * 0.25, H * 0.44, 430, 150, `${{String(Math.floor(rem/60)).padStart(2,"0")}}:${{String(rem%60).padStart(2,"0")}}`, "VÒNG TAY CẢNH BÁO NGỦ", "#EF4444", 1, -0.02, 1);
    drawMascot(ctx, W * 0.70, H * 0.79, 1.54, t, {{ mood: t > (S[1] || 7.0) ? "shock" : "determined", lookX: -0.4 }});
  }} else if (t < cut2) {{
    // Act 2: Lonely Orbit around 3D Towers (24/7 Coffee -> Hollow Shadows)
    cityGroup.visible = true; lanternGroup.visible = false;
    alertLight.intensity = 0; warmLight.intensity = 0;
    const isShadow = t > (S[3] || (cut1 + 7.5));
    scene.background = new THREE.Color(isShadow ? 0x090d16 : 0x1e1b4b);
    scene.fog = new THREE.FogExp2(isShadow ? 0x090d16 : 0x1e1b4b, 0.028);
    const p = clamp((t - cut1) / (cut2 - cut1), 0, 1);
    camera.position.set(lerp(-6, 6, p), 9.5, lerp(10, 18, p));
    camera.lookAt(0, 7, -16);
    renderer.render(scene, camera);

    st.drawChip(isShadow ? "NGÀY THỨ 3 · KHÔNG AI CÒN CƯỜI..." : "CÀ PHÊ 24/7 · CẤM BÁN GIƯỜNG NGỦ", W * 0.50, H * 0.11, {{
      bg: isShadow ? "#334155" : "#F59E0B", color: "#FFFFFF", size: 35, padX: 34, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    drawStoryCard(ctx, W * 0.24, H * 0.42, 420, 142, isShadow ? "0 GIẤC MƠ" : "GIÀU GẤP 2", isShadow ? "ĐI LẠI NHƯ NHỮNG CÁI BÓNG" : "NHƯNG CẤM NHẮM MẮT", isShadow ? "#64748B" : "#F59E0B", 1, -0.03, 1);
    drawMascot(ctx, W * 0.68, H * 0.79, 1.54, t, {{ mood: isShadow ? "sad" : "shock", lookX: -0.3 }});
  }} else if (t < cut3) {{
    // Act 3: 3D Secret Underground Sanctuary (Floating Golden Lanterns + Slow Push-In)
    cityGroup.visible = false; lanternGroup.visible = true;
    alertLight.intensity = 0; warmLight.intensity = 35;
    scene.background = new THREE.Color(0x271c19);
    scene.fog = new THREE.FogExp2(0x451a03, 0.035);
    lanterns.forEach((l) => {{ l.m.position.y = l.y0 + Math.sin(t * 1.4 + l.ph) * 0.8; }});
    const p = clamp((t - cut2) / (cut3 - cut2), 0, 1);
    camera.position.set(Math.sin(p * 0.8) * 2.2, 6.5, lerp(12, 4.5, p));
    camera.lookAt(0, 6.5, -14);
    renderer.render(scene, camera);

    const isMayor = t > (S[5] || (cut2 + 8.0));
    st.drawChip(isMayor ? "NGƯỜI ĐỨNG GÁC: CHÍNH LÀ THỊ TRƯỞNG!" : "CĂN PHÒNG BÍ MẬT DƯỚI THƯ VIỆN CŨ", W * 0.50, H * 0.11, {{
      bg: "#141B38", color: "#FDE047", size: 36, padX: 34, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    drawStoryCard(ctx, W * 0.74, H * 0.44, 440, 146, isMayor ? "BÍ MẬT THỊ TRƯỞNG" : "1 TIẾNG NGỦ TRỘM", isMayor ? "KẺ KÝ LUẬT CẤM NGỦ" : "THAY PHIÊN NHAU CANH GÁC", "#FF6B2B", 1, 0.03, 1);
    drawMascot(ctx, W * 0.34, H * 0.79, 1.54, t, {{ mood: isMayor ? "shock" : "warm", lookX: 0.4, rimColor: "rgba(251, 191, 36, 0.42)" }});
  }} else {{
    // Act 4: Peaceful Starry Lantern Sky + Final Question
    cityGroup.visible = false; lanternGroup.visible = true;
    const isFinalQ = t >= cut4;
    warmLight.intensity = 22;
    scene.background = new THREE.Color(0x0c1e3d);
    scene.fog = new THREE.FogExp2(0x1e3a8a, 0.025);
    lanterns.forEach((l) => {{ l.m.position.y = l.y0 + Math.sin(t * 1.1 + l.ph) * 0.7; }});
    camera.position.set(0, 7.0, 9.0); camera.lookAt(0, 8.5, -14);
    renderer.render(scene, camera);

    if (!isFinalQ) {{
      st.drawChip("KHÔNG GÌ MUA NỔI MỘT GIẤC NGỦ BÌNH YÊN", W * 0.50, H * 0.14, {{
        bg: "#141B38", color: "#FDE047", size: 38, padX: 36, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
      }});
      drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {{ mood: "warm" }});
    }} else {{
      const pop = Easing.easeOutBack(clamp((t - cut4) / 0.55, 0, 1));
      drawStoryCard(ctx, W * 0.50, H * 0.22, 820, 152, "BẠN TRỤ ĐƯỢC BAO NHIÊU TIẾNG?", "Ở THÀNH PHỐ CẤM NGỦ · NẾU LÀ BẠN", "#FF6B2B", pop, 0, 1);
      drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {{ mood: "smirk", pointFront: clamp((t - cut4) / 0.6, 0, 1) }});
    }}
    if (t > DURATION - 0.8) {{
      ctx.fillStyle = `rgba(15, 23, 42, ${{clamp((t - (DURATION - 0.8)) / 0.8, 0, 1)}})`;
      ctx.fillRect(0, 0, W, H);
    }}
  }}
  drawFilmGrade(ctx, W, H, "rgba(15,23,42,0.34)");
  drawWarmFlash(ctx, W, H, t, cut1); drawWarmFlash(ctx, W, H, t, cut2); drawWarmFlash(ctx, W, H, t, cut3);
}});
"""

# ==============================================================================
# EPISODE 4 UPGRADE: REAL THREE.JS 3D CLOCKWORK PORTAL & RAINY 3D TRAIN STATION
# ==============================================================================
t4 = T25["ep04-quay-nguoc-60-giay"]
s4, d4 = t4["starts"], t4["total_dur"]
ep4_js = f"""
const DURATION = {d4};
const S = {json.dumps(s4)};
const st = new ExplainerStage({{ id: "ep04-rewind60-3d", title: "Quay Ngược 60 Giây", duration: DURATION, fps: 30, bg: "#0F172A" }});
const {{ renderer, scene, camera }} = initThree(st);

scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x0f172a, 1.1));
const dLight = new THREE.DirectionalLight(0xffedd5, 2.0);
dLight.position.set(10, 14, 12); scene.add(dLight);

// --- 3D CLOCKWORK PORTAL (Act 1) ---
const clockGroup = new THREE.Group();
scene.add(clockGroup);
const ringMats = [
  new THREE.MeshStandardMaterial({{ color: 0xfbbf24, metalness: 0.75, roughness: 0.25 }}),
  new THREE.MeshStandardMaterial({{ color: 0x38bdf8, metalness: 0.5, roughness: 0.2, emissive: 0x0369a1, emissiveIntensity: 0.45 }}),
  new THREE.MeshStandardMaterial({{ color: 0xff6b2b, metalness: 0.35, roughness: 0.3 }})
];
const clockRings = [];
for (let i = 0; i < 8; i++) {{
  const r = new THREE.Mesh(new THREE.TorusGeometry(2.2 + i * 0.9, 0.08, 16, 64), ringMats[i % 3]);
  r.position.z = -i * 2.5;
  clockGroup.add(r);
  clockRings.push(r);
}}

// --- 3D RAINY TRAIN STATION (Act 2) ---
const stationGroup = new THREE.Group();
scene.add(stationGroup);
const plat = new THREE.Mesh(new THREE.BoxGeometry(60, 1, 14), new THREE.MeshStandardMaterial({{ color: 0x1e293b, roughness: 0.7 }}));
plat.position.set(0, -0.5, 4); stationGroup.add(plat);

// 3D Departing Train with Glowing Windows
const train = new THREE.Group();
stationGroup.add(train);
const bodyMat = new THREE.MeshStandardMaterial({{ color: 0x334155, metalness: 0.4, roughness: 0.4 }});
const winGlowMat = new THREE.MeshStandardMaterial({{ color: 0xfef08a, emissive: 0xfacc15, emissiveIntensity: 1.5 }});
for (let car = 0; car < 4; car++) {{
  const cx = car * 15 - 12;
  const carMesh = new THREE.Mesh(new THREE.BoxGeometry(13.8, 3.6, 3.2), bodyMat);
  carMesh.position.set(cx, 2.0, -4.5); train.add(carMesh);
  for (let w = 0; w < 4; w++) {{
    const wm = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.35), winGlowMat);
    wm.position.set(cx - 4.5 + w * 3.0, 2.35, -2.88);
    train.add(wm);
  }}
}}

// Station pillars
const pilMat = new THREE.MeshStandardMaterial({{ color: 0x475569, roughness: 0.6 }});
for (let i = -2; i <= 2; i++) {{
  const pil = new THREE.Mesh(new THREE.BoxGeometry(0.6, 8, 0.6), pilMat);
  pil.position.set(i * 8, 4, 0.5); stationGroup.add(pil);
}}

const rng4 = createRng(202604);
const RAIN = Array.from({{ length: 95 }}, () => ({{ x0: rng4() * 1920, y0: rng4() * 1080, sp: 820 + rng4() * 480, len: 28 + rng4() * 24 }}));

st.start((t, s) => {{
  const ctx = s.ctx, W = s.W, H = s.H;
  const cut1 = S[3] || 20.0, cut2 = S[6] || 42.0, cut3 = S[7] || 50.0;

  if (t < cut1) {{
    // Act 1: 3D Clockwork Rewind Portal (Quarter Orbit)
    clockGroup.visible = true; stationGroup.visible = false;
    scene.background = new THREE.Color(0x0284c7);
    scene.fog = new THREE.FogExp2(0x0369a1, 0.03);
    clockRings.forEach((r, i) => {{
      r.rotation.z = -t * (0.5 + i * 0.1) * (i % 2 === 0 ? 1 : -1);
      r.rotation.y = Math.sin(t * 0.5 + i) * 0.18;
    }});
    camera.position.set(Math.sin(t * 0.35) * 1.6, Math.cos(t * 0.28) * 0.7, 7.2);
    camera.lookAt(0, 0, -10);
    renderer.render(scene, camera);

    const isWeek1 = t > (S[1] || 5.0);
    st.drawChip("QUAY NGƯỢC 60 GIÂY · CHỈ 1 LẦN MỖI NGÀY", W * 0.50, H * 0.10, {{
      bg: "#FF6B2B", color: "#FFFFFF", size: 35, padX: 34, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    drawStoryCard(ctx, W * 0.23, H * 0.42, 430, 144, "↺ 60 GIÂY", isWeek1 ? "CỨU LY TRÀ SỮA · NÉ LỠ MIỆNG" : "NÚT BẤM TRÊN CỔ TAY", "#0EA5E9", 1, -0.04, 1);
    if (t > (S[2] || 14.0)) {{
      drawStoryCard(ctx, W * 0.77, H * 0.42, 420, 144, "0 SAI LẦM!", "HOÀN HẢO TUYỆT ĐỐI?", "#F59E0B", 1, 0.04, 1);
    }}
    drawMascot(ctx, W * 0.50, H * 0.79, 1.54, t, {{ mood: "smirk", raiseHand: isWeek1 ? 1 : 0, rimColor: "rgba(56, 189, 248, 0.4)" }});
  }} else if (t < cut2) {{
    // Act 2: 3D Rainy Train Station — shot-director Lonely Slow Pull-Out as train departs!
    clockGroup.visible = false; stationGroup.visible = true;
    scene.background = new THREE.Color(0x0f172a);
    scene.fog = new THREE.FogExp2(0x1e293b, 0.032);
    const p = clamp((t - cut1) / (cut2 - cut1), 0, 1);
    train.position.x = lerp(4, -38, Easing.easeInCubic(p));
    camera.position.set(lerp(1.5, -2.5, p), lerp(2.8, 4.4, p), lerp(6.5, 13.5, p));
    camera.lookAt(-2, 2.2, -4);
    renderer.render(scene, camera);

    // 2.5D foreground rain streaks
    ctx.strokeStyle = "rgba(186, 230, 253, 0.36)"; ctx.lineWidth = 2.5;
    for (const r of RAIN) {{
      const rx = ((r.x0 - t * 190) % W + W) % W, ry = ((r.y0 + t * r.sp) % H);
      ctx.beginPath(); ctx.moveTo(rx, ry); ctx.lineTo(rx - 10, ry + r.len); ctx.stroke();
    }}

    const isEmpty = t > (S[4] || (cut1 + 7.5));
    st.drawChip(isEmpty ? "NÚT BẤM TỐI ĐEN · 0/1 LƯỢT HÔM NAY" : "CHIỀU MƯA NHÀ GA · CÁNH CỬA ĐÓNG SẬP", W * 0.50, H * 0.11, {{
      bg: isEmpty ? "#334155" : "#DC2626", color: "#FFFFFF", size: 35, padX: 34, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
    }});
    drawStoryCard(ctx, W * 0.74, H * 0.36, 440, 144, isEmpty ? "ĐÃ HẾT LƯỢT!" : "CHUYẾN TÀU CUỐI", isEmpty ? "DÙNG MẤT HỒI SÁNG RỒI..." : "KHÔNG KỊP ÔM NGƯỜI THÂN", "#64748B", 1, 0.02, 1);
    drawMascot(ctx, W * 0.32, H * 0.79, 1.54, t, {{ mood: isEmpty ? "sad" : "shock", lookX: 0.4 }});
  }} else {{
    // Act 3: Golden Dawn 3D Horizon + Final Question
    clockGroup.visible = true; stationGroup.visible = false;
    const isFinalQ = t >= cut3;
    scene.background = new THREE.Color(0xfb923c);
    scene.fog = new THREE.FogExp2(0xfde68a, 0.032);
    clockRings.forEach((r, i) => {{ r.rotation.z = t * 0.12; }});
    camera.position.set(0, 1.0, 9.5); camera.lookAt(0, 0, -10);
    renderer.render(scene, camera);

    if (!isFinalQ) {{
      st.drawChip("SỐNG TRỌN VẸN TRONG TỪNG PHÚT HIỆN TẠI", W * 0.50, H * 0.14, {{
        bg: "#141B38", color: "#FDE047", size: 38, padX: 36, padY: 16, align: "center", family: '"Segoe UI", Inter, sans-serif'
      }});
      drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {{ mood: "warm", rimColor: "rgba(254, 240, 138, 0.48)" }});
    }} else {{
      const pop = Easing.easeOutBack(clamp((t - cut3) / 0.55, 0, 1));
      drawStoryCard(ctx, W * 0.50, H * 0.22, 820, 152, "BẠN SẼ GIỮ 60 GIÂY CHO AI?", "NẾU HÔM NAY CÓ 1 LẦN TUA NGƯỢC · NẾU LÀ BẠN", "#FF6B2B", pop, 0, 1);
      drawMascot(ctx, W * 0.50, H * 0.79, 1.56, t, {{ mood: "smirk", pointFront: clamp((t - cut3) / 0.6, 0, 1) }});
    }}
    if (t > DURATION - 0.8) {{
      ctx.fillStyle = `rgba(15, 23, 42, ${{clamp((t - (DURATION - 0.8)) / 0.8, 0, 1)}})`;
      ctx.fillRect(0, 0, W, H);
    }}
  }}
  drawFilmGrade(ctx, W, H, "rgba(15,23,42,0.28)");
  drawWarmFlash(ctx, W, H, t, cut1); drawWarmFlash(ctx, W, H, t, cut2);
}});
"""

TARGETS = [
    ("ep01-quay-lai-cap-3", "NẾU LÀ BẠN · Tập 1 (3D Cinema Upgrade): Quay Lại Thời Cấp III", ep1_js),
    ("ep02-chon-toc-do-moi-sang", "NẾU LÀ BẠN · Tập 2 (3D Cinema Upgrade): Chọn Tốc Độ Mỗi Sáng", ep2_js),
    ("ep03-thanh-pho-cam-ngu", "NẾU LÀ BẠN · Tập 3 (3D Cinema Upgrade): Thành Phố Cấm Ngủ", ep3_js),
    ("ep04-quay-nguoc-60-giay", "NẾU LÀ BẠN · Tập 4 (3D Cinema Upgrade): Quay Ngược 60 Giây", ep4_js),
]

for ep_id, title, js in TARGETS:
    path = os.path.join(STUDIO, "episodes", ep_id, "index.html")
    open(path, "w", encoding="utf-8").write(wrap_html(title, js))
    print(f"UPGRADED: {path}")

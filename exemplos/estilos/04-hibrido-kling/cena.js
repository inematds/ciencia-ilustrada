window.__timelines = window.__timelines || {};
// ── geometria medida nos clipes sem marca d'água (px do quadro 1920×1080) ──
// Terra: borda de cima 224, de baixo 849 no último quadro do clipe 2 → d = 625, centro (640, 537).
// Esfera do Kling no último quadro do clipe 2: borda direita 1385, cima 504, baixo 574 → d ≈ 70, centro (1350, 539):
// 11,2% (a conta pede 10,9%: o anel em código marca o tamanho exato).
const TERRA = { cx: 640, cy: 537, d: 625 };            // 12.742 km
const ESF   = { cx: 1350, cy: 539 };
const K = TERRA.d / 12742;                              // px por km
const D_AGUA = 1385 * K, D_DOCE = 273 * K;              // 67,9 px e 13,4 px: 10,9% e 2,1% da Terra
const ZOOM = 4.0, ALVO = { x: 760, y: 540 };            // câmera final: esfera ampliada à esquerda dos rótulos

const $ = (id) => document.getElementById(id);
const set = (id, a) => { const e = $(id); for (const k in a) e.setAttribute(k, a[k]); };
set('esfera-corpo', { cx: ESF.cx, cy: ESF.cy, r: D_AGUA / 2 });
set("esfera-aro", { cx: ESF.cx, cy: ESF.cy, r: D_AGUA / 2 });
set('esfera-halo',  { cx: ESF.cx, cy: ESF.cy, r: D_AGUA * 0.95 });
set('esfera-brilho',{ cx: ESF.cx - D_AGUA * 0.17, cy: ESF.cy - D_AGUA * 0.19, r: D_AGUA * 0.07 });
const DOCE = { cx: ESF.cx + D_AGUA * 0.14, cy: ESF.cy + D_AGUA * 0.12 };
set('doce-corpo', { cx: DOCE.cx, cy: DOCE.cy, r: D_DOCE / 2 });
set('doce-anel',  { cx: DOCE.cx, cy: DOCE.cy, r: D_DOCE * 0.95 });
// régua do diâmetro da Terra (abaixo do disco)
const yR = TERRA.cy + TERRA.d / 2 + 26;
set('regua-linha', { x1: TERRA.cx, y1: yR, x2: TERRA.cx, y2: yR });
set('regua-a', { cx: TERRA.cx - TERRA.d / 2, cy: yR }); set('regua-b', { cx: TERRA.cx + TERRA.d / 2, cy: yR });

// gotas que orbitam a esfera (determinísticas, sem Math.random)
const NS = 'http://www.w3.org/2000/svg', part = $('particulas');
let sem = 7; const rnd = () => (sem = (sem * 16807) % 2147483647) / 2147483647;
const gotas = [];
for (let i = 0; i < 42; i++) {
  const c = document.createElementNS(NS, 'circle');
  c.setAttribute('r', (0.5 + rnd() * 1.3).toFixed(2)); c.setAttribute('fill', i % 4 ? '#a5f3fc' : '#ffffff');
  c.setAttribute('opacity', 0); part.appendChild(c);
  gotas.push({ c, a: rnd() * Math.PI * 2, rr: D_AGUA * (0.75 + rnd() * 1.5), v: (0.2 + rnd() * 0.5) * (rnd() < .5 ? -1 : 1), f: rnd() * 6, inc: 0.35 + rnd() * 0.4 });
}

const tl = gsap.timeline({ paused: true });
const cam = (sc, px, py, ax = ALVO.x, ay = ALVO.y) => ({ scale: sc, x: ax - sc * px, y: ay - sc * py });

// ── câmera: nunca parada ──
tl.fromTo('#cam', { scale: 1.0, x: 0, y: 0 }, { ...cam(1.05, TERRA.cx, TERRA.cy, TERRA.cx, TERRA.cy), duration: 2.4, ease: 'none' }, 0);
tl.to('#cam', { ...cam(1.07, 990, 539, 960, 540), duration: 4.3, ease: 'sine.inOut' }, 2.4);
tl.to('#cam', { ...cam(ZOOM, ESF.cx, ESF.cy), duration: 1.2, ease: 'power2.inOut' }, 6.7);
tl.to('#cam', { ...cam(ZOOM * 1.1, ESF.cx, ESF.cy), duration: 2.6, ease: 'none' }, 7.9);
// profundidade: o fundo (fios e Terra) desfoca quando a câmera mergulha na esfera
tl.fromTo('#v2fim', { filter: 'blur(0px)' }, { filter: 'blur(5px)', duration: 1.2, ease: 'power2.inOut' }, 6.7);

// troca de clipe: dissolve (o clipe 2 começa no mesmo quadro da Terra)
tl.fromTo('#v2', { opacity: 0 }, { opacity: 1, duration: 0.6, ease: 'sine.inOut' }, 2.4);

// ── 1 · Terra ──
tl.to('#regua-terra', { opacity: 1, duration: 0.3 }, 0.5);
tl.to('#regua-linha', { attr: { x1: TERRA.cx - TERRA.d / 2, x2: TERRA.cx + TERRA.d / 2 }, duration: 0.9, ease: 'power2.out' }, 0.5);
tl.fromTo('#r-terra', { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.6, ease: 'power2.out' }, 0.7);
tl.to('#r-terra', { y: -10, duration: 1.9, ease: 'none' }, 1.3);
tl.to(['#r-terra', '#regua-terra'], { opacity: 0, duration: 0.4 }, 3.0);
tl.fromTo('#fonte', { opacity: 0 }, { opacity: 1, duration: 0.6 }, 0.8);

// ── 2 · a água sai (Kling) → esfera com tamanho exato (anel em código) ──
tl.fromTo('#r-agua', { opacity: 0, x: 30 }, { opacity: 1, x: 0, duration: 0.5, ease: 'power2.out' }, 5.0);
tl.to('#esfera', { opacity: 1, duration: 0.4, ease: 'sine.inOut' }, 6.65);   // só quando a esfera do Kling parou
tl.to('#r-agua', { opacity: 0, duration: 0.3 }, 6.8);
tl.fromTo('#r-agua2', { opacity: 0, x: 30 }, { opacity: 1, x: 0, duration: 0.5, ease: 'power2.out' }, 7.6);

// ── 3 · água doce: anel amarelo fecha sobre a bolinha ──
tl.to('#doce', { opacity: 1, duration: 0.4 }, 7.9);
tl.fromTo('#doce-anel', { attr: { r: D_DOCE * 4 } }, { attr: { r: D_DOCE * 0.95 }, duration: 0.7, ease: 'power3.out' }, 7.9);
tl.fromTo('#r-doce', { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.5, ease: 'power2.out' }, 8.1);
tl.to(['#r-agua2', '#r-doce', '#esfera', '#doce', '#particulas'], { opacity: 0, duration: 0.4 }, 10.1);

// ── 4 · fecho: a Terra volta, lenta e desfocada, atrás do convite ──
tl.fromTo('#v3', { opacity: 0, filter: 'blur(14px) brightness(.5)', scale: 1.14 }, { opacity: 1, filter: 'blur(9px) brightness(.45)', scale: 1.08, duration: 0.6, ease: 'sine.inOut' }, 10.1);
tl.to('#v3', { scale: 1.02, duration: 1.6, ease: 'none' }, 10.7);
tl.fromTo('#fecho', { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.5, ease: 'power2.out' }, 10.3);
tl.fromTo('#fecho h2', { scale: 1 }, { scale: 1.03, duration: 2.0, ease: 'none' }, 10.3);

// ── movimento secundário contínuo: ondas na esfera, halo respirando, gotas, grão ──
const onda = $('esfera-onda');
tl.to({ t: 0 }, { t: 1, duration: 12.3, ease: 'none', onUpdate() {
  const t = this.targets()[0].t * 12.3, R = D_AGUA / 2 * 0.97; let d = '';
  for (let i = 0; i <= 72; i++) {
    const a = i / 72 * Math.PI * 2, rr = R * (1 + 0.03 * Math.sin(a * 5 + t * 3.1) + 0.018 * Math.sin(a * 9 - t * 4.7));
    d += (i ? 'L' : 'M') + (ESF.cx + Math.cos(a) * rr).toFixed(2) + ' ' + (ESF.cy + Math.sin(a) * rr).toFixed(2);
  }
  onda.setAttribute('d', d + 'Z');
  $('esfera-halo').setAttribute('r', (D_AGUA * 0.95 * (1 + 0.05 * Math.sin(t * 2.3))).toFixed(2));
  $('doce-anel').style.strokeOpacity = (0.65 + 0.35 * Math.sin(t * 5)).toFixed(3);
  for (const g of gotas) {
    const a = g.a + g.v * t, liga = t < 6.7 ? 0 : Math.min(1, (t - 6.7) / 0.6);
    g.c.setAttribute('cx', (ESF.cx + Math.cos(a) * g.rr).toFixed(2));
    g.c.setAttribute('cy', (ESF.cy + Math.sin(a) * g.rr * g.inc).toFixed(2));
    const dx = Math.cos(a) * g.rr, longe = Math.max(0, Math.min(1, 1 - (dx - D_AGUA * 0.8) / (D_AGUA * 0.4)));  // some antes dos rótulos
    g.c.setAttribute('opacity', (liga * longe * (0.3 + 0.5 * Math.abs(Math.sin(t * 1.7 + g.f)))).toFixed(3));
  }
  $('turb').setAttribute('seed', String(Math.floor(t * 15) % 60 + 1));
} }, 0);

tl.set({}, {}, 12.3);
window.__timelines['main'] = tl;

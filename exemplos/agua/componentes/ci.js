/* ciencia-ilustrada — biblioteca de componentes para HyperFrames (GSAP).
   Tudo é função do tempo do timeline: nada de relógio, nada de Math.random sem semente.
   Uso na página:  <script src="componentes/lib/gsap.min.js"></script> <script src="js/tempos.js"></script>
                   <script src="componentes/ci.js"></script>
   Peças:
     CI.quando(spec)                 → segundos. spec: 3.2 · "bloco" · "frase" · "frase.fim" · "frase@palavra" · com "+0.4"/"-0.2"
     CI.mostrar(tl, alvo, de, ate)   → entra (sobe 14 px + aparece) e sai; sem quique
     CI.cena(tl, id, de, ate)        → dissolve de entrada/saída de uma cena (.cena)
     CI.legenda(tl, '#leg')          → monta a legenda (1–3 palavras) a partir de TEMPOS.legenda
     CI.camera(tl, alvo, passos)     → câmera de escala: SÓ afasta (zoom com âncora fixa, velocidade constante em log)
     CI.mascote(svgG, opcoes)        → desenha o Pipo dentro de um <g data-mascote>
     CI.expressao(tl, id, nome, t)   → troca a cara do Pipo no tempo t
     CI.piscar(tl, id, tempos)       → piscadas
     CI.estrelas(svgG, n, semente, w, h) → estrelas fixas, sutis, com semente
     CI.fluxo(tl, svgG, caminho, n, de, ate, opcoes) → gotas andando por um caminho (causa visível antes da consequência)
     CI.cor('--token')               → valor de uma cor do tokens.css (para tween de cor)
*/
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const T = window.TEMPOS || { blocos: {}, frases: {}, palavras: [], legenda: [], fim: 10 };

  // ── tempo ──
  const norm = s => String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9%]/g, '');
  function quando(spec) {
    if (typeof spec === 'number') return spec;
    const m = String(spec).trim().match(/^([^+\-]+?)([+\-][\d.]+)?$/);
    if (!m) throw new Error('CI.quando: tempo mal escrito: ' + spec);
    let base = m[1].trim(), off = m[2] ? parseFloat(m[2]) : 0, t;
    if (/^[\d.]+$/.test(base)) t = parseFloat(base);
    else if (base.includes('@')) {
      const [fid, w] = base.split('@');
      const p = T.palavras.find(x => x.frase === fid && norm(x.texto).startsWith(norm(w)));
      if (!p) throw new Error('CI.quando: palavra não encontrada: ' + base);
      t = p.inicio;
    } else {
      const fim = base.endsWith('.fim');
      const id = fim ? base.slice(0, -4) : base;
      const par = T.frases[id] || T.blocos[id];
      if (!par) throw new Error('CI.quando: frase ou bloco não existe: ' + id);
      t = fim ? par[1] : par[0];
    }
    return t + off;
  }

  // ── entrar e sair (causa antes da consequência: quem chama decide a ordem; aqui só o movimento) ──
  function mostrar(tl, alvo, de, ate, o = {}) {
    const a = quando(de), b = ate == null ? null : quando(ate);
    const dur = o.dur ?? 0.4, sobe = o.sobe ?? 14;
    if (a <= 0) tl.set(alvo, { opacity: 1, y: 0 }, 0);   // quadro 0 já completo (capa)
    else tl.fromTo(alvo, { opacity: 0, y: sobe }, { opacity: 1, y: 0, duration: dur, ease: 'power2.out', immediateRender: false }, a);
    if (b != null) tl.to(alvo, { opacity: 0, duration: o.saida ?? 0.3, ease: 'power1.in' }, b - (o.saida ?? 0.3));
    return [a, b];
  }

  function cena(tl, id, de, ate, o = {}) {
    const el = typeof id === 'string' ? document.getElementById(id) : id;
    const a = quando(de), b = ate == null ? null : quando(ate), d = o.dissolve ?? 0.5;
    if (a <= 0) tl.set(el, { opacity: 1 }, 0);
    else tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: d, ease: 'sine.inOut', immediateRender: false }, a - d / 2);
    if (b != null) tl.to(el, { opacity: 0, duration: d, ease: 'sine.inOut' }, b - d / 2);
  }

  // ── legenda presa à voz ──
  function legenda(tl, sel) {
    const box = document.querySelector(sel);
    T.legenda.forEach((g, i) => {
      const d = document.createElement('div');
      d.className = 'grupo';
      d.id = 'leg-' + i;
      const dest = (g.destaques || []).map(norm);
      d.innerHTML = g.texto.split(' ').map(w => dest.some(x => x && norm(w).startsWith(x.slice(0, Math.max(3, Math.min(x.length, norm(w).length))))) ? `<b>${w}</b>` : w).join(' ');
      box.appendChild(d);
      tl.set(d, { opacity: 1 }, g.de);
      tl.set(d, { opacity: 0 }, g.ate);
    });
  }

  // ── câmera de escala: só afasta ──
  // passos: [{de, ate, escala: [de, para], origem: [x, y]}]; origem = ponto do desenho que fica parado na tela (a âncora).
  // A escala anda em log (cada dobra leva o mesmo tempo): é assim que o olho lê uma mudança de escala.
  function camera(tl, alvo, passos, o = {}) {
    let ultima = Infinity;
    passos.forEach((p, i) => {
      const [s0, s1] = p.escala;
      if (!o.permitirAproximar && (s1 > s0 || s0 > ultima + 1e-9))
        throw new Error(`CI.camera: o passo ${i} aproxima (${s0} → ${s1}). A câmera de escala só afasta; para mostrar algo de perto, corte para outra cena.`);
      ultima = s1;
      const a = quando(p.de), b = quando(p.ate), r = s1 / s0;
      const suave = gsap.parseEase(p.ease || 'sine.inOut');
      const ease = Math.abs(r - 1) < 1e-9 ? suave : (q => (Math.pow(r, suave(q)) - 1) / (r - 1));
      const org = `${p.origem[0]} ${p.origem[1]}`;
      if (i === 0) tl.set(alvo, { scale: s0, svgOrigin: org }, 0);
      tl.fromTo(alvo, { scale: s0, svgOrigin: org }, { scale: s1, svgOrigin: org, duration: b - a, ease, immediateRender: false }, a);
    });
  }

  // ── números com semente ──
  function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  function el(tag, at, pai) { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (pai) pai.appendChild(e); return e; }

  function estrelas(g, n = 70, semente = 7, w = 1920, h = 1080) {
    const r = rng(semente);
    for (let i = 0; i < n; i++) el('circle', { cx: (r() * w).toFixed(1), cy: (r() * h).toFixed(1), r: (1.2 + r() * 2.2).toFixed(1), fill: 'var(--estrela)', opacity: (0.25 + r() * 0.45).toFixed(2) }, g);
  }

  // gotas que andam por um caminho SVG (path d). Cada gota sai num tempo diferente, todas chegam antes de 'ate'.
  function fluxo(tl, g, d, n, de, ate, o = {}) {
    const a = quando(de), b = quando(ate), r = rng(o.semente || 3);
    const guia = el('path', { d, fill: 'none', stroke: 'none' }, g);
    const L = guia.getTotalLength();
    for (let i = 0; i < n; i++) {
      const gota = el('circle', { r: o.raio || 9, fill: o.cor || 'var(--agua)', opacity: 0 }, g);
      const t0 = a + (b - a - 0.9) * (i / Math.max(1, n - 1)) * 0.85 + r() * 0.05, dur = 0.9;
      // posições pré-calculadas (nada medido na hora do tween)
      const pts = []; for (let k = 0; k <= 30; k++) { const q = guia.getPointAtLength(L * k / 30); pts.push([q.x, q.y]); }
      const xs = pts.map(q => q[0]), ys = pts.map(q => q[1]);
      tl.set(gota, { opacity: 0.95, attr: { cx: xs[0], cy: ys[0] } }, t0);
      tl.to(gota, { duration: dur, ease: 'none', keyframes: pts.slice(1).map(q => ({ attr: { cx: q[0], cy: q[1] }, ease: 'none' })) }, t0);
      tl.set(gota, { opacity: 0 }, t0 + dur);
    }
  }

  // ── mascote Pipo ──
  // Corpo arredondado verde-limão, barriga clara, antena com bolinha amarela. Poses: parado · apontando · segurando.
  // Expressões: neutro · feliz · surpreso · pensativo. Tudo desenhado num quadro de 300 × 380, pé em y = 370.
  const BOCAS = {
    neutro: '<path d="M128 214 Q150 226 172 214" fill="none" stroke="var(--pupila)" stroke-width="7" stroke-linecap="round"/>',
    feliz: '<path d="M120 206 Q150 246 180 206 Z" fill="var(--pupila)"/><path d="M134 226 Q150 236 166 226" fill="none" stroke="#E98B8B" stroke-width="7" stroke-linecap="round"/>',
    surpreso: '<ellipse cx="150" cy="220" rx="15" ry="19" fill="var(--pupila)"/>',
    pensativo: '<path d="M132 220 Q146 212 170 218" fill="none" stroke="var(--pupila)" stroke-width="7" stroke-linecap="round"/>'
  };
  const SOBRANCELHAS = {
    neutro: '<path d="M96 120 Q114 112 132 118 M168 118 Q186 112 204 120" fill="none" stroke="var(--pipo-2)" stroke-width="7" stroke-linecap="round"/>',
    feliz: '<path d="M96 116 Q114 104 132 114 M168 114 Q186 104 204 116" fill="none" stroke="var(--pipo-2)" stroke-width="7" stroke-linecap="round"/>',
    surpreso: '<path d="M96 104 Q114 92 132 102 M168 102 Q186 92 204 104" fill="none" stroke="var(--pipo-2)" stroke-width="7" stroke-linecap="round"/>',
    pensativo: '<path d="M96 112 Q114 112 132 120 M168 110 Q186 100 204 108" fill="none" stroke="var(--pipo-2)" stroke-width="7" stroke-linecap="round"/>'
  };
  const BRACOS = {
    parado: '<path d="M64 238 Q40 270 52 300" /><path d="M236 238 Q260 270 248 300" />',
    apontando: '<path d="M64 238 Q40 270 52 300" /><path d="M236 232 Q276 206 300 176" />',
    segurando: '<path d="M64 238 Q40 270 52 300" /><path d="M236 240 Q270 262 292 252" />'
  };
  function mascote(g, o = {}) {
    const id = o.id || g.id || 'pipo';
    const pose = o.pose || g.dataset.pose || 'parado';
    const cara = o.expressao || g.dataset.expressao || 'neutro';
    const vis = (k, atual) => `opacity="${k === atual ? 1 : 0}"`;
    g.innerHTML = `
      <g class="pipo-corpo">
        <ellipse cx="150" cy="372" rx="92" ry="10" fill="rgba(32,48,58,.14)"/>
        <path d="M150 34 L150 4" stroke="var(--pipo-2)" stroke-width="7" stroke-linecap="round"/>
        <circle cx="150" cy="4" r="15" fill="var(--acento)" stroke="var(--pipo-2)" stroke-width="5"/>
        <g fill="none" stroke="var(--pipo-2)" stroke-width="22" stroke-linecap="round">${Object.entries(BRACOS).map(([k, v]) => `<g id="${id}-braco-${k}" ${vis(k, pose)}>${v}</g>`).join('')}</g>
        <ellipse cx="110" cy="356" rx="34" ry="16" fill="var(--pipo-2)"/><ellipse cx="190" cy="356" rx="34" ry="16" fill="var(--pipo-2)"/>
        <path d="M150 34 C 240 34 262 120 262 210 C 262 300 216 352 150 352 C 84 352 38 300 38 210 C 38 120 60 34 150 34 Z" fill="var(--pipo)"/>
        <path d="M150 196 C 206 196 222 252 214 290 C 204 330 178 342 150 342 C 122 342 96 330 86 290 C 78 252 94 196 150 196 Z" fill="var(--pipo-barriga)"/>
        <circle cx="86" cy="196" r="15" fill="var(--bochecha)" opacity=".75"/><circle cx="214" cy="196" r="15" fill="var(--bochecha)" opacity=".75"/>
        <g id="${id}-olhos" style="transform-box: fill-box; transform-origin: center;">
          <ellipse cx="114" cy="158" rx="28" ry="32" fill="var(--olho)"/><ellipse cx="186" cy="158" rx="28" ry="32" fill="var(--olho)"/>
          <g id="${id}-pupilas"><circle cx="120" cy="164" r="14" fill="var(--pupila)"/><circle cx="192" cy="164" r="14" fill="var(--pupila)"/>
          <circle cx="125" cy="158" r="5" fill="#fff"/><circle cx="197" cy="158" r="5" fill="#fff"/></g>
        </g>
        ${Object.entries(SOBRANCELHAS).map(([k, v]) => `<g id="${id}-sob-${k}" ${vis(k, cara)}>${v}</g>`).join('')}
        ${Object.entries(BOCAS).map(([k, v]) => `<g id="${id}-boca-${k}" ${vis(k, cara)}>${v}</g>`).join('')}
      </g>`;
    g.dataset.expressao = cara; g.dataset.pose = pose;
  }
  function expressao(tl, id, nome, t) {
    const at = quando(t);
    for (const k of Object.keys(BOCAS)) {
      tl.set('#' + id + '-boca-' + k, { opacity: k === nome ? 1 : 0 }, at);
      tl.set('#' + id + '-sob-' + k, { opacity: k === nome ? 1 : 0 }, at);
    }
  }
  function pose(tl, id, nome, t) {
    const at = quando(t);
    for (const k of Object.keys(BRACOS)) tl.set('#' + id + '-braco-' + k, { opacity: k === nome ? 1 : 0 }, at);
  }
  function piscar(tl, id, tempos) {
    for (const t of tempos) {
      const at = quando(t);
      tl.to('#' + id + '-olhos', { scaleY: 0.1, duration: 0.07, ease: 'power1.in' }, at);
      tl.to('#' + id + '-olhos', { scaleY: 1, duration: 0.09, ease: 'power1.out' }, at + 0.07);
    }
  }
  function olhar(tl, id, dx, dy, t, dur = 0.35) {
    tl.to('#' + id + '-pupilas', { x: dx, y: dy, duration: dur, ease: 'power2.inOut' }, quando(t));
  }
  // cor de um token (ESTILO.md) para tweens de cor: CI.cor('--seco')
  function cor(token) { return getComputedStyle(document.documentElement).getPropertyValue(token).trim(); }
  function montarMascotes() { document.querySelectorAll('[data-mascote]').forEach(g => mascote(g, { id: g.id })); }

  window.CI = { T, cor, quando, mostrar, cena, legenda, camera, rng, estrelas, fluxo, mascote, montarMascotes, expressao, pose, piscar, olhar, norm };
})();

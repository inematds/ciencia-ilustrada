// Converte o contorno dos continentes (Natural Earth via world-atlas 2.0.2, domínio público) em anéis lon/lat
// e grava assets/terra-aneis.js (window.TERRA_ANEIS = [polígono=[anel=[lon,lat,...], buraco...], ...]).
// Uso: node prep/terra.mjs [~/projetos/biblioteca-mapas/world-atlas-2.0.2/land-50m.json]
import { readFileSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
const src = process.argv[2] || `${homedir()}/projetos/biblioteca-mapas/world-atlas-2.0.2/land-50m.json`;
const topo = JSON.parse(readFileSync(src, "utf8"));
const [sx, sy] = topo.transform.scale, [tx, ty] = topo.transform.translate;
const arcs = topo.arcs.map((a) => {
  let x = 0, y = 0;
  return a.map(([dx, dy]) => { x += dx; y += dy; return [x * sx + tx, y * sy + ty]; });
});
const arco = (i) => (i >= 0 ? arcs[i] : arcs[~i].slice().reverse());
const aneis = [];
for (const g of topo.objects.land.geometries) {
  const polys = g.type === "Polygon" ? [g.arcs] : g.arcs;
  for (const p of polys) {
    const poly = [];
    for (const ring of p) {
      const pts = [];
      for (const i of ring) { const a = arco(i); for (let k = pts.length ? 1 : 0; k < a.length; k++) pts.push(a[k]); }
      if (pts.length < 4) continue;
      poly.push(pts.flatMap(([x, y]) => [Math.round(x * 100) / 100, Math.round(y * 100) / 100]));
    }
    if (poly.length) aneis.push(poly);
  }
}
const out = new URL("../assets/terra-aneis.js", import.meta.url);
writeFileSync(out, "window.TERRA_ANEIS=" + JSON.stringify(aneis) + ";\n");
console.log(aneis.length, "anéis →", out.pathname);

/* Silent Right · Kerstdorp
 * Een klein 3D-dorp in MS-DOS-stijl (lage resolutie, pixeltexturen) waar je doorheen loopt.
 * Elk gebouw hoort bij een situatie (thuis, kerk, school, kantoor, ...). De ramen en lantaarns
 * kleuren groen, oranje of rood naar wat het script over het lied heeft uitgerekend.
 * Gebruikt three.js (MIT), dat de show zelf meelevert, zodat alles offline werkt.
 *
 * API:  const dorp = Kerstdorp.start(container, {onHotspot(id), minikaart: canvas})
 *       dorp.zetStatus({id: {kleur, naam, kort, emoji}}), dorp.zetSter(bool), dorp.ga(id)
 */
(function () {
  "use strict";
  const T = window.THREE;
  const KLEUREN = {groen: 0x39d98a, oranje: 0xffae3b, rood: 0xff4d5a, uit: 0x8899aa};
  const RES_H = 200;                   // interne resolutie, net als 320x200 in de DOS-tijd
  const OOG = 1.6, STRAAL = 0.35, WERELD = 44;

  /* ---------- kleine hulpjes ---------- */
  function rng(seed) { return () => (seed = (seed * 16807) % 2147483647) / 2147483647; }
  const r = rng(1224);
  function tex(w, h, teken, tegel) {
    const c = document.createElement("canvas"); c.width = w; c.height = h;
    const g = c.getContext("2d"); g.imageSmoothingEnabled = false; teken(g, w, h);
    const t = new T.CanvasTexture(c);
    t.magFilter = T.NearestFilter; t.minFilter = T.NearestFilter; t.generateMipmaps = false;
    t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.userData.tegel = tegel || 1;
    return t;
  }
  function ruis(g, w, h, kleuren, n) { for (let i = 0; i < n; i++) { g.fillStyle = kleuren[(r() * kleuren.length) | 0]; g.fillRect((r() * w) | 0, (r() * h) | 0, 1, 1); } }
  function px(g, x, y, w, h, k) { g.fillStyle = k; g.fillRect(x, y, w, h); }

  /* ---------- pixeltexturen ---------- */
  const TX = {
    sneeuw: tex(32, 32, (g, w, h) => { px(g, 0, 0, w, h, "#eef4fc"); ruis(g, w, h, ["#d7e4f3", "#ffffff", "#c7d8ec"], 140); }, 3),
    pad: tex(32, 32, (g) => { px(g, 0, 0, 32, 32, "#6f6a74"); for (let y = 0; y < 32; y += 8) for (let x = (y / 8 % 2) * 4; x < 32; x += 8) { px(g, x + 1, y + 1, 6, 6, ["#8b8590", "#7d7783", "#958f99"][(r() * 3) | 0]); } ruis(g, 32, 32, ["#ffffff", "#e8eef7"], 40); }, 2),
    baksteen: tex(32, 32, (g) => { px(g, 0, 0, 32, 32, "#d9d0c4"); for (let y = 0; y < 32; y += 8) for (let x = (y / 8 % 2) * 8 - 8; x < 32; x += 16) px(g, x + 1, y + 1, 14, 6, ["#a63c2f", "#b84a36", "#9a3429"][(r() * 3) | 0]); }, 1.6),
    steen: tex(32, 32, (g) => { px(g, 0, 0, 32, 32, "#8d8f99"); for (let y = 0; y < 32; y += 10) for (let x = (y / 10 % 2) * 6 - 6; x < 32; x += 12) px(g, x + 1, y + 1, 10, 8, ["#b4b6bf", "#a6a8b2", "#c1c3cb"][(r() * 3) | 0]); ruis(g, 32, 32, ["#7b7d86"], 30); }, 2),
    planken: tex(16, 16, (g) => { px(g, 0, 0, 16, 16, "#7a1f22"); for (let y = 0; y < 16; y += 4) { px(g, 0, y, 16, 3, ["#b8322f", "#a92c2a", "#c33a35"][(y / 4) % 3]); } ruis(g, 16, 16, ["#8f2426"], 10); }, 1.2),
    gips: tex(16, 16, (g) => { px(g, 0, 0, 16, 16, "#efe3c8"); ruis(g, 16, 16, ["#e2d4b4", "#f7eedb"], 30); }, 2),
    blauwgips: tex(16, 16, (g) => { px(g, 0, 0, 16, 16, "#4b77b8"); ruis(g, 16, 16, ["#3f69a6", "#5884c4"], 30); }, 2),
    dakpan: tex(16, 16, (g) => { px(g, 0, 0, 16, 16, "#5a2a22"); for (let y = 0; y < 16; y += 4) for (let x = (y / 4 % 2) * 2; x < 16; x += 4) px(g, x, y, 3, 3, "#7d3a2c"); px(g, 0, 0, 16, 5, "#f4f8ff"); ruis(g, 16, 6, ["#dfe8f4"], 8); }, 1),
    sneeuwdak: tex(16, 16, (g) => { px(g, 0, 0, 16, 16, "#f4f8ff"); ruis(g, 16, 16, ["#d6e2f1", "#c5d4e8"], 30); }, 1.5),
    hout: tex(16, 16, (g) => { px(g, 0, 0, 16, 16, "#8a5a36"); for (let y = 0; y < 16; y += 4) px(g, 0, y, 16, 1, "#6b4226"); ruis(g, 16, 16, ["#9a6a44"], 16); }, 1),
    vloer: tex(16, 16, (g) => { px(g, 0, 0, 16, 16, "#b07a4a"); for (let x = 0; x < 16; x += 4) px(g, x, 0, 1, 16, "#8a5a36"); ruis(g, 16, 16, ["#c08a5a"], 14); }, 1),
    glas: tex(16, 16, (g) => { px(g, 0, 0, 16, 16, "#253a5e"); px(g, 1, 1, 6, 6, "#3d6aa8"); px(g, 9, 1, 6, 6, "#3d6aa8"); px(g, 1, 9, 6, 6, "#33598f"); px(g, 9, 9, 6, 6, "#3d6aa8"); }, 1.5),
    raam: tex(8, 8, (g) => { px(g, 0, 0, 8, 8, "#5b3a22"); px(g, 1, 1, 6, 6, "#ffffff"); px(g, 1, 3, 6, 1, "#cfcfcf"); px(g, 4, 1, 1, 6, "#cfcfcf"); px(g, 2, 2, 1, 1, "#ffffff"); }),
    glasinlood: tex(12, 16, (g) => { px(g, 0, 0, 12, 16, "#222"); const k = ["#ffffff", "#d9d9d9", "#bdbdbd", "#efefef"]; for (let y = 1; y < 15; y += 3) for (let x = 1; x < 11; x += 3) px(g, x, y, 2, 2, k[(r() * 4) | 0]); px(g, 0, 0, 12, 1, "#222"); }),
    luifel: tex(16, 4, (g) => { for (let x = 0; x < 16; x += 4) { px(g, x, 0, 2, 4, "#c8323c"); px(g, x + 2, 0, 2, 4, "#f4f4f4"); } }, 1),
    kerstkaart: tex(32, 24, (g) => {
      px(g, 0, 0, 32, 24, "#fff7e6"); px(g, 0, 0, 32, 1, "#c8323c"); px(g, 0, 23, 32, 1, "#c8323c"); px(g, 0, 0, 1, 24, "#c8323c"); px(g, 31, 0, 1, 24, "#c8323c");
      px(g, 3, 3, 3, 2, "#1f7a4d"); px(g, 6, 4, 2, 2, "#1f7a4d"); px(g, 5, 5, 2, 2, "#c8323c");
      for (let y = 8; y < 21; y += 3) { let x = 4; while (x < 28) { const w = 2 + ((r() * 5) | 0); px(g, x, y, Math.min(w, 28 - x), 1, "#6b6b6b"); x += w + 1; } }
    }),
  };

  function lambert(t, kleur) { return new T.MeshLambertMaterial(t ? {map: t} : {color: kleur}); }
  const M = {
    sneeuw: lambert(TX.sneeuw), pad: lambert(TX.pad), baksteen: lambert(TX.baksteen), steen: lambert(TX.steen),
    planken: lambert(TX.planken), gips: lambert(TX.gips), blauwgips: lambert(TX.blauwgips), dakpan: lambert(TX.dakpan),
    sneeuwdak: lambert(TX.sneeuwdak), hout: lambert(TX.hout), vloer: lambert(TX.vloer), glas: lambert(TX.glas),
    luifel: lambert(TX.luifel), kaart: new T.MeshBasicMaterial({map: TX.kerstkaart}),
    donker: lambert(null, 0x2b2b33), wit: lambert(null, 0xf4f6fa), rood: lambert(null, 0xc8323c), groen: lambert(null, 0x1f7a4d),
    dennen: lambert(null, 0x1b6e45), dennen2: lambert(null, 0x145c3a), stam: lambert(null, 0x6b4226), goud: lambert(null, 0xf5c84c),
    huid: lambert(null, 0xf1c9a5), zwart: lambert(null, 0x1b1b22), grijs: lambert(null, 0x9aa3ad), bruin: lambert(null, 0x7a4b2a),
    oranje: lambert(null, 0xe07b2a), paars: lambert(null, 0x6a3d9a), blauw: lambert(null, 0x2c5aa0), creme: lambert(null, 0xefe3c8),
  };
  M.sneeuwdak.side = T.DoubleSide; M.dakpan.side = T.DoubleSide; M.planken.side = T.DoubleSide;
  const LICHT = {};
  ["#f5c84c", "#c8323c", "#7fd1ff", "#7dff9a", "#ff9ad5"].forEach(k => LICHT[k] = new T.MeshBasicMaterial({color: k}));
  const statusMat = {};      // per situatie een eigen materiaal, zodat één kleurwissel alle ramen raakt
  function smat(id, soort) {
    const sleutel = id + (soort || "");
    if (!statusMat[sleutel]) statusMat[sleutel] = new T.MeshBasicMaterial({color: KLEUREN.uit, map: soort === "lood" ? TX.glasinlood : soort === "vol" ? null : TX.raam});
    return statusMat[sleutel];
  }

  /* ---------- geometrie met UV's in meters, zodat pixels overal even groot zijn ---------- */
  function boxGeo(w, h, d, tegel) {
    const g = new T.BoxGeometry(w, h, d), uv = g.attributes.uv, maat = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
    for (let f = 0; f < 6; f++) for (let i = 0; i < 4; i++) { const k = f * 4 + i; uv.setXY(k, uv.getX(k) * maat[f][0] / tegel, uv.getY(k) * maat[f][1] / tegel); }
    return g;
  }
  const vaste = [];          // botsvlakken (AABB) voor de speler
  function blok(p, w, h, d, mat, x, y, z, opts) {
    const tegel = (mat.map && mat.map.userData.tegel) || 1;
    const m = new T.Mesh(boxGeo(w, h, d, tegel), mat); m.position.set(x, y + h / 2, z);
    if (opts && opts.ry) m.rotation.y = opts.ry;
    if (opts && opts.rx) m.rotation.x = opts.rx;
    if (opts && opts.rz) m.rotation.z = opts.rz;
    if (opts && opts.vast) m.userData.vast = true;
    p.add(m); return m;
  }
  function prisma(p, w, h, d, kapMat, dakMat, x, y, z) {
    const s = new T.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(0, h); s.lineTo(-w / 2, 0);
    const g = new T.ExtrudeGeometry(s, {depth: d, bevelEnabled: false}); g.translate(0, 0, -d / 2);
    const uv = g.attributes.uv, t = (dakMat.map && dakMat.map.userData.tegel) || 1;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / t, uv.getY(i) / t);
    const m = new T.Mesh(g, [kapMat, dakMat]); m.position.set(x, y, z); p.add(m); return m;
  }
  function vlak(p, w, h, mat, x, y, z, ry) {
    const m = new T.Mesh(new T.PlaneGeometry(w, h), mat); m.position.set(x, y, z); m.rotation.y = ry || 0; p.add(m); return m;
  }
  function raam(p, id, x, y, z, w, h, ry, dubbel, soort) {
    vlak(p, w, h, smat(id, soort), x, y, z, ry);
    if (dubbel) { const n = new T.Vector3(Math.sin(ry || 0), 0, Math.cos(ry || 0)).multiplyScalar(-dubbel); vlak(p, w, h, smat(id, soort), x + n.x, y, z + n.z, (ry || 0) + Math.PI); }
  }
  function lampjes(p, van, naar, n, y) {
    for (let i = 0; i <= n; i++) {
      const k = Object.keys(LICHT)[i % 5], t = i / n;
      const b = new T.Mesh(new T.BoxGeometry(.12, .12, .12), LICHT[k]);
      b.position.set(van.x + (naar.x - van.x) * t, y - Math.sin(t * Math.PI * 3) ** 2 * .12, van.z + (naar.z - van.z) * t); p.add(b);
    }
  }
  function bord(p, tekst, x, y, z, w, kleur, achter) {
    const breed = Math.max(48, tekst.length * 7 + 8);
    const t = tex(breed, 12, (g) => { px(g, 0, 0, breed, 12, achter || "#1b2a4a"); px(g, 0, 0, breed, 1, kleur || "#f5c84c"); px(g, 0, 11, breed, 1, kleur || "#f5c84c");
      g.fillStyle = kleur || "#f5c84c"; g.font = "bold 10px monospace"; g.textBaseline = "middle"; g.textAlign = "center"; g.fillText(tekst, breed / 2, 6.5); });
    return vlak(p, w, w * 12 / breed, new T.MeshBasicMaterial({map: t}), x, y, z);
  }

  /* ---------- natuur en versiering ---------- */
  function boom(p, x, z, s, verlicht) {
    const g = new T.Group(); g.position.set(x, 0, z); p.add(g);
    blok(g, .35 * s, .9 * s, .35 * s, M.stam, 0, 0, 0);
    [[1.6, 1.8, .6], [1.25, 1.5, 1.5], [.85, 1.2, 2.3]].forEach(([rad, h, y], i) => {
      const c = new T.Mesh(new T.ConeGeometry(rad * s, h * s, 6), i % 2 ? M.dennen2 : M.dennen); c.position.y = (y + h / 2) * s; g.add(c);
      const sn = new T.Mesh(new T.ConeGeometry(rad * s * .45, h * s * .3, 6), M.sneeuwdak); sn.position.y = (y + h * .86) * s; g.add(sn);
    });
    if (verlicht) for (let i = 0; i < 14; i++) {
      const a = i * 2.4, y = .8 + (i / 14) * 2.2, rad = (1.5 - (i / 14) * 1.1) * s;
      const b = new T.Mesh(new T.BoxGeometry(.13 * s, .13 * s, .13 * s), Object.values(LICHT)[i % 5]); b.position.set(Math.cos(a) * rad, y * s, Math.sin(a) * rad); g.add(b);
    }
    g.userData.vast = {w: .6 * s, d: .6 * s};
    return g;
  }
  function sneeuwpop(p, x, z, ry) {
    const g = new T.Group(); g.position.set(x, 0, z); g.rotation.y = ry || 0; p.add(g);
    [[.55, .5], [.4, 1.25], [.28, 1.8]].forEach(([s, y]) => { const b = new T.Mesh(new T.IcosahedronGeometry(s, 0), M.wit); b.position.y = y; g.add(b); });
    blok(g, .06, .06, .3, M.oranje, 0, 1.78, .38);
    blok(g, .5, .08, .5, M.zwart, 0, 2.02, 0); blok(g, .34, .34, .34, M.zwart, 0, 2.08, 0);
    blok(g, .62, .12, .12, M.rood, 0, 1.52, .1);
    g.userData.vast = {w: 1, d: 1};
  }
  function lantaarn(p, x, z) {
    blok(p, .12, 3, .12, M.zwart, x, 0, z);
    const kap = blok(p, .4, .45, .4, LICHT["#f5c84c"], x, 3, z); kap.userData.lamp = true;
    blok(p, .55, .1, .55, M.zwart, x, 3.45, z); blok(p, .5, .08, .5, M.sneeuwdak, x, 3.55, z);
    const krans = new T.Mesh(new T.TorusGeometry(.25, .07, 4, 8), M.groen); krans.position.set(x, 2.5, z + .08); p.add(krans);
    blok(p, .12, .12, .05, M.rood, x, 2.2, z + .1);
  }
  function cadeautjes(p, x, z, n) {
    const kl = [M.rood, M.blauw, M.goud, M.paars, M.groen];
    for (let i = 0; i < n; i++) { const s = .35 + r() * .35; blok(p, s, s * .8, s, kl[i % 5], x + (r() - .5) * 1.8, 0, z + (r() - .5) * 1.8, {ry: r() * 3}); }
  }

  /* ---------- gebouwen (voorkant = lokale +z) ---------- */
  const deuren = {};         // situatie -> wereldpositie voor de minikaart en "ga naar"
  const hotspots = [];       // {id, x, z, straal, binnen}
  function groep(x, z, ry) { const g = new T.Group(); g.position.set(x, 0, z); g.rotation.y = ry; return g; }
  function hot(g, id, lx, lz, straal, opts) {
    g.updateMatrixWorld(true); const v = new T.Vector3(lx, 0, lz).applyMatrix4(g.matrixWorld);
    hotspots.push(Object.assign({id, x: v.x, z: v.z, straal}, opts || {}));
    const n = new T.Vector3(0, 0, 1).transformDirection(g.matrixWorld);   // voorkant van het gebouw
    if (!deuren[id] || (opts && opts.deur)) deuren[id] = {x: v.x, z: v.z, nx: n.x, nz: n.z};
  }
  const reisdoel = {};       // optioneel: exacte plek + kijkrichting voor "ga naar" (bijv. binnen bij de laptop)
  function doel(g, id, lx, lz, kijkx, kijkz) {
    g.updateMatrixWorld(true); const v = new T.Vector3(lx, 0, lz).applyMatrix4(g.matrixWorld), k = new T.Vector3(kijkx, 0, kijkz).transformDirection(g.matrixWorld);
    reisdoel[id] = {x: v.x, z: v.z, yaw: Math.atan2(-k.x, -k.z)};
  }
  function statusLamp(g, id, x, z) {
    blok(g, .14, 2.2, .14, M.zwart, x, 0, z);
    blok(g, .5, .5, .5, smat(id, "vol"), x, 2.2, z);
    blok(g, .62, .1, .62, M.zwart, x, 2.7, z);
  }

  function huis(s) {                                   // woonhuis, je kunt naar binnen
    const g = groep(-19, 9, Math.PI / 2), W = 9, D = 7, H = 3.2, t = .25; s.add(g);
    blok(g, W, H, t, M.planken, 0, 0, -D / 2, {vast: 1});
    blok(g, t, H, D, M.planken, -W / 2, 0, 0, {vast: 1}); blok(g, t, H, D, M.planken, W / 2, 0, 0, {vast: 1});
    blok(g, (W - 1.6) / 2, H, t, M.planken, -(W + 1.6) / 4, 0, D / 2, {vast: 1}); blok(g, (W - 1.6) / 2, H, t, M.planken, (W + 1.6) / 4, 0, D / 2, {vast: 1});
    blok(g, 1.6, H - 2.3, t, M.planken, 0, 2.3, D / 2);
    blok(g, W - .1, .05, D - .1, M.vloer, 0, 0, 0);
    prisma(g, W + 1, 2.8, D + 1, M.planken, M.dakpan, 0, H, 0);
    blok(g, .9, 2.2, .9, M.baksteen, 2.6, H + .8, -1.2); blok(g, 1, .15, 1, M.sneeuwdak, 2.6, H + 3, -1.2);
    const deur = blok(g, .1, 2.2, 1.5, M.hout, -.75, 0, D / 2 + .6, {ry: 0}); deur.position.x = -.8; deur.position.z = D / 2 + .65; deur.rotation.y = .3;
    const krans = new T.Mesh(new T.TorusGeometry(.32, .1, 4, 8), M.groen); krans.position.set(0, 2.75, D / 2 + .15); g.add(krans);
    [-2.8, 2.8].forEach(x => raam(g, "thuis", x, 1.7, D / 2 + .14, 1.3, 1.1, 0, .28));
    [-1.5, 1.5].forEach(z => { raam(g, "thuis", -W / 2 - .14, 1.7, z, 1.1, 1, -Math.PI / 2, .28); raam(g, "thuis", W / 2 + .14, 1.7, z, 1.1, 1, Math.PI / 2, .28); });
    lampjes(g, {x: -W / 2 - .5, z: D / 2 + .55}, {x: W / 2 + .5, z: D / 2 + .55}, 22, H - .05);
    bord(g, "THUIS", 0, H + .9, D / 2 + .56, 1.8);
    // interieur: eettafel met laptop, kerstboom, bank, open haard
    blok(g, 2, .08, 1, M.hout, -2, .75, -1, {vast: 1}); [[-2.9, -1.4], [-1.1, -1.4], [-2.9, -.6], [-1.1, -.6]].forEach(([x, z]) => blok(g, .08, .75, .08, M.hout, x, 0, z));
    [[-2.5, -1.8], [-1.5, -1.8], [-2.5, -.2], [-1.5, -.2]].forEach(([x, z]) => { blok(g, .45, .45, .45, M.rood, x, 0, z); blok(g, .45, .5, .08, M.rood, x, .45, z + (z < -1 ? -.2 : .2)); });
    blok(g, .5, .03, .35, M.grijs, -2, .83, -1);
    const scherm = new T.Mesh(new T.PlaneGeometry(.5, .32), new T.MeshBasicMaterial({map: tex(16, 10, (c) => { px(c, 0, 0, 16, 10, "#10204a"); px(c, 1, 1, 14, 2, "#3b5bb0"); px(c, 6, 4, 1, 4, "#7fd1ff"); px(c, 7, 4, 3, 1, "#7fd1ff"); px(c, 9, 4, 1, 3, "#7fd1ff"); px(c, 4, 7, 3, 2, "#7fd1ff"); px(c, 8, 6, 3, 2, "#7fd1ff"); })}));
    scherm.position.set(-2, 1.0, -1.17); scherm.rotation.x = -.2; g.add(scherm);
    const ach = scherm.clone(); ach.material = M.grijs; ach.rotation.y = Math.PI; ach.position.z -= .01; g.add(ach);
    boom(g, 3.3, -2.3, .65, true); cadeautjes(g, 3.1, -1.6, 4);
    blok(g, 2.4, .5, .9, M.blauw, 2, 0, 2.6); blok(g, 2.4, .6, .25, M.blauw, 2, .5, 3);
    blok(g, 1.6, 1.4, .5, M.steen, 0, 0, -D / 2 + .4); blok(g, .9, .6, .2, LICHT["#f5c84c"], 0, .15, -D / 2 + .62); blok(g, .5, .35, .1, M.oranje, 0, .2, -D / 2 + .7);
    [-.5, 0, .5].forEach((x, i) => blok(g, .22, .35, .06, i % 2 ? M.groen : M.rood, x, 1.0, -D / 2 + .68));
    blok(g, 3, .02, 2, M.rood, 1, .06, 0);
    statusLamp(g, "thuis", 1.6, D / 2 + 1.2);
    hot(g, "thuis", 0, D / 2 + 1.6, 2.2, {deur: true}); hot(g, "thuis", 1.5, .5, 2.6, {binnen: true}); hot(g, "laptop", -2, -.6, 1.6, {binnen: true});
    deuren.laptop = deuren.thuis;
    doel(g, "laptop", -2, 1.1, 0, -1);
  }

  function kerk(s) {
    const g = groep(15, -21, -.35), W = 8, D = 14, H = 6; s.add(g);
    blok(g, W, H, D, M.steen, 0, 0, -1, {vast: 1});
    prisma(g, W + .8, 4.2, D + .4, M.steen, M.sneeuwdak, 0, H, -1);
    blok(g, 3.6, 12, 3.6, M.steen, 0, 0, D / 2 - .5, {vast: 1});
    const spits = new T.Mesh(new T.ConeGeometry(2.7, 7, 4), M.dakpan); spits.position.set(0, 15.5, D / 2 - .5); spits.rotation.y = Math.PI / 4; g.add(spits);
    blok(g, .2, 1.6, .2, M.goud, 0, 19, D / 2 - .5); blok(g, .9, .2, .2, M.goud, 0, 19.9, D / 2 - .5);
    [[-1.1, 9.5], [1.1, 9.5]].forEach(([x, y]) => blok(g, .7, 1.4, .1, M.zwart, x, y, D / 2 + 1.31));
    const klok = vlak(g, 1.6, 1.6, new T.MeshBasicMaterial({map: tex(16, 16, (c) => { c.fillStyle = "#f4f0e0"; c.beginPath(); c.arc(8, 8, 7.5, 0, 7); c.fill(); px(c, 7, 3, 2, 6, "#222"); px(c, 8, 7, 4, 2, "#222"); }), transparent: true}), 0, 7.5, D / 2 + 1.31);
    blok(g, 1.8, 2.4, .2, M.hout, 0, 0, D / 2 + 1.25); blok(g, 2.1, .15, .3, M.steen, 0, 2.4, D / 2 + 1.25);
    for (let i = 0; i < 4; i++) { const z = -6 + i * 3; raam(g, "kerk", -W / 2 - .02, 3, z, 1, 2.6, -Math.PI / 2, 0, "lood"); raam(g, "kerk", W / 2 + .02, 3, z, 1, 2.6, Math.PI / 2, 0, "lood"); }
    raam(g, "kerk", 0, 4.4, D / 2 + 1.31, 1, 1.6, 0, 0, "lood");
    bord(g, "KERK", 0, 2.9, D / 2 + 1.42, 1.6);
    statusLamp(g, "kerk", 2.4, D / 2 + 2.2);
    boom(g, -4.5, D / 2 + 2, 1.1, true); boom(g, 5, D / 2 + .5, .9);
    hot(g, "kerk", 0, D / 2 + 3, 3.2, {deur: true});
  }

  function school(s) {
    const g = groep(-22, -17, .25), W = 16, D = 8, H = 7; s.add(g);
    blok(g, W, H, D, M.baksteen, 0, 0, 0, {vast: 1});
    blok(g, W + .4, .4, D + .4, M.sneeuwdak, 0, H, 0);
    blok(g, 4, 2, 2, M.baksteen, 0, H, D / 2 - 1);                         // klokkentorentje
    const klok = vlak(g, 1.5, 1.5, new T.MeshBasicMaterial({map: tex(16, 16, (c) => { c.fillStyle = "#ffffff"; c.beginPath(); c.arc(8, 8, 7.5, 0, 7); c.fill(); for (let i = 0; i < 12; i++) px(c, 8 + Math.round(Math.cos(i / 12 * 6.28) * 6) - .5, 8 + Math.round(Math.sin(i / 12 * 6.28) * 6) - .5, 1, 1, "#333"); px(c, 7, 3, 2, 6, "#222"); px(c, 8, 8, 4, 1, "#222"); }), transparent: true}), 0, H + 1, D / 2 + .02);
    for (let rij = 0; rij < 2; rij++) for (let i = 0; i < 6; i++) { const x = -6.5 + i * 2.6; if (rij === 0 && Math.abs(x) < 1.5) continue; raam(g, "school", x, 1.8 + rij * 3, D / 2 + .02, 1.6, 1.4, 0, 0); }
    blok(g, 3.2, .3, 1.8, M.sneeuwdak, 0, 3, D / 2 + .9); [-1.4, 1.4].forEach(x => blok(g, .2, 3, .2, M.wit, x, 0, D / 2 + 1.7));
    blok(g, 1.6, 2.4, .1, M.blauw, 0, 0, D / 2 + .05);
    bord(g, "SCHOOL", 0, 3.65, D / 2 + 1.85, 2.8);
    blok(g, .12, 8, .12, M.grijs, W / 2 + 1.5, 0, D / 2 + 2);
    const vlag = vlak(g, 1.6, 1, new T.MeshBasicMaterial({map: tex(6, 4, (c) => { px(c, 0, 0, 6, 4, "#f4f4f4"); px(c, 0, 0, 6, 1, "#c8323c"); px(c, 0, 3, 6, 1, "#2c5aa0"); px(c, 2, 1, 2, 2, "#f5c84c"); }), side: T.DoubleSide}), W / 2 + 2.32, 7.4, D / 2 + 2);
    for (let i = 0; i < 5; i++) { blok(g, .05, .7, .9, M.grijs, -W / 2 + 1 + i * .6, 0, D / 2 + 2.5); }
    sneeuwpop(g, -5, D / 2 + 4, .4);
    statusLamp(g, "school", -2.5, D / 2 + 2.3);
    hot(g, "school", 0, D / 2 + 3, 3.2, {deur: true});
  }

  function kantoor(s) {
    const g = groep(24, 5, -Math.PI / 2 + .1), W = 11, D = 9, H = 11; s.add(g);
    blok(g, W, H, D, M.glas, 0, 0, 0, {vast: 1});
    for (let v = 0; v < 3; v++) for (let i = 0; i < 4; i++) raam(g, "kantoor", -3.9 + i * 2.6, 1.8 + v * 3.4, D / 2 + .02, 2.2, 1.6, 0, 0);
    blok(g, W + .3, .3, D + .3, M.sneeuwdak, 0, H, 0);
    bord(g, "KANTOOR B.V.", 0, H + 1, 0, 6).position.z = D / 2 - .5;
    blok(g, .15, 1, .15, M.zwart, -2.5, H, D / 2 - .5); blok(g, .15, 1, .15, M.zwart, 2.5, H, D / 2 - .5);
    blok(g, 2.4, 2.5, .3, M.donker, 0, 0, D / 2 + .1);
    blok(g, 3.4, .25, 1.6, M.zwart, 0, 2.6, D / 2 + .8);
    lampjes(g, {x: -W / 2, z: D / 2 + .1}, {x: W / 2, z: D / 2 + .1}, 30, 3.4);
    boom(g, -3.6, D / 2 + 1.6, .8, true); boom(g, 3.6, D / 2 + 1.6, .8, true);
    statusLamp(g, "kantoor", 1.9, D / 2 + 1.8);
    hot(g, "kantoor", 0, D / 2 + 2.6, 2.8, {deur: true});
    // statief met camera voor de bedrijfsvideo
    const cx = -5.4, cz = D / 2 + 4;
    [[-.3, -.2], [.3, -.2], [0, .35]].forEach(([dx, dz]) => blok(g, .06, 1.5, .06, M.zwart, cx + dx * .5, 0, cz + dz * .5, {rx: dz * .4, rz: -dx * .4}));
    blok(g, .5, .35, .3, M.zwart, cx, 1.45, cz); blok(g, .2, .2, .25, M.grijs, cx, 1.52, cz + .25);
    blok(g, .12, .12, .05, smat("video", "vol"), cx + .15, 1.85, cz);
    const ring = new T.Mesh(new T.TorusGeometry(.4, .06, 4, 10), LICHT["#f5c84c"]); ring.position.set(cx - 1, 1.8, cz + .2); g.add(ring); blok(g, .05, 1.8, .05, M.zwart, cx - 1, 0, cz + .2);
    bord(g, "OPNAME", cx, 2.4, cz, 1.4, "#ff4d5a", "#200");
    statusLamp(g, "video", cx + .9, cz - .4);
    hot(g, "video", cx, cz + 1.2, 2, {deur: true});
  }

  function winkel(s) {
    const g = groep(7, 25, Math.PI + .2), W = 8, D = 7, H = 4.6; s.add(g);
    blok(g, W, H, D, M.blauwgips, 0, 0, 0, {vast: 1});
    prisma(g, W + .6, 1.8, D + .6, M.blauwgips, M.sneeuwdak, 0, H, 0);
    raam(g, "winkel", -1.9, 1.5, D / 2 + .02, 3.2, 1.9, 0, 0);
    raam(g, "winkel", 2.6, 1.5, D / 2 + .02, 1.6, 1.9, 0, 0);
    [-3.2, -2.4, -1.6, -.8].forEach((x, i) => blok(g, .4, .4, .4, [M.rood, M.goud, M.groen, M.paars][i], x, .5, D / 2 + .3));
    blok(g, 1.2, 2.4, .1, M.hout, 1, 0, D / 2 + .05);
    blok(g, W + .3, .12, 1.8, M.luifel, 0, 3.15, D / 2 + .8, {rx: .35});
    bord(g, "WINKEL", 0, 4, D / 2 + .05, 2.6, "#ffffff", "#c8323c");
    statusLamp(g, "winkel", 3.6, D / 2 + 1.8);
    cadeautjes(g, -2.2, D / 2 + 2.2, 3);
    hot(g, "winkel", 0, D / 2 + 2.6, 2.8, {deur: true});
  }

  function kraam(s, x, z, ry, kleur) {
    const g = groep(x, z, ry); s.add(g);
    blok(g, 2.6, 1, 1.4, M.hout, 0, 0, 0, {vast: 1});
    [[-1.2, -.6], [1.2, -.6], [-1.2, .6], [1.2, .6]].forEach(([a, b]) => blok(g, .1, 2.4, .1, M.hout, a, 0, b));
    prisma(g, 3, 1, 1.9, M.hout, kleur, 0, 2.4, 0);
    lampjes(g, {x: -1.3, z: .75}, {x: 1.3, z: .75}, 10, 2.35);
    for (let i = 0; i < 4; i++) blok(g, .3, .3, .3, [M.rood, M.goud, M.groen, M.wit][i], -.9 + i * .6, 1, .2);
    raam(g, "winkel", 0, 1.9, .79, 1.6, .35, 0, 0, "vol");
  }

  function concert(s) {
    const g = groep(-1, -31, .05), W = 14, D = 10, H = 8; s.add(g);
    blok(g, W, H, D, M.gips, 0, 0, -1, {vast: 1});
    blok(g, W + .8, .6, D + .8, M.creme, 0, H, -1);
    blok(g, W, .6, 3.2, M.gips, 0, 0, D / 2 + 1.1); blok(g, W - 1, .3, 3, M.gips, 0, .6, D / 2 + 1.1);
    [-5.2, -1.8, 1.8, 5.2].forEach(x => { const zuil = new T.Mesh(new T.CylinderGeometry(.45, .5, 6.4, 8), M.creme); zuil.position.set(x, .9 + 3.2, D / 2 + 1.9); g.add(zuil); });
    blok(g, W, .8, 3.4, M.creme, 0, 7.2, D / 2 + 1.2);
    prisma(g, W + .4, 2.4, 3.6, M.creme, M.sneeuwdak, 0, 8, D / 2 + 1.2);
    blok(g, 2.4, 3.2, .2, M.rood, 0, .9, D / 2 - .05);
    for (let i = 0; i < 3; i++) raam(g, "concert", -4.5 + i * 4.5, 5.2, D / 2 + .02, 1.8, 1.4, 0, 0);
    const markies = bord(g, "KERSTCONCERT", 0, 6.5, D / 2 + 2.95, 6, "#f5c84c", "#5a0a14");
    for (let i = 0; i < 12; i++) { blok(g, .16, .16, .16, smat("concert", "vol"), -2.9 + i * .53, 6.95, D / 2 + 2.95); blok(g, .16, .16, .16, smat("concert", "vol"), -2.9 + i * .53, 5.95, D / 2 + 2.95); }
    statusLamp(g, "concert", -6.3, D / 2 + 4);
    boom(g, 6.8, D / 2 + 3.5, 1, true);
    hot(g, "concert", 0, D / 2 + 4.6, 3.2, {deur: true});
  }

  function drukkerij(s) {
    const g = groep(-14, 27, Math.PI - .3), W = 7, D = 6, H = 5; s.add(g);
    blok(g, W, H, D, M.baksteen, 0, 0, 0, {vast: 1});
    prisma(g, W + .6, 2, D + .6, M.baksteen, M.sneeuwdak, 0, H, 0);
    blok(g, 1.2, 2.3, .1, M.groen, -2, 0, D / 2 + .05);
    raam(g, "kaart", -2, 3.6, D / 2 + .02, 1.2, 1, 0, 0);
    vlak(g, 3.6, 2.7, M.kaart, 1.2, 2.2, D / 2 + .03);
    raam(g, "kaart", 1.2, .55, D / 2 + .03, 3.6, .3, 0, 0, "vol");
    bord(g, "DRUKKERIJ", 0, 4.6, D / 2 + .05, 3.4);
    blok(g, .6, 1.2, .5, M.rood, 3.3, 0, D / 2 + 1.2, {vast: 1}); blok(g, .45, .08, .05, M.zwart, 3.3, 1, D / 2 + 1.46);
    statusLamp(g, "kaart", -3.5, D / 2 + 1.5);
    hot(g, "kaart", -.5, D / 2 + 2.4, 2.8, {deur: true});
  }

  function platenzaak(s) {                             // voor de opname (WNR), met bakken vol vinyl
    const g = groep(25, 21, Math.atan2(-25, -21)), W = 7.5, D = 6, H = 4.2; s.add(g);
    blok(g, W, H, D, M.blauwgips, 0, 0, 0, {vast: 1});
    blok(g, W + .6, .35, D + .6, M.zwart, 0, H, 0); blok(g, W + .4, .25, D + .4, M.sneeuwdak, 0, H + .35, 0);
    raam(g, "platen", -1.5, 1.6, D / 2 + .02, 3.6, 1.8, 0, 0);                     // grote etalage in statuskleur
    blok(g, 1.2, 2.3, .1, M.hout, 2.4, 0, D / 2 + .05);
    // etalage: hoesjes in vrolijke kleuren
    [M.rood, M.goud, M.groen, M.paars, M.blauw].forEach((m, i) => blok(g, .55, .55, .04, m, -3 + i * .75, 1.05, D / 2 + .08, {rz: (i % 2 ? .08 : -.06)}));
    // reuzenplaat op het dak: zwart vinyl met rood label
    const plaat = new T.Group(); plaat.position.set(0, H + 2.1, .2); g.add(plaat);
    const vinyl = new T.Mesh(new T.CylinderGeometry(1.7, 1.7, .12, 24), M.zwart); vinyl.rotation.x = Math.PI / 2; plaat.add(vinyl);
    const etiket = new T.Mesh(new T.CylinderGeometry(.6, .6, .14, 16), M.rood); etiket.rotation.x = Math.PI / 2; plaat.add(etiket);
    const gat = new T.Mesh(new T.CylinderGeometry(.08, .08, .16, 8), M.goud); gat.rotation.x = Math.PI / 2; plaat.add(gat);
    blok(g, .15, 1, .15, M.zwart, 0, H + .3, .2);
    scene_plaat.push(plaat);
    bord(g, "PLATENZAAK", 0, 3.5, D / 2 + .05, 3.6, "#ffffff", "#5a1a6e");
    // platenbakken voor de deur
    [[-2.6, D / 2 + 1.2], [-.9, D / 2 + 1.4]].forEach(([x, z]) => {
      blok(g, 1.3, .7, .8, M.hout, x, 0, z, {vast: 1});
      [M.rood, M.blauw, M.goud, M.groen, M.paars, M.oranje].forEach((m, i) => blok(g, 1.1, .5, .03, m, x, .55, z - .3 + i * .11, {rx: -.25}));
    });
    lampjes(g, {x: -W / 2 - .3, z: D / 2 + .3}, {x: W / 2 + .3, z: D / 2 + .3}, 18, H - .1);
    statusLamp(g, "platen", 3.8, D / 2 + 1.4);
    boom(g, -4.6, D / 2 + .6, .8, true);
    hot(g, "platen", -.5, D / 2 + 2.6, 2.8, {deur: true});
  }
  const scene_plaat = [];

  /* ---------- poppetjes: wandelaars, elfjes en de kerstman ---------- */
  const lopers = [];
  function poppetje(s, soort, route, snelheid, fase) {
    const g = new T.Group(), k = {
      mens: {jas: [M.blauw, M.paars, M.oranje, M.groen, M.rood][(r() * 5) | 0], muts: [M.rood, M.goud, M.wit, M.blauw][(r() * 4) | 0], s: 1},
      elf: {jas: M.groen, muts: M.rood, s: .62},
      kerstman: {jas: M.rood, muts: M.rood, s: 1.12},
    }[soort], sc = k.s;
    const benen = [-.13, .13].map(x => { const b = blok(g, .2 * sc, .8 * sc, .22 * sc, soort === "mens" ? M.donker : soort === "elf" ? M.rood : M.zwart, x * sc, 0, 0); b.geometry.translate(0, -.4 * sc, 0); b.position.y = .8 * sc; return b; });
    const romp = blok(g, (soort === "kerstman" ? .78 : .55) * sc, .72 * sc, (soort === "kerstman" ? .6 : .34) * sc, k.jas, 0, .8 * sc, 0);
    if (soort === "kerstman") { blok(g, .8 * sc, .1 * sc, .62 * sc, M.zwart, 0, 1.0 * sc, 0); blok(g, .45 * sc, .55 * sc, .45 * sc, M.bruin, 0, 1.0 * sc, -.45 * sc); }
    if (soort === "mens") blok(g, .58 * sc, .12 * sc, .38 * sc, [M.rood, M.wit, M.goud][(r() * 3) | 0], 0, 1.4 * sc, 0);
    const armen = [-1, 1].map(z => { const a = blok(g, .14 * sc, .6 * sc, .16 * sc, k.jas, z * .36 * sc, 0, 0); a.geometry.translate(0, -.3 * sc, 0); a.position.y = 1.48 * sc; return a; });
    blok(g, .4 * sc, .4 * sc, .4 * sc, M.huid, 0, 1.52 * sc, 0);
    if (soort === "kerstman") blok(g, .42 * sc, .28 * sc, .12 * sc, M.wit, 0, 1.45 * sc, .2 * sc);
    if (soort === "elf") { blok(g, .12, .14, .06, M.huid, -.15 * sc - .04, 1.62 * sc, 0); blok(g, .12, .14, .06, M.huid, .15 * sc + .04, 1.62 * sc, 0); }
    const hoed = new T.Mesh(new T.ConeGeometry(.26 * sc, (soort === "mens" ? .35 : .6) * sc, 5), k.muts); hoed.position.y = (1.92 + (soort === "mens" ? 0 : .1)) * sc; hoed.rotation.z = soort === "mens" ? 0 : .25; g.add(hoed);
    const bol = new T.Mesh(new T.IcosahedronGeometry(.09 * sc, 0), M.wit); bol.position.set(soort === "mens" ? 0 : .09 * sc, (soort === "mens" ? 2.12 : 2.3) * sc, 0); g.add(bol);
    s.add(g);
    lopers.push({g, benen, armen, route, i: 1, snelheid, fase: fase || 0, soort, pos: new T.Vector2(route[0][0], route[0][1])});
  }
  function beweegLopers(dt, tijd) {
    for (const l of lopers) {
      const doel = l.route[l.i], dx = doel[0] - l.pos.x, dz = doel[1] - l.pos.y, d = Math.hypot(dx, dz);
      if (d < .2) { l.i = (l.i + 1) % l.route.length; continue; }
      const st = Math.min(d, l.snelheid * dt); l.pos.x += dx / d * st; l.pos.y += dz / d * st;
      l.g.position.set(l.pos.x, 0, l.pos.y); l.g.rotation.y = Math.atan2(dx, dz);
      const swing = Math.sin(tijd * l.snelheid * 4 + l.fase) * .6;
      l.benen[0].rotation.x = swing; l.benen[1].rotation.x = -swing; l.armen[0].rotation.x = -swing; l.armen[1].rotation.x = swing;
      l.g.position.y = l.soort === "elf" ? Math.abs(Math.sin(tijd * 6 + l.fase)) * .25 : Math.abs(swing) * .05;
    }
  }

  /* ---------- het dorp in elkaar zetten ---------- */
  function bouw(s) {
    const grond = new T.Mesh(new T.PlaneGeometry(140, 140), M.sneeuw); grond.rotation.x = -Math.PI / 2;
    const uv = grond.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 140 / 3, uv.getY(i) * 140 / 3); s.add(grond);
    // plein
    const plein = new T.Mesh(new T.CircleGeometry(9, 10), M.pad); plein.rotation.x = -Math.PI / 2; plein.position.y = .02;
    const puv = plein.geometry.attributes.uv; for (let i = 0; i < puv.count; i++) puv.setXY(i, puv.getX(i) * 9, puv.getY(i) * 9); s.add(plein);
    huis(s); kerk(s); school(s); kantoor(s); winkel(s); concert(s); drukkerij(s); platenzaak(s);
    kraam(s, 7, 8.5, -.6, M.rood); kraam(s, 10.5, 12.5, -1.1, M.groen); kraam(s, 4, 13, .15, M.luifel);
    hotspots.push({id: "winkel", x: 7.6, z: 12, straal: 2.6});
    // straatjes van het plein naar de deuren, met een knik erin
    const knik = {thuis: [-11, 4], kerk: [9, -10], school: [-10, -8], kantoor: [16, 1], winkel: [3, 16], concert: [-4, -16], kaart: [-6, 16], video: [16, 8], platen: [13, 13]};
    Object.entries(knik).forEach(([id, k]) => { const d = deuren[id]; if (!d) return; pad(s, [[0, 0], k, [d.x, d.z]]); });
    // grote kerstboom op het plein
    const grote = boom(s, 0, 0, 3.4, true);
    const ster = new T.Mesh(new T.OctahedronGeometry(.9, 0), new T.MeshBasicMaterial({color: 0x666655})); ster.position.y = 13.1; grote.add(ster); s.userData.ster = ster;
    cadeautjes(s, 1.6, 1.8, 6); vaste.push(aabb(0, 0, 2.6, 2.6));
    // slee met rendier naast het plein
    const slee = groep(-5.5, 6.5, .9); s.add(slee);
    blok(slee, 1.5, .7, 2.4, M.rood, 0, .25, 0, {vast: 1}); blok(slee, 1.5, .8, .3, M.rood, 0, .25, -1.1); [-.6, .6].forEach(x => blok(slee, .08, .08, 2.8, M.goud, x, .1, .1));
    blok(slee, .9, .6, .9, M.bruin, 0, .95, -.6);
    const rd = groep(0, 0, 0); slee.add(rd); rd.position.z = 2.6;
    blok(rd, .6, .6, 1.3, M.bruin, 0, .8, 0, {vast: 1}); [[-.2, -.45], [.2, -.45], [-.2, .45], [.2, .45]].forEach(([x, z]) => blok(rd, .14, .8, .14, M.bruin, x, 0, z));
    blok(rd, .35, .5, .35, M.bruin, 0, 1.35, .65); blok(rd, .12, .12, .12, M.rood, 0, 1.55, .88); [-.18, .18].forEach(x => { blok(rd, .05, .45, .05, M.stam, x, 1.85, .6); blok(rd, .25, .05, .05, M.stam, x * 1.6, 2.1, .6); });
    // versiering
    [[-7, -5], [6, -6], [-12, 13], [17, -4], [-16, -6], [12, 18], [-3, 20], [20, 14], [-8, -24], [6, -28]].forEach(([x, z]) => lantaarn(s, x, z));
    [[-9, 9, .6], [11, -3, -.5], [-27, 15, 1.2], [18, 24, -.8], [27, -14, 2]].forEach(([x, z, a]) => sneeuwpop(s, x, z, a));
    cadeautjes(s, -3, -2.5, 3);
    verzamelVaste(s);
    // bomen verspreid, niet op wegen of gebouwen
    const bomen = []; let poging = 0;
    while (bomen.length < 46 && poging++ < 2000) {
      const x = (r() - .5) * 88, z = (r() - .5) * 88;
      if (Math.hypot(x, z) < 11 || vaste.some(b => x > b.minX - 2.5 && x < b.maxX + 2.5 && z > b.minZ - 2.5 && z < b.maxZ + 2.5) || padAfstand(x, z) < 2.6 || hotspots.some(h => Math.hypot(h.x - x, h.z - z) < 4)) continue;
      const b = boom(s, x, z, .8 + r() * .9, r() < .25); bomen.push(b); vaste.push(aabb(x, z, .6, .6));
    }
    // rand met dennen
    for (let i = 0; i < 64; i++) { const a = i / 64 * Math.PI * 2, rr = 50 + r() * 5; boom(s, Math.cos(a) * rr, Math.sin(a) * rr, 1.4 + r(), false).userData.vast = null; }
    // poppetjes
    const rondje = (cx, cz, rr, n, start) => Array.from({length: n}, (_, i) => { const a = start + i / n * Math.PI * 2; return [cx + Math.cos(a) * rr, cz + Math.sin(a) * rr]; });
    for (let i = 0; i < 4; i++) poppetje(s, "elf", rondje(0, 0, 6.5 + (i % 2), 10, i * 1.6).concat(i % 2 ? [] : []), 1.6 + i * .2, i);
    poppetje(s, "kerstman", [[3, 6], [7, 11], [5, 16], [0, 9], [-6, 4], [-12, 7], [-14, 9], [-8, 2], [-2, -6], [8, -8], [6, 2]], 1.1, 0);
    const deurlijst = Object.values(deuren);
    for (let i = 0; i < 6; i++) { const a = deurlijst[i % deurlijst.length], b = deurlijst[(i + 3) % deurlijst.length]; poppetje(s, "mens", [[a.x, a.z], [knik_om(a)[0], knik_om(a)[1]], [0, 0], [b.x * .9, b.z * .9], [3 * (i - 3), -2 * i]], 1.3 + r() * .5, i); }
  }
  function verzamelVaste(s) {          // botsvlakken van alles wat vast is
    s.updateMatrixWorld(true);
    s.traverse(o => {
      if (o.userData.geteld) return;
      if (o.userData.vast === true && o.isMesh) { const b = new T.Box3().setFromObject(o); vaste.push({minX: b.min.x, maxX: b.max.x, minZ: b.min.z, maxZ: b.max.z}); o.userData.geteld = true; }
      else if (o.userData.vast && o.isGroup && o !== s) { const p = new T.Vector3(); o.getWorldPosition(p); vaste.push(aabb(p.x, p.z, o.userData.vast.w, o.userData.vast.d)); o.userData.geteld = true; }
    });
  }
  function knik_om(d) { return [d.x * .5 + 3, d.z * .5 - 2]; }
  function aabb(x, z, w, d) { return {minX: x - w / 2, maxX: x + w / 2, minZ: z - d / 2, maxZ: z + d / 2}; }
  const paden = [];
  function pad(s, punten) {
    for (let i = 0; i < punten.length - 1; i++) {
      const [x1, z1] = punten[i], [x2, z2] = punten[i + 1], len = Math.hypot(x2 - x1, z2 - z1);
      const m = new T.Mesh(boxGeo(2.6, .03, len, 2), M.pad); m.position.set((x1 + x2) / 2, .015, (z1 + z2) / 2); m.rotation.y = Math.atan2(x2 - x1, z2 - z1); s.add(m);
      const rond = new T.Mesh(new T.CircleGeometry(1.3, 8), M.pad); rond.rotation.x = -Math.PI / 2; rond.position.set(x2, .018, z2); s.add(rond);
      paden.push([x1, z1, x2, z2]);
    }
  }
  function padAfstand(x, z) {
    let best = 1e9;
    for (const [x1, z1, x2, z2] of paden) { const dx = x2 - x1, dz = z2 - z1, t = Math.max(0, Math.min(1, ((x - x1) * dx + (z - z1) * dz) / (dx * dx + dz * dz))); best = Math.min(best, Math.hypot(x - x1 - t * dx, z - z1 - t * dz)); }
    return best;
  }

  /* ---------- naambordjes boven de plekken ---------- */
  const labels = {};
  function label(s, id, x, z) {
    const c = document.createElement("canvas"); c.width = 96; c.height = 28;
    const t = new T.CanvasTexture(c); t.magFilter = T.NearestFilter; t.minFilter = T.NearestFilter; t.colorSpace = T.SRGBColorSpace;
    const sp = new T.Sprite(new T.SpriteMaterial({map: t, depthTest: true, transparent: true})); sp.scale.set(3.6, 1.05, 1); sp.position.set(x, 4.6, z); s.add(sp);
    labels[id] = labels[id] || []; labels[id].push({sp, c, t});
  }
  function tekenLabel(l, info) {
    const g = l.c.getContext("2d"), kl = "#" + KLEUREN[info.kleur || "uit"].toString(16).padStart(6, "0");
    g.clearRect(0, 0, 96, 28); g.fillStyle = "#0000a8"; g.fillRect(0, 0, 96, 28); g.fillStyle = kl; g.fillRect(0, 0, 96, 2); g.fillRect(0, 26, 96, 2); g.fillRect(0, 0, 2, 28); g.fillRect(94, 0, 2, 28);
    g.font = "12px sans-serif"; g.textBaseline = "middle"; g.fillText(info.emoji || "", 4, 10);
    g.fillStyle = "#ffffff"; g.font = "bold 8px monospace"; g.fillText((info.label || info.naam || "").slice(0, 13).toUpperCase(), 20, 10);
    g.fillStyle = kl; g.fillText((info.kort || "").slice(0, 17).toUpperCase(), 4, 21);
    l.t.needsUpdate = true;
  }

  /* ---------- starten ---------- */
  function start(container, opts) {
    opts = opts || {};
    const canvas = document.createElement("canvas"); canvas.className = "dorpcanvas"; container.prepend(canvas);
    let renderer;
    try { renderer = new T.WebGLRenderer({canvas, antialias: false, powerPreference: "low-power"}); } catch (e) { canvas.remove(); return null; }
    renderer.setPixelRatio(1);
    const scene = new T.Scene(); scene.background = new T.Color(0x1a2b55); scene.fog = new T.Fog(0x1a2b55, 18, 62);
    scene.add(new T.HemisphereLight(0xbfd4ff, 0xffffff, 2.2));
    const maan = new T.DirectionalLight(0xdde8ff, 1.2); maan.position.set(-20, 30, 15); scene.add(maan);
    const camera = new T.PerspectiveCamera(70, 1.6, .1, 120);
    bouw(scene);
    hotspots.forEach(h => { if (h.binnen) return; if (!labels[h.id] || h.id === "winkel") label(scene, h.id, h.x, h.z); });
    // sneeuwvlokjes als pixels
    const N = 700, pos = new Float32Array(N * 3); for (let i = 0; i < N; i++) { pos[i * 3] = (r() - .5) * 60; pos[i * 3 + 1] = r() * 18; pos[i * 3 + 2] = (r() - .5) * 60; }
    const sg = new T.BufferGeometry(); sg.setAttribute("position", new T.BufferAttribute(pos, 3));
    const sneeuw = new T.Points(sg, new T.PointsMaterial({color: 0xffffff, size: 1.5, sizeAttenuation: false})); scene.add(sneeuw);

    const speler = {x: 0, z: 17, yaw: 0, pitch: -.04};
    const toetsen = {}; let huidige = null, laatste = performance.now(), zichtbaar = true, tijd = 0;
    function maat() {
      const w = container.clientWidth, h = container.clientHeight || 1, rh = RES_H, rw = Math.round(rh * w / h);
      renderer.setSize(rw, rh, false); camera.aspect = rw / rh; camera.updateProjectionMatrix();
    }
    maat(); new ResizeObserver(maat).observe(container);
    new IntersectionObserver(e => zichtbaar = e[0].isIntersecting).observe(container);

    function botst(x, z) {
      if (Math.abs(x) > WERELD || Math.abs(z) > WERELD) return true;
      return vaste.some(b => x > b.minX - STRAAL && x < b.maxX + STRAAL && z > b.minZ - STRAAL && z < b.maxZ + STRAAL);
    }
    function stap(dt) {
      const draai = (toetsen.links ? 1 : 0) - (toetsen.rechts ? 1 : 0), loop = (toetsen.vooruit ? 1 : 0) - (toetsen.achteruit ? 1 : 0);
      const opzij = (toetsen.straks_rechts ? 1 : 0) - (toetsen.straks_links ? 1 : 0);
      speler.yaw += draai * 2 * dt;
      const v = (toetsen.ren ? 7 : 4) * dt, fx = -Math.sin(speler.yaw), fz = -Math.cos(speler.yaw);
      let dx = fx * loop * v + -fz * opzij * v * .8, dz = fz * loop * v + fx * opzij * v * .8;
      if (!botst(speler.x + dx, speler.z)) speler.x += dx;
      if (!botst(speler.x, speler.z + dz)) speler.z += dz;
      camera.position.set(speler.x, OOG + (loop ? Math.abs(Math.sin(tijd * 9)) * .05 : 0), speler.z);
      camera.rotation.set(speler.pitch, speler.yaw, 0, "YXZ");
      // dichtstbijzijnde plek
      let best = null, bd = 1e9;
      for (const h of hotspots) { const d = Math.hypot(h.x - speler.x, h.z - speler.z); if (d < h.straal && d < bd) { bd = d; best = h.id; } }
      if (best !== huidige) { huidige = best; if (best && opts.onHotspot) opts.onHotspot(best); }
      for (const id in labels) for (const l of labels[id]) l.sp.visible = Math.hypot(l.sp.position.x - speler.x, l.sp.position.z - speler.z) < 30;
    }
    function lus(nu) {
      const dt = Math.min(.05, (nu - laatste) / 1000); laatste = nu;
      if (zichtbaar) {
        tijd += dt; stap(dt); beweegLopers(dt, tijd); scene_plaat.forEach(p => p.rotation.z -= dt * 1.4);
        const p = sneeuw.geometry.attributes.position;
        for (let i = 0; i < N; i++) { let y = p.getY(i) - dt * 1.6; if (y < 0) y += 18; p.setY(i, y); }
        p.needsUpdate = true; sneeuw.position.set(Math.round(speler.x / 30) * 30, 0, Math.round(speler.z / 30) * 30);
        renderer.render(scene, camera); tekenKaart();
      }
      requestAnimationFrame(lus);
    }
    requestAnimationFrame(lus);

    /* bediening */
    const TOETS = {ArrowUp: "vooruit", KeyW: "vooruit", ArrowDown: "achteruit", KeyS: "achteruit", ArrowLeft: "links", KeyA: "links", ArrowRight: "rechts", KeyD: "rechts", KeyQ: "straks_links", KeyE: "straks_rechts", ShiftLeft: "ren", ShiftRight: "ren"};
    container.addEventListener("keydown", e => { const k = TOETS[e.code]; if (k) { toetsen[k] = true; e.preventDefault(); } if (e.code === "KeyM" && opts.wisselKaart) opts.wisselKaart(); });
    container.addEventListener("keyup", e => { const k = TOETS[e.code]; if (k) toetsen[k] = false; });
    container.addEventListener("blur", () => { for (const k in toetsen) toetsen[k] = false; });
    container.querySelectorAll("[data-k]").forEach(b => {
      const k = b.dataset.k;
      b.addEventListener("pointerdown", e => { e.stopPropagation(); e.preventDefault(); b.setPointerCapture(e.pointerId); toetsen[k] = true; });
      ["pointerup", "pointercancel", "lostpointercapture"].forEach(t => b.addEventListener(t, () => toetsen[k] = false));
    });
    let sleep = null;
    canvas.addEventListener("pointerdown", e => { sleep = {x: e.clientX, y: e.clientY}; canvas.setPointerCapture(e.pointerId); container.focus(); });
    canvas.addEventListener("pointermove", e => { if (!sleep) return; speler.yaw -= (e.clientX - sleep.x) * .006; speler.pitch = Math.max(-.6, Math.min(.5, speler.pitch - (e.clientY - sleep.y) * .004)); sleep = {x: e.clientX, y: e.clientY}; });
    ["pointerup", "pointercancel"].forEach(t => canvas.addEventListener(t, () => sleep = null));

    /* minikaart */
    const kaart = opts.minikaart, kg = kaart && kaart.getContext("2d"); let kaartStatus = {};
    const naarKaart = (x, z) => [(x + 46) / 92 * kaart.width, (z + 46) / 92 * kaart.height];
    function tekenKaart() {
      if (!kg) return;
      const W = kaart.width, H = kaart.height; kg.imageSmoothingEnabled = false;
      kg.fillStyle = "#0000a8"; kg.fillRect(0, 0, W, H); kg.fillStyle = "#eef4fc"; kg.fillRect(2, 2, W - 4, H - 4);
      kg.strokeStyle = "#8b8590"; kg.lineWidth = 3; for (const [x1, z1, x2, z2] of paden) { kg.beginPath(); kg.moveTo(...naarKaart(x1, z1)); kg.lineTo(...naarKaart(x2, z2)); kg.stroke(); }
      kg.fillStyle = "#1b6e45"; for (const b of vaste) { if (b.maxX - b.minX < 1.5) { const [x, y] = naarKaart((b.minX + b.maxX) / 2, (b.minZ + b.maxZ) / 2); kg.fillRect(x - 1, y - 1, 2, 2); } }
      kg.fillStyle = "#555"; for (const b of vaste) { if (b.maxX - b.minX >= 1.5) { const [x1, y1] = naarKaart(b.minX, b.minZ), [x2, y2] = naarKaart(b.maxX, b.maxZ); kg.fillRect(x1, y1, x2 - x1, y2 - y1); } }
      for (const id in deuren) { const [x, y] = naarKaart(deuren[id].x, deuren[id].z); kg.fillStyle = "#" + KLEUREN[(kaartStatus[id] || {}).kleur || "uit"].toString(16).padStart(6, "0"); kg.fillRect(x - 3, y - 3, 6, 6); kg.fillStyle = "#000"; kg.fillRect(x - 3, y - 3, 6, 1); }
      for (const l of lopers) { const [x, y] = naarKaart(l.pos.x, l.pos.y); kg.fillStyle = l.soort === "kerstman" ? "#c8323c" : l.soort === "elf" ? "#1f7a4d" : "#2c5aa0"; kg.fillRect(x - 1, y - 1, 2, 2); }
      const [px_, py_] = naarKaart(speler.x, speler.z); kg.save(); kg.translate(px_, py_); kg.rotate(-speler.yaw);
      kg.fillStyle = "#f5c84c"; kg.strokeStyle = "#000"; kg.lineWidth = 1; kg.beginPath(); kg.moveTo(0, -6); kg.lineTo(4, 4); kg.lineTo(-4, 4); kg.closePath(); kg.fill(); kg.stroke(); kg.restore();
    }
    if (kaart) kaart.addEventListener("click", e => {
      const b = kaart.getBoundingClientRect(), x = (e.clientX - b.left) / b.width * 92 - 46, z = (e.clientY - b.top) / b.height * 92 - 46;
      let best = null, bd = 9; for (const id in deuren) { const d = Math.hypot(deuren[id].x - x, deuren[id].z - z); if (d < bd) { bd = d; best = id; } }
      if (best) ga(best);
    });
    function ga(id) {
      const d = deuren[id]; if (!d) return;
      const r = reisdoel[id];
      if (r) { speler.x = r.x; speler.z = r.z; speler.yaw = r.yaw; speler.pitch = -.15; }
      else {                                                         // een paar meter voor het gebouw, met je gezicht naar de deur
        let afst = 4; while (afst > 0 && botst(d.x + d.nx * afst, d.z + d.nz * afst)) afst -= .5;
        speler.x = d.x + d.nx * afst; speler.z = d.z + d.nz * afst; speler.yaw = Math.atan2(d.nx, d.nz); speler.pitch = .12;
      }
      huidige = id; if (opts.onHotspot) opts.onHotspot(id); container.focus();
    }
    return {
      zetStatus(map) {
        kaartStatus = map;
        for (const id in map) {
          const kl = KLEUREN[map[id].kleur] || KLEUREN.uit;
          for (const k in statusMat) if (k === id || k === id + "vol" || k === id + "lood") statusMat[k].color.setHex(kl);
          (labels[id] || []).forEach(l => tekenLabel(l, map[id]));
        }
      },
      zetSter(aan) { const s = scene.userData.ster; if (s) s.material.color.setHex(aan ? 0xffd04a : 0x666655); },
      ga,
    };
  }
  window.Kerstdorp = {start};
})();

#!/usr/bin/env node
/*
 * bouw_verslag.js: zet verslag.json om naar een opgemaakt Word-document van maximaal vijf pagina's.
 *
 * Gebruik:
 *   node bouw_verslag.js verslag.json Jaarverslag-2026-Naam.docx [--max 5]
 *   node bouw_verslag.js verslag.json --check        (alleen controleren, niets schrijven)
 *
 * Het schema van verslag.json staat in references/verslag-schema.md.
 * De huisstijl staat in references/huisstijl.md en is hieronder vastgelegd in het object S.
 * Alle opmaak zit hier; de inhoud komt uit de JSON.
 *
 * Na het bouwen telt het script de pagina's (via LibreOffice, als dat er is).
 * Afsluitcode 0 = in orde, 1 = fout in de invoer, 2 = het verslag is langer dan het maximum.
 */
"use strict";
const fs = require("fs");
const os = require("os");
const path = require("path");
const { execSync, execFileSync } = require("child_process");
const { pathToFileURL } = require("url");

function laadDocx() {
  const kandidaten = ["docx", path.join(process.cwd(), "node_modules", "docx")];
  try { kandidaten.push(path.join(execSync("npm root -g", { stdio: ["ignore", "pipe", "ignore"] }).toString().trim(), "docx")); } catch (e) { /* geen npm */ }
  for (const k of kandidaten) { try { return require(k); } catch (e) { /* volgende */ } }
  console.error("De npm-module 'docx' is niet gevonden. Voer eerst uit: npm install docx");
  process.exit(1);
}
const D = laadDocx();
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
  BorderStyle, AlignmentType, HeadingLevel, LevelFormat, Footer, PageNumber, TabStopType,
  Tab, TableLayoutType, LineRuleType,
} = D;
const AUTO = LineRuleType.AUTO;

// ---------- huisstijl ----------
const S = {
  inkt: "1B2A41",        // nachtblauw: titelvlak, koppen, lijnen
  accent: "B5482A",      // terracotta: nummers, labels, accentlijnen (spaarzaam)
  accentLicht: "E58D6F", // accent op het nachtblauwe vlak
  zand: "F6F2EA",        // resultaatkader
  tekst: "22262B",       // lopende tekst
  grijs: "5B6470",       // secundaire tekst
  lijn: "D8D3C8",        // haarlijnen
  markeer: "FFF1C2",     // achter [AANVULLEN], [CHECK] en [KEUZE]
  opDonker: "C9D1DC",    // secundaire tekst op nachtblauw
  kop: "Georgia",        // koppen
  basis: "Calibri",      // lopende tekst, labels, tabellen
  cijfer: "Calibri Light", // grote cijfers
};

// Richtwaarden in woorden. Het echte maximum is het aantal pagina's; dit helpt om daar te komen.
const BUDGET = { inleiding: 150, hoogtepunten: 4, hoogtepunt: 30, themaInleiding: 40, onderwerp: 90, resultaat: 30, verder: 25, vooruitblik: 100, opening: 150, perPagina: 265, markeringen: 5 };

// ---------- invoer ----------
const args = process.argv.slice(2);
const flags = {};
const pos = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === "--check") flags.check = true;
  else if (args[i] === "--max") flags.max = parseInt(args[++i], 10);
  else pos.push(args[i]);
}
if (!pos[0]) { console.error("Gebruik: node bouw_verslag.js verslag.json uit.docx [--max 5] [--check]"); process.exit(1); }
let R;
try { R = JSON.parse(fs.readFileSync(pos[0], "utf8")); }
catch (e) { console.error("verslag.json is geen geldige JSON: " + e.message); process.exit(1); }

const lijst = (v) => (v == null || v === "" ? [] : [].concat(v));
const meta = R.meta || {};
const THEMAS = R.themas || R.categorieen || [];
const INLEIDING = lijst(R.inleiding || R.samenvatting);
const HOOGTEPUNTEN = R.hoogtepunten || [];
const VOORUIT = R.vooruitblik == null ? null : (typeof R.vooruitblik === "string" || Array.isArray(R.vooruitblik) ? { tekst: R.vooruitblik } : R.vooruitblik);
const MAX = flags.max || meta.max_paginas || 5;
const onderwerpenVan = (t) => t.onderwerpen || [];
const verderVan = (t) => t.verder || t.overig || [];
const tekstVan = (x) => lijst(x.tekst || x.context || x.omschrijving);

const fouten = [];
const meldingen = [];
if (!meta.jaar) fouten.push("meta.jaar ontbreekt");
if (!meta.naam) fouten.push("meta.naam ontbreekt");
if (!Array.isArray(THEMAS) || !THEMAS.length) fouten.push("themas ontbreekt of is leeg");
(Array.isArray(THEMAS) ? THEMAS : []).forEach((t, i) => {
  if (!t.naam) fouten.push(`thema ${i + 1}: naam ontbreekt`);
  if (!onderwerpenVan(t).length && !verderVan(t).length) fouten.push(`thema "${t.naam || i + 1}": geen onderwerpen`);
  onderwerpenVan(t).concat(verderVan(t)).forEach((o) => { if (!o.titel) fouten.push(`thema "${t.naam || i + 1}": een onderwerp zonder titel`); });
});
if (fouten.length) { console.error("Fouten in verslag.json:\n- " + fouten.join("\n- ")); process.exit(1); }

if (!INLEIDING.length) meldingen.push("inleiding ontbreekt: de openingspagina begint met 'Het jaar in het kort'");
const BEKEND = ["meta", "inleiding", "samenvatting", "hoogtepunten", "themas", "categorieen", "vooruitblik"];
Object.keys(R).filter((k) => !BEKEND.includes(k)).forEach((k) => meldingen.push(`het onderdeel '${k}' hoort niet in het jaarverslag en is overgeslagen`));
const alles = JSON.stringify(R);
if (alles.includes("\u2014")) meldingen.push("de tekst bevat em dashes; vervang ze door een komma, dubbele punt of nieuwe zin");
if (/\b(in|uit) de gesprekken\b|gesprekken (teruggezien|gevoerd)|gespreksgeschiedenis|chatgeschiedenis/i.test(alles)) {
  meldingen.push("de tekst verwijst naar de bron (gesprekken). Het verslag gaat alleen over het werk zelf; haal die verwijzing weg");
}

// ---------- omvang ----------
const tel = (t) => lijst(t).join(" ").replace(/\*\*/g, "").split(/\s+/).filter(Boolean).length;
const omvang = [];
let totaal = tel(INLEIDING) + HOOGTEPUNTEN.reduce((a, h) => a + tel(h.titel) + tel(h.tekst), 0);
omvang.push(["Opening", totaal]);
if (tel(INLEIDING) > BUDGET.inleiding) meldingen.push(`inleiding: ${tel(INLEIDING)} woorden (richtwaarde ${BUDGET.inleiding})`);
if (HOOGTEPUNTEN.length > BUDGET.hoogtepunten) meldingen.push(`${HOOGTEPUNTEN.length} hoogtepunten (richtwaarde ${BUDGET.hoogtepunten}): de openingspagina loopt dan over`);
HOOGTEPUNTEN.forEach((h) => { if (tel(h.tekst) > BUDGET.hoogtepunt) meldingen.push(`hoogtepunt "${h.titel}": ${tel(h.tekst)} woorden (richtwaarde ${BUDGET.hoogtepunt})`); });
THEMAS.forEach((t) => {
  let n = tel(t.naam) + tel(t.inleiding);
  if (tel(t.inleiding) > BUDGET.themaInleiding) meldingen.push(`inleiding van "${t.naam}": ${tel(t.inleiding)} woorden (richtwaarde ${BUDGET.themaInleiding})`);
  onderwerpenVan(t).forEach((o) => {
    const w = tel(tekstVan(o)), r = tel(o.resultaat);
    n += tel(o.titel) + tel([o.periode, o.rol, o.voor].filter(Boolean)) + w + r;
    if (w > BUDGET.onderwerp) meldingen.push(`"${o.titel}": ${w} woorden (richtwaarde ${BUDGET.onderwerp})`);
    if (r > BUDGET.resultaat) meldingen.push(`resultaat van "${o.titel}": ${r} woorden (richtwaarde ${BUDGET.resultaat})`);
  });
  verderVan(t).forEach((o) => {
    const w = tel(tekstVan(o));
    n += tel(o.titel) + tel(o.periode) + w;
    if (w > BUDGET.verder) meldingen.push(`"${o.titel}" onder Verder: ${w} woorden (richtwaarde ${BUDGET.verder})`);
  });
  omvang.push([t.naam, n]);
  totaal += n;
});
if (VOORUIT) {
  const n = tel(VOORUIT.tekst) + tel(VOORUIT.punten);
  if (n > BUDGET.vooruitblik) meldingen.push(`vooruitblik: ${n} woorden (richtwaarde ${BUDGET.vooruitblik})`);
  omvang.push(["Vooruitblik", n]);
  totaal += n;
}
const aantalOnderwerpen = THEMAS.reduce((a, t) => a + onderwerpenVan(t).length, 0);
const aantalVerder = THEMAS.reduce((a, t) => a + verderVan(t).length, 0);

const L = Object.assign({
  verslag: "Jaarverslag",
  inKort: "Het jaar in het kort",
  hoogtepunten: "Hoogtepunten",
  resultaat: "Resultaat",
  verder: "Verder",
  vooruitblik: "Vooruitblik",
}, meta.labels || {});

// ---------- maten ----------
const PAGINA = { breedte: 11906, hoogte: 16838, marge: 1417 };
const W = PAGINA.breedte - 2 * PAGINA.marge; // 9072
const PT = (pt) => Math.round(pt * 2);

const geen = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const geenRanden = { top: geen, bottom: geen, left: geen, right: geen };
const tabelZonderRanden = { top: geen, bottom: geen, left: geen, right: geen, insideHorizontal: geen, insideVertical: geen };
const vul = (kleur) => ({ type: ShadingType.CLEAR, fill: kleur, color: "auto" });
const rand = (size, kleur) => ({ style: BorderStyle.SINGLE, size, color: kleur });
const MARKER = /(\*\*[^*]+\*\*|\[(?:AANVULLEN|KEUZE|CHECK)[^\]]*\])/g;
const IS_MARKER = /^\[(AANVULLEN|KEUZE|CHECK)/;

// ---------- document ----------
// maak(1, 0) is het echte document. De andere waarden dienen alleen voor de proefmeting:
// F rekt de regelafstand iets op en reserve (in twips) zet een lege strook achteraan. Past die
// proefversie niet meer binnen het maximum, dan is de laatste pagina te vol om op te vertrouwen.
function maak(F, reserve = 0) {
  const ln = (v) => Math.round(v * F);
  const open = [];
  let plek = "";
  let nr = 0;

  function runs(tekst, basis = {}) {
    const uit = [];
    String(tekst == null ? "" : tekst).split(MARKER).forEach((deel) => {
      if (!deel) return;
      if (deel.startsWith("**") && deel.endsWith("**")) uit.push(new TextRun(Object.assign({}, basis, { text: deel.slice(2, -2), bold: true })));
      else if (IS_MARKER.test(deel)) {
        open.push({ plek, tekst: deel });
        uit.push(new TextRun(Object.assign({}, basis, { text: deel, italics: true, color: S.tekst, shading: vul(S.markeer) })));
      } else uit.push(new TextRun(Object.assign({}, basis, { text: deel })));
    });
    return uit;
  }
  const p = (tekst, opt = {}) => {
    const { run = {}, ...rest } = opt;
    return new Paragraph(Object.assign({ children: runs(tekst, run) }, rest));
  };
  const leeg = (na = 120) => new Paragraph({ spacing: { after: na, line: 240, lineRule: AUTO }, children: [new TextRun({ text: "", size: 4 })] });
  const kapitaal = (tekst, kleur = S.accent, size = 8) => new TextRun({ text: String(tekst).toUpperCase(), bold: true, size: PT(size), color: kleur, characterSpacing: 36 });

  // Titelvlak bovenaan de eerste pagina.
  function titelvlak() {
    const kant = 520;
    const rol = [meta.functie, meta.organisatie].filter(Boolean).join(", ");
    const kinderen = [
      new Paragraph({ spacing: { after: 110 }, indent: { right: W - 2 * kant - 760 }, border: { top: rand(24, S.accentLicht) }, children: [new TextRun({ text: " ", size: 4 })] }),
      new Paragraph({ spacing: { after: 0 }, children: [new TextRun({ text: L.verslag.toUpperCase(), bold: true, size: PT(11.5), color: "FFFFFF", characterSpacing: 70 })] }),
      new Paragraph({ spacing: { before: 380, after: 240, line: 240, lineRule: AUTO }, children: [new TextRun({ text: String(meta.jaar), font: S.cijfer, size: PT(68), color: "FFFFFF" })] }),
      new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: meta.naam, font: S.kop, size: PT(17), color: "FFFFFF" })] }),
    ];
    if (rol) kinderen.push(new Paragraph({ spacing: { after: 0 }, children: [new TextRun({ text: rol, size: PT(11.5), color: S.opDonker })] }));
    if (meta.periode) kinderen.push(new Paragraph({ spacing: { before: 200, after: 0 }, children: [kapitaal(meta.periode, S.opDonker, 7.5)] }));
    return new Table({
      width: { size: W, type: WidthType.DXA }, columnWidths: [W], layout: TableLayoutType.FIXED, borders: tabelZonderRanden,
      rows: [new TableRow({ children: [new TableCell({
        width: { size: W, type: WidthType.DXA }, shading: vul(S.inkt), borders: geenRanden,
        margins: { top: 520, bottom: 460, left: kant, right: kant }, children: kinderen,
      })] })],
    });
  }

  // Hoofdstukkop: korte accentlijn met volgnummer, daaronder de titel.
  function hoofdstuk(titel, opt = {}) {
    nr++;
    return [
      new Paragraph({
        pageBreakBefore: !!opt.nieuwePagina, keepNext: true, indent: { right: W - 1000 },
        spacing: { before: opt.nieuwePagina || opt.direct ? 0 : 520, after: 80 }, border: { top: rand(24, S.accent) },
        children: [new TextRun({ text: String(nr).padStart(2, "0"), bold: true, size: PT(10), color: S.accent, characterSpacing: 16 })],
      }),
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: titel })] }),
    ];
  }
  const label = (tekst, voor = 260) => new Paragraph({ spacing: { before: voor, after: 80 }, keepNext: true, children: [kapitaal(tekst)] });

  // Hoogtepunten als kaarten naast elkaar: drie op een rij, bij vier stuks twee rijen van twee.
  function hoogtepunten(items) {
    const perRij = items.length === 4 ? 2 : Math.min(items.length, 3);
    const b = Math.floor(W / perRij);
    const breedtes = Array.from({ length: perRij }, (_, i) => (i === perRij - 1 ? W - b * (perRij - 1) : b));
    const witLijn = (size) => rand(size, "FFFFFF");
    const rijen = [];
    for (let r = 0; r < items.length; r += perRij) {
      const stuk = items.slice(r, r + perRij);
      const cellen = breedtes.map((breedte, i) => {
        const h = stuk[i];
        return new TableCell({
          width: { size: breedte, type: WidthType.DXA }, shading: h ? vul(S.zand) : undefined,
          margins: { top: 170, bottom: 130, left: 200, right: 180 },
          borders: { top: h ? rand(18, S.inkt) : geen, bottom: r + perRij < items.length ? witLijn(48) : geen, left: i ? witLijn(48) : geen, right: geen },
          children: h ? [
            new Paragraph({ spacing: { after: 60, line: ln(264), lineRule: AUTO }, children: [new TextRun({ text: h.titel || "", bold: true, color: S.inkt, size: PT(10.5) })] }),
            p(h.tekst || "", { run: { size: PT(10) }, spacing: { after: 0, line: ln(276), lineRule: AUTO } }),
          ] : [new Paragraph({ spacing: { after: 0 }, children: [] })],
        });
      });
      rijen.push(new TableRow({ cantSplit: true, children: cellen }));
    }
    return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: breedtes, layout: TableLayoutType.FIXED, borders: tabelZonderRanden, rows: rijen });
  }

  function resultaat(tekst) {
    return new Table({
      width: { size: W, type: WidthType.DXA }, columnWidths: [W], layout: TableLayoutType.FIXED, borders: tabelZonderRanden,
      rows: [new TableRow({ cantSplit: true, children: [new TableCell({
        width: { size: W, type: WidthType.DXA }, shading: vul(S.zand), margins: { top: 100, bottom: 80, left: 220, right: 200 },
        borders: { top: geen, bottom: geen, right: geen, left: rand(24, S.accent) },
        children: [new Paragraph({ spacing: { after: 0, line: ln(280), lineRule: AUTO }, children: [kapitaal(L.resultaat), new TextRun({ text: "   " }), ...runs(lijst(tekst).join(" "))] })],
      })] })],
    });
  }

  function onderwerp(o, eerste) {
    plek = o.titel;
    const uit = [new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: eerste ? 100 : 300, after: 30 }, children: [new TextRun({ text: o.titel })] })];
    const delen = [];
    if (o.periode) delen.push(new TextRun({ text: o.periode, bold: true, size: PT(9.5), color: S.accent }));
    const rest = [o.rol, o.voor].filter(Boolean).join("   ·   ");
    if (rest) delen.push(new TextRun({ text: (delen.length ? "   ·   " : "") + rest, size: PT(9.5), color: S.grijs }));
    if (delen.length) uit.push(new Paragraph({ spacing: { after: 90 }, keepNext: true, children: delen }));
    const alineas = tekstVan(o);
    alineas.forEach((al, i) => uit.push(p(al, { keepNext: !!o.resultaat && i === alineas.length - 1 })));
    if (o.resultaat) uit.push(resultaat(o.resultaat));
    return uit;
  }

  function verderTabel(items) {
    const bT = 2900;
    const lijn = { top: geen, left: geen, right: geen, bottom: rand(4, S.lijn) };
    const randen = (i) => (i ? lijn : Object.assign({}, lijn, { top: rand(4, S.lijn) }));
    return new Table({
      width: { size: W, type: WidthType.DXA }, columnWidths: [bT, W - bT], layout: TableLayoutType.FIXED, borders: tabelZonderRanden,
      rows: items.map((x, i) => {
        plek = x.titel;
        const links = [new Paragraph({ spacing: { after: 0, line: ln(264), lineRule: AUTO }, children: [new TextRun({ text: x.titel, bold: true, color: S.inkt, size: PT(10) })] })];
        if (x.periode) links.push(new Paragraph({ spacing: { after: 0, line: ln(252), lineRule: AUTO }, children: [new TextRun({ text: x.periode, size: PT(9), color: S.grijs })] }));
        return new TableRow({ cantSplit: true, children: [
          new TableCell({ width: { size: bT, type: WidthType.DXA }, borders: randen(i), margins: { top: 80, bottom: 60, left: 0, right: 160 }, children: links }),
          new TableCell({ width: { size: W - bT, type: WidthType.DXA }, borders: randen(i), margins: { top: 80, bottom: 60, left: 0, right: 0 },
            children: [p(tekstVan(x).join(" "), { run: { size: PT(10) }, spacing: { after: 0, line: ln(270), lineRule: AUTO } })] }),
        ] });
      }),
    });
  }

  function thema(t, eerste) {
    const uit = [...hoofdstuk(t.naam, { nieuwePagina: eerste })];
    plek = t.naam;
    lijst(t.inleiding).forEach((al) => uit.push(p(al)));
    onderwerpenVan(t).forEach((o, i) => uit.push(...onderwerp(o, i === 0)));
    if (verderVan(t).length) {
      uit.push(label(L.verder, onderwerpenVan(t).length ? 300 : 100));
      uit.push(verderTabel(verderVan(t)));
    }
    return uit;
  }

  // Openingspagina: titelvlak, het jaar in het kort, hoogtepunten.
  const lijf = [titelvlak(), leeg(400)];
  plek = L.inKort;
  lijf.push(...hoofdstuk(L.inKort, { direct: true }));
  INLEIDING.forEach((al) => lijf.push(p(al, { run: { size: PT(11.5) }, spacing: { after: 150, line: ln(300), lineRule: AUTO } })));
  if (HOOGTEPUNTEN.length) {
    plek = L.hoogtepunten;
    lijf.push(label(L.hoogtepunten, 320));
    lijf.push(hoogtepunten(HOOGTEPUNTEN));
  }
  // Het werk, per thema. Het eerste thema begint op pagina 2.
  THEMAS.forEach((t, i) => lijf.push(...thema(t, i === 0)));
  if (VOORUIT && (lijst(VOORUIT.tekst).length || lijst(VOORUIT.punten).length)) {
    plek = L.vooruitblik;
    lijf.push(...hoofdstuk(L.vooruitblik));
    lijst(VOORUIT.tekst).forEach((al) => lijf.push(p(al)));
    lijst(VOORUIT.punten).forEach((punt) => lijf.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 60, line: ln(280), lineRule: AUTO }, children: runs(punt) })));
  }

  if (reserve) lijf.push(new Paragraph({ spacing: { before: 0, after: 0, line: reserve, lineRule: LineRuleType.EXACT }, children: [new TextRun({ text: "\u00a0", size: 4 })] }));

  const voettekst = new Footer({ children: [new Paragraph({
    style: "voet", border: { top: Object.assign(rand(4, S.lijn), { space: 8 }) },
    tabStops: [{ type: TabStopType.RIGHT, position: W }], spacing: { after: 0 },
    children: [
      new TextRun({ text: `${L.verslag} ${meta.jaar}  ·  ${meta.naam}`, size: PT(8.5), color: S.grijs }),
      new TextRun({ children: [new Tab()], size: PT(8.5) }),
      new TextRun({ children: [PageNumber.CURRENT], bold: true, size: PT(8.5), color: S.inkt }),
    ],
  })] });
  const kop = (size, extra = {}) => ({
    run: Object.assign({ font: S.kop, size: PT(size), color: S.inkt }, extra.run || {}),
    paragraph: Object.assign({ keepNext: true, keepLines: true }, extra.paragraph || {}),
  });
  const doc = new Document({
    creator: meta.naam, title: `${L.verslag} ${meta.jaar}`, description: `${L.verslag} ${meta.jaar} van ${meta.naam}`,
    styles: {
      default: {
        document: { run: { font: S.basis, size: PT(10.5), color: S.tekst }, paragraph: { spacing: { after: 120, line: ln(288), lineRule: AUTO } } },
        heading1: kop(18, { paragraph: { spacing: { before: 0, after: 200, line: 264, lineRule: AUTO } } }),
        heading2: kop(11.5, { run: { bold: true }, paragraph: { spacing: { before: 300, after: 30 } } }),
      },
      paragraphStyles: [{ id: "voet", name: "Voettekst verslag", basedOn: "Normal", run: { font: S.basis, size: PT(8.5), color: S.grijs }, paragraph: { spacing: { after: 0 } } }],
    },
    numbering: { config: [
      { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 340, hanging: 220 } }, run: { color: S.accent } } }] },
    ] },
    sections: [{
      properties: { titlePage: true, page: { size: { width: PAGINA.breedte, height: PAGINA.hoogte }, margin: { top: 1300, bottom: 1300, left: PAGINA.marge, right: PAGINA.marge, footer: 600 } } },
      footers: { default: voettekst, first: new Footer({ children: [new Paragraph({ children: [] })] }) },
      children: lijf,
    }],
  });
  return { doc, open };
}

// ---------- pagina's tellen ----------
function telPaginas(docxPad) {
  const bin = ["soffice", "libreoffice"].find((b) => { try { execFileSync(b, ["--version"], { stdio: "ignore", timeout: 30000 }); return true; } catch (e) { return false; } });
  if (!bin) return null;
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "jaarverslag-"));
  try {
    const kopie = path.join(tmp, "verslag.docx");
    fs.copyFileSync(docxPad, kopie);
    execFileSync(bin, ["-env:UserInstallation=" + pathToFileURL(path.join(tmp, "profiel")).href, "--headless", "--convert-to", "pdf", "--outdir", tmp, kopie], { stdio: "ignore", timeout: 180000 });
    const pdf = path.join(tmp, "verslag.pdf");
    if (!fs.existsSync(pdf)) return null;
    try { const m = execFileSync("pdfinfo", [pdf], { stdio: ["ignore", "pipe", "ignore"] }).toString().match(/Pages:\s+(\d+)/); if (m) return Number(m[1]); } catch (e) { /* geen pdfinfo */ }
    const m = fs.readFileSync(pdf, "latin1").match(/\/Type\s*\/Page(?![A-Za-z])/g);
    return m ? m.length : null;
  } catch (e) { return null; } finally { try { fs.rmSync(tmp, { recursive: true, force: true }); } catch (e) { /* laat staan */ } }
}
function schrijf(doc, pad) {
  return Packer.toBuffer(doc).then((buf) => {
    fs.writeFileSync(pad, buf);
    // Mapvermeldingen uit de zip halen: Word online weigert soms bestanden die ze bevatten.
    try { execFileSync("zip", ["-d", pad, "*/"], { stdio: "ignore" }); } catch (e) { /* zip niet beschikbaar */ }
  });
}
function toonOmvang() {
  console.log(`Omvang: ${totaal} woorden, ${aantalOnderwerpen} uitgewerkte onderwerpen, ${aantalVerder} onder Verder (${omvang.map(([n, w]) => `${n} ${w}`).join(", ")}).`);
}
function toonOpen(open) {
  const gezien = new Set();
  const uniek = open.filter((o) => { const k = o.plek + "|" + o.tekst; if (gezien.has(k)) return false; gezien.add(k); return true; });
  if (!uniek.length) return;
  console.log(`Nog na te lopen (${uniek.length}), noem deze bij het opleveren:`);
  uniek.forEach((o) => console.log(`- ${o.plek}: ${o.tekst}`));
  if (uniek.length > BUDGET.markeringen) console.log(`Let op: ${uniek.length} markeringen is veel voor een kort verslag (richtwaarde ${BUDGET.markeringen}). Schrap wat het beeld niet verandert.`);
}

(async () => {
  const { doc, open } = maak(1, 0);
  const richt = BUDGET.opening + (MAX - 1) * BUDGET.perPagina;
  if (totaal > richt) meldingen.push(`${totaal} woorden in totaal; meer dan ongeveer ${richt} past zelden op ${MAX} pagina's`);
  if (flags.check) {
    console.log("Invoer in orde.");
    toonOmvang();
    meldingen.forEach((m) => console.log("Let op: " + m));
    toonOpen(open);
    return;
  }
  if (!pos[1]) { console.error("Geef een uitvoerbestand op, bijvoorbeeld Jaarverslag-2026-Naam.docx"); process.exit(1); }
  await schrijf(doc, pos[1]);
  console.log(`Geschreven: ${pos[1]}`);
  toonOmvang();
  meldingen.forEach((m) => console.log("Let op: " + m));
  toonOpen(open);

  const n = telPaginas(pos[1]);
  if (n == null) {
    console.log(`Pagina's tellen is niet gelukt (LibreOffice ontbreekt of start niet). Controleer zelf dat het verslag hooguit ${MAX} pagina's telt.`);
    return;
  }
  if (n > MAX) {
    console.error(`TE LANG: ${n} pagina's, het maximum is ${MAX}. Kort de tekst in (kleinste onderwerpen naar Verder, lange alinea's inkorten) en bouw opnieuw. Maak de letter of de marges niet kleiner.`);
    process.exit(2);
  }
  // Proefmeting: Word breekt soms net anders af dan LibreOffice. Blijft er op de laatste pagina
  // minder dan ongeveer 2,5 cm over, dan is dat te weinig marge.
  const proef = path.join(os.tmpdir(), `jaarverslag-proef-${process.pid}.docx`);
  let krap = false;
  try { await schrijf(maak(1.03, 1417).doc, proef); const n2 = telPaginas(proef); krap = n2 != null && n2 > MAX; } catch (e) { /* meting overslaan */ } finally { try { fs.rmSync(proef, { force: true }); } catch (e) { /* laat staan */ } }
  console.log(`Pagina's: ${n} van maximaal ${MAX}.` + (krap ? " Krap: de laatste pagina is bijna vol en in Word kan dit net een pagina meer worden. Kort ongeveer 80 woorden in en bouw opnieuw." : ""));
})().catch((e) => { console.error("Bouwen mislukt: " + e.message); process.exit(1); });

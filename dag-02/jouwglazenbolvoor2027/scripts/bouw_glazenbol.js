#!/usr/bin/env node
/*
 * bouw_glazenbol.js: zet glazenbol.json om naar een opgemaakt Word-document ("Jouw glazen bol voor <jaar>").
 *
 * Gebruik:
 *   node bouw_glazenbol.js glazenbol.json Glazen-bol-2027-Naam.docx
 *   node bouw_glazenbol.js glazenbol.json --check      (alleen controleren, niets schrijven)
 *
 * Het schema van glazenbol.json staat in references/glazenbol-schema.md.
 * De huisstijl (kleuren, letters, vaste elementen) staat in references/huisstijl.md
 * en is hieronder vastgelegd in het object S. Alle opmaak zit hier; de inhoud komt uit de JSON.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const { execSync, execFileSync } = require("child_process");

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
  HeightRule, Bookmark, InternalHyperlink, ExternalHyperlink, Tab, TableLayoutType, LineRuleType,
} = D;
const AUTO = LineRuleType.AUTO;
const VAlign = D.VerticalAlignTable || D.VerticalAlign;

// ---------- huisstijl ----------
const S = {
  inkt: "1B2A41",        // nachtblauw: koppen, vlakken, staven
  accent: "0E6F6B",      // zeegroen: nummers, labels, accentlijnen (spaarzaam)
  accentLicht: "7FD1C4", // accent op een donker vlak
  mist: "EFF4F2",        // kaders en tegels
  mistDonker: "DDE7E3",  // lege staaf, leeg vakje van de zekerheidsmeter
  tekst: "22262B",       // lopende tekst
  grijs: "5B6470",       // secundaire tekst
  lijn: "D3DAD7",        // haarlijnen
  markeer: "FFF1C2",     // [AANVULLEN]-markeringen
  opDonker: "C9D1DC",    // secundaire tekst op nachtblauw
  tint: ["EEF2F0", "BFD9D3", "5FA59B", "1B2A41"],                       // kalender: niets, onzeker, verwacht, staat vast
  horizon: ["223A55", "2B526B", "3A7381", "5F9D9A", "A5CDBF", "F2DFA7"], // voorblad: van nacht naar dageraad
  kop: "Georgia",        // koppen (woorden)
  basis: "Calibri",      // lopende tekst, labels, tabellen
  cijfer: "Calibri Light", // grote getallen: tabelcijfers van gelijke hoogte
};

// ---------- invoer ----------
const args = process.argv.slice(2);
const flags = {};
const pos = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === "--check") flags.check = true;
  else pos.push(args[i]);
}
if (!pos[0]) { console.error("Gebruik: node bouw_glazenbol.js glazenbol.json uit.docx [--check]"); process.exit(1); }
let R;
try { R = JSON.parse(fs.readFileSync(pos[0], "utf8")); }
catch (e) { console.error("glazenbol.json is geen geldige JSON: " + e.message); process.exit(1); }

const meta = R.meta || {};
const THEMAS = Array.isArray(R.themas) ? R.themas : [];
const fouten = [];
const waarschuwingen = [];
if (!meta.jaar) fouten.push("meta.jaar ontbreekt (het horizonjaar: het jaar waarover de glazen bol gaat)");
if (!meta.naam) fouten.push("meta.naam ontbreekt");
if (!THEMAS.length) fouten.push("themas ontbreekt of is leeg");
const basisjaar = meta.basisjaar || (meta.jaar ? Number(meta.jaar) - 1 : "");

// Zekerheid: 3 = vrijwel zeker, 2 = waarschijnlijk, 1 = mogelijk, 0 = niet opgegeven.
function zeker(v) {
  if (typeof v === "number") return Math.max(0, Math.min(3, Math.round(v)));
  const s = String(v == null ? "" : v).toLowerCase().trim();
  if (["hoog", "vrijwel zeker", "zeker", "3"].includes(s)) return 3;
  if (["middel", "gemiddeld", "waarschijnlijk", "2"].includes(s)) return 2;
  if (["laag", "mogelijk", "1"].includes(s)) return 1;
  return 0;
}
// Status van een agendapunt: 3 = staat vast, 2 = verwacht, 1 = onzeker.
function status(v) {
  const s = String(v == null ? "" : v).toLowerCase().trim();
  if (["vast", "staat vast", "vaststaand", "3"].includes(s)) return 3;
  if (["onzeker", "mogelijk", "1"].includes(s)) return 1;
  return 2;
}

// Bronnen: genummerd in de volgorde van de lijst, aangehaald met [bron:id] of het veld "bron".
const BRONNEN = Array.isArray(R.bronnen) ? R.bronnen : [];
const bronNr = {};
BRONNEN.forEach((b, i) => {
  if (!b || !b.id) fouten.push(`bron ${i + 1} heeft geen id`);
  else if (bronNr[b.id]) fouten.push(`bron-id "${b.id}" komt twee keer voor`);
  else bronNr[b.id] = i + 1;
});
const bronGebruikt = new Set();
const bronIds = (it) => [].concat((it && it.bron) || [], (it && it.bronnen) || []).filter(Boolean).map(String);
const metBron = (tekst, it) => String(tekst == null ? "" : tekst) + bronIds(it).map((id) => `\u00a0[bron:${id}]`).join("");
function noteerBron(id, waar) {
  if (!bronNr[id]) fouten.push(`onbekende bron "${id}" (bij ${waar}); voeg haar toe aan "bronnen" of haal de verwijzing weg`);
  else bronGebruikt.add(id);
}
(function scan(node, waar) {
  if (typeof node === "string") {
    const re = /\[bron:\s*([^\]]+)\]/g; let m;
    while ((m = re.exec(node))) m[1].split(",").map((s) => s.trim()).filter(Boolean).forEach((id) => noteerBron(id, waar));
  } else if (Array.isArray(node)) node.forEach((x) => scan(x, waar));
  else if (node && typeof node === "object") Object.keys(node).forEach((k) => {
    if (waar === "" && k === "bronnen") return; // de bronnenlijst zelf
    if (k === "bron" || k === "bronnen") { [].concat(node[k]).filter(Boolean).forEach((id) => noteerBron(String(id), waar || k)); return; }
    scan(node[k], waar ? waar + "." + k : k);
  });
})(R, "");

// Alle verwachtingen op een rij: nummer = thema.volgnummer. Voedt het overzicht en de scorekaart.
const VERWACHTINGEN = [];
THEMAS.forEach((t, i) => {
  const naam = t.kort || t.titel || `thema ${i + 1}`;
  if (!t.titel) fouten.push(`thema ${i + 1} heeft geen titel`);
  const lijst = Array.isArray(t.verwachtingen) ? t.verwachtingen : [];
  if (!lijst.length) fouten.push(`thema "${naam}" heeft geen verwachtingen: zonder verwachting is het een terugblik`);
  lijst.forEach((v, j) => {
    const nr = `${i + 1}.${j + 1}`;
    const z = zeker(v.zekerheid);
    if (!v.tekst) fouten.push(`verwachting ${nr} heeft geen tekst`);
    if (!z) waarschuwingen.push(`verwachting ${nr} heeft geen zekerheid (hoog, middel of laag)`);
    if (!v.omdat) waarschuwingen.push(`verwachting ${nr} heeft geen onderbouwing ("omdat")`);
    VERWACHTINGEN.push({ nr, tekst: v.tekst || "", thema: naam, z, termijn: v.termijn || "", kern: !!v.kern });
  });
  (t.vaststaand || []).forEach((f, j) => {
    const tekst = typeof f === "string" ? f : (f.tekst || "");
    if (!bronIds(f).length && !/\[bron:|\[CHECK/.test(tekst)) waarschuwingen.push(`thema "${naam}", vaststaand punt ${j + 1}: een feit over ${meta.jaar || "volgend jaar"} hoort een bron te hebben, of een [CHECK: ...]`);
  });
  if (!t.gezien || ![].concat(t.gezien).length) waarschuwingen.push(`thema "${naam}" heeft geen "gezien": de verwachting hangt dan los van het eigen werk`);
});
const verdeling = [0, 0, 0, 0];
VERWACHTINGEN.forEach((v) => { verdeling[v.z]++; });
if (VERWACHTINGEN.length >= 4 && [1, 2, 3].some((n) => verdeling[n] === VERWACHTINGEN.length)) waarschuwingen.push("alle verwachtingen hebben dezelfde zekerheid; een geloofwaardige glazen bol heeft spreiding");
if (THEMAS.length > 8) waarschuwingen.push(`${THEMAS.length} thema's: overweeg de kleinste naar "radar" te verplaatsen, zodat het document scherp blijft`);
if (!R.visie || ![].concat(R.visie).length) waarschuwingen.push("visie ontbreekt (de kern in twee tot vier alinea's)");
if (!BRONNEN.length) waarschuwingen.push("er zijn geen bronnen: feiten over het komende jaar horen een bron te hebben");
BRONNEN.forEach((b) => { if (b && b.id && !bronGebruikt.has(b.id)) waarschuwingen.push(`bron "${b.id}" wordt nergens aangehaald`); });
if (!R.verantwoording) waarschuwingen.push("verantwoording ontbreekt (basis, dekking en beperkingen horen in elk document)");
if (R.kerncijfers && R.kerncijfers.length > 4) waarschuwingen.push("meer dan 4 kerncijfers: alleen de eerste 4 worden getoond");
const AGENDA = Array.isArray(R.agenda) ? R.agenda : [];
AGENDA.forEach((a, i) => {
  if (a.maand != null && !(Number(a.maand) >= 1 && Number(a.maand) <= 12)) fouten.push(`agenda ${i + 1}: maand moet 1 t/m 12 zijn`);
  if (a.kwartaal != null && !(Number(a.kwartaal) >= 1 && Number(a.kwartaal) <= 4)) fouten.push(`agenda ${i + 1}: kwartaal moet 1 t/m 4 zijn`);
  if (!a.wat) fouten.push(`agenda ${i + 1} heeft geen "wat"`);
  if (status(a.status) === 3 && !bronIds(a).length && !/\[bron:|\[CHECK/.test(a.wat || "")) waarschuwingen.push(`agenda ${i + 1} ("${String(a.wat || "").slice(0, 40)}") staat op "vast" zonder bron`);
});
if (JSON.stringify(R).includes("\u2014")) waarschuwingen.push("de tekst bevat em dashes; vervang ze door een komma, dubbele punt of nieuwe zin");
if (fouten.length) { console.error("Fouten in glazenbol.json:\n- " + fouten.join("\n- ")); process.exit(1); }

const L = Object.assign({
  rapport: "Jouw glazen bol voor", // de regel boven het jaartal: samen vormen ze de titel op het voorblad en in de voettekst
  ondertitel: "Trends en verwachtingen voor mijn vakgebied",
  inhoud: "Inhoud",
  oogopslag: `${meta.jaar} in \u00e9\u00e9n oogopslag`,
  visie: "Mijn visie in het kort",
  kern: "De belangrijkste verwachtingen",
  zekerheid: "Zekerheid",
  zeker3: "vrijwel zeker",
  zeker2: "waarschijnlijk",
  zeker1: "mogelijk",
  zekerUitleg: "Vrijwel zeker: ruim acht op de tien. Waarschijnlijk: zes \u00e0 acht op de tien. Mogelijk: drie \u00e0 zes op de tien, een onderbouwde gok.",
  terugblik: `Wat ${basisjaar} liet zien`,
  themaBasis: "Waar de thema\u2019s op steunen",
  vorige: "Hoe goed zat ik vorig jaar",
  themas: "Thema\u2019s en verwachtingen",
  thema: "Thema",
  gezien: `Wat ik in ${basisjaar} zag`,
  vaststaand: "Wat vaststaat",
  verwacht: "Wat ik verwacht",
  omdat: "Omdat",
  betekenis: "Wat dit betekent",
  signalen: "Waar ik het aan ga zien",
  verwachting: "verwachting",
  verwachtingen: "verwachtingen",
  radar: "Ook op de radar",
  radarUitleg: "Onderwerpen die ik volg, maar die dit jaar geen eigen hoofdstuk kregen.",
  lijnen: "De grote lijnen",
  bewegingen: "Bewegingen over de thema\u2019s heen",
  wildcards: "Wat het beeld kan omgooien",
  agenda: `Agenda ${meta.jaar}`,
  agendaUitleg: "Per thema de maanden waarin iets op de agenda staat. Hoe donkerder de kleur, hoe zekerder het moment.",
  statusVast: "staat vast",
  statusVerwacht: "verwacht",
  statusOnzeker: "onzeker",
  kwartalen: ["Eerste kwartaal", "Tweede kwartaal", "Derde kwartaal", "Vierde kwartaal"],
  zonderDatum: "Nog zonder datum",
  koers: "Mijn koers",
  inzetten: "Hier zet ik op in",
  loslaten: "Dit laat ik los",
  leren: "Dit ga ik leren of uitzoeken",
  vragen: "Vragen die open blijven",
  aanvullen: "Nog aan te vullen",
  aanvullenUitleg: "Deze punten kon ik niet uit de gesprekken of de bronnen afleiden. Vul ze aan, kies of schrap ze voordat je het document deelt.",
  scorekaart: "Scorekaart",
  scorekaartUitleg: `Een verwachting is pas iets waard als je haar naloopt. Vul deze kaart eind ${meta.jaar} in en neem haar mee naar de glazen bol van het jaar daarna.`,
  uitgekomen: ["ja", "deels", "nee"],
  bronnen: "Bronnen",
  bronnenUitleg: "De nummers verwijzen naar de plaatsen in de tekst waar een bron is aangehaald.",
  geraadpleegd: "geraadpleegd op",
  verantwoording: "Verantwoording",
  bijlage: "Bijlage",
  methode: "Werkwijze",
  basis: "Waarop het is gebaseerd",
  dekking: "Dekking",
  beperkingen: "Beperkingen",
  nietOpgenomen: "Niet opgenomen",
  concept: "Concept, nog na te lopen",
}, meta.labels || {});
const ZEKER = ["", L.zeker1, L.zeker2, L.zeker3];
const STATUS = ["", L.statusOnzeker, L.statusVerwacht, L.statusVast];

// ---------- maten ----------
const PAGINA = { breedte: 11906, hoogte: 16838, marge: 1417 };
const W = PAGINA.breedte - 2 * PAGINA.marge; // 9072
const PT = (pt) => Math.round(pt * 2);
const MAANDEN = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"];

// ---------- hulpjes ----------
const geen = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const geenRanden = { top: geen, bottom: geen, left: geen, right: geen };
const tabelZonderRanden = { top: geen, bottom: geen, left: geen, right: geen, insideHorizontal: geen, insideVertical: geen };
const vul = (kleur) => ({ type: ShadingType.CLEAR, fill: kleur, color: "auto" });
const rand = (size, kleur) => ({ style: BorderStyle.SINGLE, size, color: kleur });
const wit = (size) => rand(size, "FFFFFF");

const open = []; // verzamelde [AANVULLEN]-, [CHECK]- en [KEUZE]-punten
let plek = "";
const MARKER = /(\*\*[^*]+\*\*|\[(?:AANVULLEN|KEUZE|CHECK)[^\]]*\]|\[bron:[^\]]+\])/g;
const IS_MARKER = /^\[(AANVULLEN|KEUZE|CHECK)/;

function runs(tekst, basis = {}, verzamel = true) {
  const uit = [];
  // Een bronverwijzing hoort bij het woord ervoor: een vaste spatie voorkomt dat het nummer alleen op een nieuwe regel komt.
  String(tekst == null ? "" : tekst).replace(/[ \t]+\[bron:/g, "\u00a0[bron:").split(MARKER).forEach((deel) => {
    if (!deel) return;
    if (deel.startsWith("**") && deel.endsWith("**")) uit.push(new TextRun(Object.assign({}, basis, { text: deel.slice(2, -2), bold: true })));
    else if (IS_MARKER.test(deel)) {
      if (verzamel) open.push({ plek, tekst: deel.replace(/^\[[A-Z]+:?\s*/, "").replace(/\]$/, ""), soort: deel.match(IS_MARKER)[1] });
      uit.push(new TextRun(Object.assign({}, basis, { text: deel, italics: true, color: S.tekst, shading: vul(S.markeer) })));
    } else if (deel.startsWith("[bron:")) {
      deel.slice(6, -1).split(",").map((s) => s.trim()).filter(Boolean).forEach((id) => {
        const n = bronNr[id];
        if (n) uit.push(new InternalHyperlink({ anchor: "bron" + n, children: [new TextRun({ text: `[${n}]`, size: PT(8), color: S.accent })] }));
      });
    } else uit.push(new TextRun(Object.assign({}, basis, { text: deel })));
  });
  return uit;
}

function p(tekst, opt = {}) {
  const { run = {}, verzamel = true, ...rest } = opt;
  return new Paragraph(Object.assign({ children: runs(tekst, run, verzamel) }, rest));
}
const klein = (tekst, opt = {}) => p(tekst, Object.assign({ run: { size: PT(9), color: S.grijs }, spacing: { after: 80, line: 264, lineRule: AUTO } }, opt));
const leeg = (na = 120) => new Paragraph({ spacing: { after: na }, children: [] });
const kapitaal = (tekst, kleur = S.accent, size = 8) => new TextRun({ text: String(tekst).toUpperCase(), bold: true, size: PT(size), color: kleur, characterSpacing: 36 });

function label(tekst, opt = {}) {
  return new Paragraph(Object.assign({ spacing: { before: 220, after: 70 }, keepNext: true, children: [kapitaal(tekst)] }, opt));
}

const itemTekst = (it) => (typeof it === "string" ? it : (it.titel ? `**${it.titel}.** ${it.tekst || ""}` : it.tekst || ""));
function bullets(items, opt = {}) {
  return [].concat(items || []).map((it) => new Paragraph({
    numbering: { reference: opt.ref || "bullets", level: 0 }, spacing: { after: 70, line: 288, lineRule: AUTO },
    children: runs(metBron(itemTekst(it), typeof it === "object" ? it : null), opt.run || {}),
  }));
}

// Zekerheidsmeter: drie vakjes, gevuld naar zekerheid. Een tabel in een cel, omdat arcering achter spaties
// niet in elk programma hetzelfde uitpakt. Het woord staat er altijd onder: kleur draagt de betekenis niet alleen.
function meter(n) {
  const bV = 290, bG = 46;
  const vak = (breedte, kleur) => new TableCell({
    width: { size: breedte, type: WidthType.DXA }, shading: kleur ? vul(kleur) : undefined, borders: geenRanden,
    margins: { top: 0, bottom: 0, left: 0, right: 0 },
    children: [new Paragraph({ spacing: { after: 0, line: 120, lineRule: AUTO }, children: [new TextRun({ text: "", size: 4 })] })],
  });
  const cellen = [], breedtes = [];
  for (let i = 1; i <= 3; i++) {
    if (i > 1) { cellen.push(vak(bG, null)); breedtes.push(bG); }
    cellen.push(vak(bV, i <= n ? S.accent : S.mistDonker)); breedtes.push(bV);
  }
  return new Table({
    width: { size: 3 * bV + 2 * bG, type: WidthType.DXA }, columnWidths: breedtes, layout: TableLayoutType.FIXED, borders: tabelZonderRanden,
    margins: { top: 0, bottom: 0, left: 0, right: 0 },
    rows: [new TableRow({ height: { value: 120, rule: HeightRule.EXACT }, children: cellen })],
  });
}

// Hoofdstukkop: korte accentlijn met volgnummer, daaronder de titel in de kopletter.
let hoofdstukNr = 0;
const inhoud = [];
function h1(titel, opt = {}) {
  const id = "h" + (inhoud.length + 1);
  const nr = opt.genummerd === false ? null : String(++hoofdstukNr).padStart(2, "0");
  const kicker = nr || opt.kicker || "";
  if (opt.inInhoud !== false) inhoud.push({ id, titel, nr, niveau: 1 });
  return [
    new Paragraph({
      pageBreakBefore: true, keepNext: true, spacing: { before: 0, after: 90 }, indent: { right: W - 1100 },
      border: { top: rand(24, S.accent) },
      children: [new TextRun({ text: kicker ? kicker.toUpperCase() : " ", bold: true, size: PT(10.5), color: S.accent, characterSpacing: nr ? 16 : 40 })],
    }),
    new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new Bookmark({ id, children: [new TextRun({ text: titel })] })] }),
  ];
}
function h2(titel) {
  return new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: titel })] });
}

// Themakop: nachtblauwe balk met volgnummer, titel en rechts het aantal verwachtingen. Thema\u2019s lopen door.
// De balk is een alinea met arcering en randen, geen tabel: zo houdt keepNext hem in elk programma bij de
// stelling en het eerste blok, en strandt hij nooit onderaan een pagina.
function themaband(titel, nr, aantal, eerste) {
  const id = "h" + (inhoud.length + 1);
  inhoud.push({ id, titel, niveau: 2 });
  const pad = 240; // 12 pt, gelijk aan de randafstand links en rechts: de balk loopt precies van marge tot marge
  const r = (space) => ({ style: BorderStyle.SINGLE, size: 4, color: S.inkt, space });
  return [new Paragraph({
    heading: HeadingLevel.HEADING_2, keepNext: true, keepLines: true,
    spacing: { before: eerste ? 240 : 680, after: 300, line: 300, lineRule: AUTO },
    indent: { left: pad, right: pad },
    shading: vul(S.inkt),
    border: { top: r(10), bottom: r(10), left: r(12), right: r(12) },
    tabStops: [{ type: TabStopType.RIGHT, position: W - pad }],
    children: [
      new TextRun({ text: `${L.thema} ${nr}`.toUpperCase(), font: S.basis, bold: true, size: PT(8), color: S.accentLicht, characterSpacing: 36 }),
      ...(aantal ? [new TextRun({ children: [new Tab(), `${aantal} ${aantal === 1 ? L.verwachting : L.verwachtingen}`], font: S.basis, bold: false, size: PT(9), color: S.opDonker })] : []),
      new TextRun({ text: "", break: 1 }),
      new Bookmark({ id, children: [new TextRun({ text: titel, color: "FFFFFF" })] }),
    ],
  })];
}

function kader(kinderen, opt = {}) { // mistkleurig vlak met accentlijn links
  return new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: [W], layout: TableLayoutType.FIXED, borders: tabelZonderRanden,
    rows: [new TableRow({ cantSplit: true, children: [new TableCell({
      width: { size: W, type: WidthType.DXA }, shading: vul(opt.kleur || S.mist),
      margins: { top: 150, bottom: 110, left: 240, right: 220 },
      borders: { top: geen, bottom: geen, right: geen, left: rand(24, opt.lijn || S.accent) },
      children: kinderen,
    })] })],
  });
}

// Redactionele tabel: geen vlakken, wel lijnen. Een cel is tekst, of een functie (houd) => [Paragraph, ...].
// Een rij { tussenkop: "..." } wordt een kopregel over de volle breedte. De voorlaatste rij krijgt keepNext,
// zodat er nooit \u00e9\u00e9n losse rij op de volgende pagina belandt.
function tabel(koppen, rijen, breedtes, opt = {}) {
  const som = breedtes.reduce((a, b) => a + b, 0);
  const cel = (inhoudCel, i, o = {}) => new TableCell({
    width: { size: breedtes[i], type: WidthType.DXA },
    margins: { top: o.kop ? 60 : 100, bottom: o.kop ? 70 : 80, left: i ? 120 : 0, right: 120 },
    borders: { top: geen, left: geen, right: geen, bottom: o.kop ? rand(12, S.inkt) : rand(4, S.lijn) },
    children: typeof inhoudCel === "function" ? inhoudCel(!!o.houd) : [new Paragraph({
      keepNext: !!o.houd || !!o.kop, spacing: { after: 20, line: 270, lineRule: AUTO },
      children: o.kop ? [kapitaal(inhoudCel, S.inkt, 8)] : runs(inhoudCel, { size: PT(9.5), bold: i === 0 && opt.eersteVet !== false, color: i === 0 ? S.inkt : S.tekst }),
    })],
  });
  const tussenkop = (tekst) => new TableRow({ cantSplit: true, children: [new TableCell({
    width: { size: som, type: WidthType.DXA }, columnSpan: breedtes.length,
    margins: { top: 240, bottom: 60, left: 0, right: 120 },
    borders: { top: geen, left: geen, right: geen, bottom: rand(4, S.lijn) },
    children: [new Paragraph({ spacing: { after: 20 }, keepNext: true, children: [kapitaal(tekst, S.accent, 8)] })],
  })] });
  return new Table({
    width: { size: som, type: WidthType.DXA }, columnWidths: breedtes, layout: TableLayoutType.FIXED, borders: tabelZonderRanden,
    rows: [
      new TableRow({ tableHeader: true, cantSplit: true, children: koppen.map((k, i) => cel(k, i, { kop: true })) }),
      ...rijen.map((rij, n) => (rij && rij.tussenkop ? tussenkop(rij.tussenkop) : new TableRow({ cantSplit: true, children: rij.map((c, i) => cel(c, i, { houd: rijen.length > 2 && n === rijen.length - 2 })) }))),
    ],
  });
}
const zekerCel = (z, termijn) => (houd) => [
  ...(z ? [new Paragraph({ keepNext: houd, spacing: { after: 0, line: 60, lineRule: LineRuleType.EXACT }, children: [] }), meter(z)] : []),
  new Paragraph({ keepNext: houd, spacing: { before: 50, after: 20, line: 250, lineRule: AUTO }, children: [new TextRun({ text: [ZEKER[z], termijn].filter(Boolean).join(", "), size: PT(9), color: S.grijs })] }),
];

// ---------- onderdelen ----------
function omslag() {
  // E\u00e9n tabel van \u00e9\u00e9n kolom: bovenaan het nachtblauwe vlak met de titel, daaronder de horizon in zes stroken
  // die lichter en smaller worden. Omdat het rijen van dezelfde tabel zijn, sluiten ze naadloos aan.
  const kant = 560;
  const kinderen = [
    new Paragraph({ spacing: { after: 110 }, indent: { right: W - 2 * kant - 760 }, border: { top: rand(24, S.accentLicht) }, children: [new TextRun({ text: " ", size: 4 })] }),
    new Paragraph({ spacing: { after: 0 }, children: [new TextRun({ text: L.rapport.toUpperCase(), bold: true, size: PT(11.5), color: "FFFFFF", characterSpacing: 70 })] }),
    new Paragraph({ spacing: { before: 3900, after: 80, line: 240, lineRule: AUTO }, children: [new TextRun({ text: String(meta.jaar), font: S.cijfer, size: PT(92), color: "FFFFFF" })] }),
    new Paragraph({ spacing: { after: 0 }, children: [new TextRun({ text: meta.ondertitel || L.ondertitel, size: PT(13.5), color: S.opDonker })] }),
  ];
  const hoogtes = [430, 340, 260, 190, 130, 90];
  const strook = (kleur, hoogte) => new TableRow({ height: { value: hoogte, rule: HeightRule.EXACT }, children: [new TableCell({
    width: { size: W, type: WidthType.DXA }, shading: vul(kleur), borders: { top: { style: BorderStyle.NONE, size: 0, color: kleur }, bottom: { style: BorderStyle.NONE, size: 0, color: kleur }, left: geen, right: geen },
    margins: { top: 0, bottom: 0, left: 0, right: 0 },
    children: [new Paragraph({ spacing: { after: 0, line: 20, lineRule: LineRuleType.EXACT }, children: [new TextRun({ text: "", size: 2 })] })],
  })] });
  const blok = new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: [W], layout: TableLayoutType.FIXED, borders: tabelZonderRanden,
    rows: [
      new TableRow({ children: [new TableCell({
        width: { size: W, type: WidthType.DXA }, shading: vul(S.inkt), borders: geenRanden,
        margins: { top: 620, bottom: 560, left: kant, right: kant }, children: kinderen,
      })] }),
      ...S.horizon.map((kleur, i) => strook(kleur, hoogtes[i])),
    ],
  });

  const rol = [meta.functie, meta.organisatie].filter(Boolean).join(", ");
  const uit = [blok, leeg(420),
    new Paragraph({ spacing: { after: 50 }, children: [new TextRun({ text: meta.naam, font: S.kop, size: PT(20), color: S.inkt })] })];
  if (rol) uit.push(new Paragraph({ spacing: { after: 340 }, children: [new TextRun({ text: rol, size: PT(11.5), color: S.grijs })] }));
  const regel = (k, v) => new Paragraph({
    spacing: { after: 50 }, tabStops: [{ type: TabStopType.LEFT, position: 1700 }], indent: { left: 1700, hanging: 1700 },
    children: [kapitaal(k, S.grijs, 7.5), new TextRun({ children: [new Tab(), v], size: PT(9.5) })],
  });
  if (meta.vakgebied) uit.push(regel("Vakgebied", meta.vakgebied));
  if (meta.basis) uit.push(regel("Gebaseerd op", meta.basis));
  if (meta.datum) uit.push(regel("Opgesteld", meta.datum));
  if (meta.versie) uit.push(regel("Versie", meta.versie));
  uit.push(regel("Status", meta.status || L.concept));
  return uit;
}

function inhoudsopgave() {
  const bN = 760;
  const hoofd = inhoud.filter((it) => it.niveau === 1);
  const rijen = hoofd.map((it) => {
    const start = inhoud.indexOf(it);
    const subs = [];
    for (let i = start + 1; i < inhoud.length && inhoud[i].niveau === 2; i++) subs.push(inhoud[i]);
    const lijn = { top: geen, left: geen, right: geen, bottom: rand(4, S.lijn) };
    return new TableRow({ cantSplit: true, children: [
      new TableCell({
        width: { size: bN, type: WidthType.DXA }, borders: lijn, margins: { top: 150, bottom: 110, left: 0, right: 80 },
        children: [new Paragraph({ spacing: { after: 0 }, children: [new TextRun({ text: it.nr || "\u2013", bold: true, color: S.accent, size: PT(10.5) })] })],
      }),
      new TableCell({
        width: { size: W - bN, type: WidthType.DXA }, borders: lijn, margins: { top: 130, bottom: 110, left: 0, right: 0 },
        children: [
          new Paragraph({ spacing: { after: subs.length ? 50 : 0 }, children: [new InternalHyperlink({ anchor: it.id, children: [new TextRun({ text: it.titel, font: S.kop, size: PT(12.5), color: S.inkt })] })] }),
          ...subs.map((su) => new Paragraph({ spacing: { after: 20 }, children: [new InternalHyperlink({ anchor: su.id, children: [new TextRun({ text: su.titel, size: PT(10), color: S.grijs })] })] })),
        ],
      }),
    ] });
  });
  return [...h1(L.inhoud, { genummerd: false, inInhoud: false }),
    new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [bN, W - bN], layout: TableLayoutType.FIXED, borders: tabelZonderRanden, rows: rijen })];
}

function kerncijfers(lijst) {
  const items = (lijst || []).slice(0, 4);
  if (!items.length) return [];
  const b = Math.floor(W / items.length);
  const breedtes = items.map((_, i) => (i === items.length - 1 ? W - b * (items.length - 1) : b));
  return [new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: breedtes, layout: TableLayoutType.FIXED, borders: tabelZonderRanden,
    rows: [new TableRow({ cantSplit: true, children: items.map((k, i) => new TableCell({
      width: { size: breedtes[i], type: WidthType.DXA }, shading: vul(S.mist),
      margins: { top: 220, bottom: 190, left: 220, right: 140 },
      borders: { top: rand(18, S.inkt), bottom: geen, left: i ? wit(40) : geen, right: geen },
      children: [
        new Paragraph({ spacing: { after: 50, line: 240, lineRule: AUTO }, children: [new TextRun({ text: String(k.waarde), font: S.cijfer, size: PT(30), color: S.inkt })] }),
        new Paragraph({ spacing: { after: 0, line: 252, lineRule: AUTO }, children: [new TextRun({ text: k.label || "", size: PT(9), color: S.grijs })] }),
      ],
    })) })],
  }), leeg(220)];
}

function stelling(tekst, opt = {}) { // de these van het document of van een thema, in de kopletter met een accentlijn links
  return new Paragraph({
    keepNext: true, keepLines: true,
    spacing: { before: opt.voor == null ? 60 : opt.voor, after: opt.na == null ? 200 : opt.na, line: 320, lineRule: AUTO },
    indent: { left: 260 }, border: { left: Object.assign(rand(24, S.accent), { space: 12 }) },
    children: runs(tekst, { font: S.kop, italics: true, size: PT(opt.size || 13.5), color: S.inkt }),
  });
}

function grafiek(g) { // horizontale staven op een raster van 20 kolommen
  const items = (g && g.items) || [];
  if (!items.length) return [];
  const max = Math.max(...items.map((i) => Number(i.waarde) || 0), 1);
  const N = 20, bL = 3000, bC = 220, bV = W - bL - N * bC;
  const breedtes = [bL, ...Array(N).fill(bC), bV];
  const rij = (it) => {
    const gevuld = Math.max(1, Math.round(((Number(it.waarde) || 0) / max) * N));
    const staaf = (aantal, kleur) => new TableCell({
      width: { size: aantal * bC, type: WidthType.DXA }, columnSpan: aantal, shading: vul(kleur),
      borders: { top: wit(28), bottom: wit(28), left: geen, right: geen },
      children: [new Paragraph({ spacing: { after: 0, line: 120, lineRule: AUTO }, children: [new TextRun({ text: "", size: 4 })] })],
    });
    const tekstCel = (breedte, tekst, marges, run) => new TableCell({
      width: { size: breedte, type: WidthType.DXA }, borders: { top: wit(28), bottom: wit(28), left: geen, right: geen }, verticalAlign: VAlign.CENTER, margins: marges,
      children: [new Paragraph({ spacing: { after: 0 }, children: [new TextRun(Object.assign({ text: tekst }, run))] })],
    });
    const cellen = [tekstCel(bL, it.label, { top: 40, bottom: 40, left: 0, right: 120 }, { size: PT(9.5) }), staaf(gevuld, S.inkt)];
    if (gevuld < N) cellen.push(staaf(N - gevuld, S.mistDonker));
    cellen.push(tekstCel(bV, it.tekst || `${it.waarde}${g.eenheid ? " " + g.eenheid : ""}`, { top: 40, bottom: 40, left: 160, right: 0 }, { size: PT(9), color: S.grijs }));
    return new TableRow({ cantSplit: true, height: { value: 340, rule: HeightRule.ATLEAST }, children: cellen });
  };
  const uit = [];
  if (g.titel) uit.push(h2(g.titel));
  if (g.toelichting) uit.push(klein(g.toelichting, { spacing: { after: 140, line: 264, lineRule: AUTO } }));
  uit.push(new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: breedtes, layout: TableLayoutType.FIXED, borders: tabelZonderRanden, rows: items.map(rij) }));
  uit.push(leeg(160));
  return uit;
}

// De verwachtingen van een thema: nummer links, uitspraak en onderbouwing in het midden, zekerheid en termijn rechts.
function verwachtingen(lijst, tnr, themaNaam) {
  const bN = 800, bM = 2000, bT = W - bN - bM;
  return new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: [bN, bT, bM], layout: TableLayoutType.FIXED, borders: tabelZonderRanden,
    rows: lijst.map((v, j) => {
      const nr = `${tnr}.${j + 1}`;
      plek = `${themaNaam}, ${L.verwachting} ${nr}`;
      const lijn = { top: j ? geen : rand(12, S.inkt), left: geen, right: geen, bottom: rand(4, S.lijn) };
      const z = zeker(v.zekerheid);
      const midden = [new Paragraph({ spacing: { after: 50, line: 280, lineRule: AUTO }, children: runs(metBron(v.tekst, v.omdat ? null : v), { bold: true, color: S.inkt, size: PT(11) }) })];
      if (v.omdat) midden.push(new Paragraph({ spacing: { after: 50, line: 276, lineRule: AUTO }, children: [new TextRun({ text: L.omdat + ": ", bold: true, size: PT(9.5), color: S.grijs }), ...runs(metBron(v.omdat, v), { size: PT(9.5) })] }));
      return new TableRow({ cantSplit: true, children: [
        new TableCell({ width: { size: bN, type: WidthType.DXA }, borders: lijn, margins: { top: 130, bottom: 90, left: 0, right: 80 },
          children: [new Paragraph({ spacing: { after: 0, line: 240, lineRule: AUTO }, children: [new TextRun({ text: nr, font: S.cijfer, size: PT(19), color: S.accent })] })] }),
        new TableCell({ width: { size: bT, type: WidthType.DXA }, borders: lijn, margins: { top: 150, bottom: 90, left: 0, right: 200 }, children: midden }),
        new TableCell({ width: { size: bM, type: WidthType.DXA }, borders: lijn, margins: { top: 200, bottom: 90, left: 0, right: 0 },
          children: [
            ...(z ? [meter(z)] : []),
            new Paragraph({ spacing: { before: 60, after: 10, line: 250, lineRule: AUTO }, children: [new TextRun({ text: ZEKER[z] || "", bold: true, size: PT(9.5), color: S.inkt })] }),
            ...(v.termijn ? [new Paragraph({ spacing: { after: 0, line: 250, lineRule: AUTO }, children: [new TextRun({ text: v.termijn, size: PT(9), color: S.grijs })] })] : []),
          ] }),
      ] });
    }),
  });
}

function thema(t, i) {
  const nr = i + 1;
  const naam = t.kort || t.titel;
  const lijst = t.verwachtingen || [];
  const uit = [...themaband(t.titel, nr, lijst.length, i === 0)];
  plek = naam;
  if (t.stelling) uit.push(stelling(t.stelling));
  [].concat(t.inleiding || []).forEach((al) => uit.push(p(al)));
  if (t.gezien && [].concat(t.gezien).length) { uit.push(label(L.gezien, { spacing: { before: 120, after: 70 } })); uit.push(...bullets(t.gezien)); }
  if (t.vaststaand && t.vaststaand.length) {
    uit.push(label(L.vaststaand));
    uit.push(...bullets(t.vaststaand.map((f) => (typeof f === "string" ? f : Object.assign({}, f, { titel: undefined, tekst: (f.wanneer ? `**${f.wanneer}:** ` : "") + (f.tekst || "") })))));
  }
  uit.push(label(L.verwacht, { spacing: { before: 260, after: 90 } }));
  uit.push(verwachtingen(lijst, nr, naam));
  plek = naam;
  if (t.betekenis && [].concat(t.betekenis).length) {
    uit.push(leeg(160));
    uit.push(kader([
      new Paragraph({ spacing: { after: 60 }, keepNext: true, children: [kapitaal(L.betekenis)] }),
      ...bullets(t.betekenis),
    ]));
    uit.push(leeg(40));
  }
  if (t.signalen && [].concat(t.signalen).length) { uit.push(label(L.signalen)); uit.push(...bullets(t.signalen, { run: { size: PT(9.5) } })); }
  (t.aanvullen || []).forEach((a) => uit.push(p(`[AANVULLEN: ${a}]`, { run: { size: PT(9.5) }, spacing: { before: 70, after: 40 } })));
  return uit;
}

// Themakalender: per thema twaalf maanden, getint naar de status van wat er die maand speelt.
function kalender(punten) {
  const namen = [];
  THEMAS.forEach((t) => namen.push(t.kort || t.titel));
  punten.forEach((a) => { if (a.thema && !namen.includes(a.thema)) namen.push(a.thema); });
  const rijen = namen.map((naam) => {
    const maanden = Array(12).fill(0);
    punten.filter((a) => a.thema === naam).forEach((a) => {
      const st = status(a.status);
      const idx = a.maand != null ? [Number(a.maand) - 1] : (a.kwartaal != null ? [0, 1, 2].map((k) => (Number(a.kwartaal) - 1) * 3 + k) : []);
      idx.forEach((m) => { maanden[m] = Math.max(maanden[m], st); });
    });
    return { naam, maanden };
  }).filter((r) => r.maanden.some((v) => v));
  if (!rijen.length) return [];
  const bL = 3312, bM = 480;
  const breedtes = [bL, ...Array(12).fill(bM)];
  const kop = new TableRow({ tableHeader: true, children: [
    new TableCell({ width: { size: bL, type: WidthType.DXA }, borders: { top: geen, left: geen, right: geen, bottom: rand(12, S.inkt) }, children: [new Paragraph({ spacing: { after: 0 }, children: [] })] }),
    ...MAANDEN.map((m) => new TableCell({
      width: { size: bM, type: WidthType.DXA }, borders: { top: geen, left: geen, right: geen, bottom: rand(12, S.inkt) }, margins: { top: 40, bottom: 70, left: 0, right: 0 },
      children: [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, children: [kapitaal(m, S.inkt, 7)] })],
    })),
  ] });
  const rows = [kop, ...rijen.map((r) => new TableRow({ cantSplit: true, height: { value: 330, rule: HeightRule.ATLEAST }, children: [
    new TableCell({
      width: { size: bL, type: WidthType.DXA }, borders: { top: wit(12), bottom: wit(12), left: geen, right: geen }, verticalAlign: VAlign.CENTER,
      margins: { top: 30, bottom: 30, left: 0, right: 120 },
      children: [new Paragraph({ spacing: { after: 0, line: 240, lineRule: AUTO }, children: [new TextRun({ text: r.naam, size: PT(9) })] })],
    }),
    ...r.maanden.map((v) => new TableCell({
      width: { size: bM, type: WidthType.DXA }, shading: vul(S.tint[v]),
      borders: { top: wit(12), bottom: wit(12), left: wit(12), right: wit(12) },
      children: [new Paragraph({ spacing: { after: 0 }, children: [] })],
    })),
  ] }))];
  const stip = (kleur, tekst) => [new TextRun({ text: "\u00a0\u00a0\u00a0\u00a0", shading: vul(kleur), size: PT(8) }), new TextRun({ text: "  " + tekst + "        ", size: PT(8.5), color: S.grijs })];
  return [
    new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: breedtes, layout: TableLayoutType.FIXED, borders: tabelZonderRanden, rows }),
    new Paragraph({ spacing: { before: 200, after: 200 }, children: [...stip(S.tint[1], L.statusOnzeker), ...stip(S.tint[2], L.statusVerwacht), ...stip(S.tint[3], L.statusVast)] }),
  ];
}

function agendaTabel(punten) {
  const kw = (a) => (a.maand != null ? Math.ceil(Number(a.maand) / 3) : (a.kwartaal != null ? Number(a.kwartaal) : 5));
  const gesorteerd = punten.map((a, i) => ({ a, i })).sort((x, y) => (kw(x.a) - kw(y.a)) || ((x.a.maand || 99) - (y.a.maand || 99)) || (x.i - y.i)).map((x) => x.a);
  const rijen = [];
  [1, 2, 3, 4, 5].forEach((q) => {
    const deel = gesorteerd.filter((a) => kw(a) === q);
    if (!deel.length) return;
    rijen.push({ tussenkop: q === 5 ? L.zonderDatum : `${L.kwartalen[q - 1]} ${meta.jaar}` });
    deel.forEach((a) => {
      const st = status(a.status);
      rijen.push([
        a.wanneer || (a.maand != null ? MAANDEN[Number(a.maand) - 1] : ""),
        metBron(a.wat, a),
        a.thema || "",
        STATUS[st],
      ]);
    });
  });
  return [tabel(["Wanneer", "Wat", "Thema", "Status"], rijen, [1400, W - 1400 - 2150 - 1250, 2150, 1250])];
}

// ---------- document opbouwen ----------
const lijf = [];

// 01 Het jaar in een oogopslag
lijf.push(...h1(L.oogopslag));
plek = L.oogopslag;
lijf.push(...kerncijfers(R.kerncijfers));
if (R.stelling) lijf.push(stelling(R.stelling, { size: 15, voor: 100, na: 260 }));
if (R.visie && [].concat(R.visie).length) { lijf.push(h2(L.visie)); [].concat(R.visie).forEach((al) => lijf.push(p(al))); }
{
  let kern = VERWACHTINGEN.filter((v) => v.kern);
  if (!kern.length) { const gezien = new Set(); kern = VERWACHTINGEN.filter((v) => (gezien.has(v.thema) ? false : gezien.add(v.thema))); }
  kern = kern.slice(0, 10);
  if (kern.length) {
    plek = L.kern;
    lijf.push(h2(L.kern));
    lijf.push(klein(L.zekerUitleg, { keepNext: true, spacing: { after: 160, line: 264, lineRule: AUTO }, verzamel: false }));
    lijf.push(tabel(["Nr", "Verwachting", "Thema", L.zekerheid], kern.map((v) => [v.nr, v.tekst, v.thema, zekerCel(v.z, v.termijn)]), [640, W - 640 - 2150 - 1750, 2150, 1750]));
  }
}

// 02 Wat het afgelopen jaar liet zien
const T = R.terugblik || {};
const metBasis = THEMAS.filter((t) => t.basis);
if ([].concat(T.tekst || []).length || (T.grafiek && (T.grafiek.items || []).length) || metBasis.length || (T.vorige || []).length) {
  lijf.push(...h1(L.terugblik));
  plek = L.terugblik;
  [].concat(T.tekst || []).forEach((al) => lijf.push(p(al)));
  if (T.grafiek) lijf.push(...grafiek(T.grafiek));
  if (metBasis.length) {
    lijf.push(h2(L.themaBasis));
    lijf.push(tabel(["Thema", "Waar ik het tegenkwam"], metBasis.map((t) => [t.kort || t.titel, t.basis]), [2900, W - 2900]));
    lijf.push(leeg(120));
  }
  if (T.vorige && T.vorige.length) {
    plek = L.vorige;
    lijf.push(h2(L.vorige));
    lijf.push(tabel(["Verwachting van vorig jaar", "Uitkomst", "Toelichting"], T.vorige.map((v) => [v.verwachting || "", v.uitkomst || "", v.toelichting || ""]), [3400, 1500, W - 4900], { eersteVet: false }));
    lijf.push(leeg(120));
  }
}

// 03 Thema's en verwachtingen
lijf.push(...h1(L.themas));
plek = L.themas;
[].concat(R.themasInleiding || []).forEach((al) => lijf.push(p(al)));
THEMAS.forEach((t, i) => lijf.push(...thema(t, i)));
if (R.radar && R.radar.length) {
  plek = L.radar;
  lijf.push(new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: 620, after: 100 }, children: [new TextRun({ text: L.radar })] }));
  lijf.push(klein(L.radarUitleg, { keepNext: true, spacing: { after: 180, line: 264, lineRule: AUTO }, verzamel: false }));
  lijf.push(tabel(["Onderwerp", "Wat ik verwacht", L.zekerheid], R.radar.map((r) => [r.titel || "", metBron(r.verwachting || r.tekst || "", r), zekerCel(zeker(r.zekerheid), r.termijn)]), [2500, W - 2500 - 1750, 1750]));
  lijf.push(leeg(120));
}

// 04 De grote lijnen
if ((R.bewegingen && R.bewegingen.length) || (R.wildcards && R.wildcards.length)) {
  lijf.push(...h1(L.lijnen));
  plek = L.lijnen;
  [].concat(R.lijnenInleiding || []).forEach((al) => lijf.push(p(al)));
  if (R.bewegingen && R.bewegingen.length) {
    plek = L.bewegingen;
    lijf.push(h2(L.bewegingen));
    R.bewegingen.forEach((d) => {
      lijf.push(new Paragraph({ spacing: { before: 160, after: 50 }, keepNext: true, children: [new TextRun({ text: d.titel || "", bold: true, color: S.inkt, size: PT(11) })] }));
      [].concat(d.tekst || []).forEach((al) => lijf.push(p(metBron(al, d))));
    });
  }
  if (R.wildcards && R.wildcards.length) {
    plek = L.wildcards;
    lijf.push(h2(L.wildcards));
    R.wildcards.forEach((w) => {
      lijf.push(kader([
        new Paragraph({ spacing: { after: 50 }, keepNext: true, children: [new TextRun({ text: w.titel || "", bold: true, color: S.inkt, size: PT(11) })] }),
        ...[].concat(w.tekst || []).map((al) => p(al, { spacing: { after: 60, line: 288, lineRule: AUTO } })),
      ]));
      lijf.push(leeg(140));
    });
  }
}

// 05 Agenda
if (AGENDA.length) {
  lijf.push(...h1(L.agenda));
  plek = L.agenda;
  const kal = kalender(AGENDA);
  if (kal.length) { lijf.push(klein(L.agendaUitleg, { spacing: { after: 220, line: 264, lineRule: AUTO }, verzamel: false })); lijf.push(...kal); }
  lijf.push(...agendaTabel(AGENDA));
}

// 06 Mijn koers
const K = R.koers || {};
if (["inzetten", "loslaten", "leren", "vragen"].some((k) => K[k] && K[k].length)) {
  lijf.push(...h1(L.koers));
  plek = L.koers;
  [].concat(K.inleiding || []).forEach((al) => lijf.push(p(al)));
  [["inzetten", L.inzetten], ["loslaten", L.loslaten], ["leren", L.leren], ["vragen", L.vragen]].forEach(([k, titel]) => {
    if (K[k] && K[k].length) { plek = titel; lijf.push(h2(titel)); lijf.push(...bullets(K[k])); }
  });
}

// 07 Nog aan te vullen (automatisch verzameld)
const uniekOpen = (() => { const gezien = new Set(); return open.filter((o) => { const k = o.plek + "|" + o.tekst; if (gezien.has(k)) return false; gezien.add(k); return true; }); })();
if (uniekOpen.length) {
  lijf.push(...h1(L.aanvullen));
  lijf.push(klein(L.aanvullenUitleg, { spacing: { after: 220, line: 264, lineRule: AUTO }, verzamel: false }));
  uniekOpen.forEach((o) => lijf.push(new Paragraph({
    numbering: { reference: "nummers", level: 0 }, spacing: { after: 90, line: 280, lineRule: AUTO },
    children: [new TextRun({ text: o.plek + ": ", bold: true, color: S.inkt }), new TextRun({ text: o.tekst })],
  })));
}
const aantalOpen = uniekOpen.length;

// Bijlage: scorekaart (automatisch, uit alle verwachtingen)
{
  lijf.push(...h1(L.scorekaart, { genummerd: false, kicker: L.bijlage }));
  lijf.push(klein(L.scorekaartUitleg, { spacing: { after: 220, line: 264, lineRule: AUTO }, verzamel: false }));
  const bNr = 640, bZ = 1500, bV = 560, bT = W - bNr - bZ - 3 * bV;
  const breedtes = [bNr, bT, bZ, bV, bV, bV];
  const kopCel = (tekst, i, midden) => new TableCell({
    width: { size: breedtes[i], type: WidthType.DXA }, margins: { top: 60, bottom: 70, left: i && !midden ? 120 : 0, right: midden ? 0 : 120 },
    borders: { top: geen, left: geen, right: geen, bottom: rand(12, S.inkt) },
    children: [new Paragraph({ alignment: midden ? AlignmentType.CENTER : AlignmentType.LEFT, spacing: { after: 20 }, children: [kapitaal(tekst, S.inkt, midden ? 7 : 8)] })],
  });
  const vak = (i) => new TableCell({
    width: { size: breedtes[i], type: WidthType.DXA }, verticalAlign: VAlign.CENTER,
    borders: { top: rand(4, S.lijn), bottom: rand(4, S.lijn), left: rand(4, S.lijn), right: rand(4, S.lijn) },
    children: [new Paragraph({ spacing: { after: 0 }, children: [] })],
  });
  const tekstCel = (kinderen, i) => new TableCell({
    width: { size: breedtes[i], type: WidthType.DXA }, margins: { top: 100, bottom: 80, left: i ? 120 : 0, right: 120 },
    borders: { top: geen, left: geen, right: geen, bottom: rand(4, S.lijn) }, children: kinderen,
  });
  const regelP = (kinderen) => new Paragraph({ spacing: { after: 20, line: 270, lineRule: AUTO }, children: kinderen });
  lijf.push(new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: breedtes, layout: TableLayoutType.FIXED, borders: tabelZonderRanden,
    rows: [
      new TableRow({ tableHeader: true, cantSplit: true, children: [kopCel("Nr", 0), kopCel("Verwachting", 1), kopCel(L.zekerheid, 2), ...L.uitgekomen.map((u, k) => kopCel(u, 3 + k, true))] }),
      ...VERWACHTINGEN.map((v) => new TableRow({ cantSplit: true, children: [
        tekstCel([regelP([new TextRun({ text: v.nr, bold: true, size: PT(9.5), color: S.accent })])], 0),
        tekstCel([regelP(runs(v.tekst, { size: PT(9.5) }, false))], 1),
        tekstCel([regelP([new TextRun({ text: [ZEKER[v.z], v.termijn].filter(Boolean).join(", "), size: PT(9), color: S.grijs })])], 2),
        vak(3), vak(4), vak(5),
      ] })),
    ],
  }));
}

// Bijlage: bronnen
if (BRONNEN.length) {
  lijf.push(...h1(L.bronnen, { genummerd: false, kicker: L.bijlage }));
  lijf.push(klein(L.bronnenUitleg, { spacing: { after: 220, line: 264, lineRule: AUTO }, verzamel: false }));
  const bN = 560;
  lijf.push(new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: [bN, W - bN], layout: TableLayoutType.FIXED, borders: tabelZonderRanden,
    rows: BRONNEN.map((b, i) => {
      const lijn = { top: geen, left: geen, right: geen, bottom: rand(4, S.lijn) };
      const sub = [b.uitgever, b.datum].filter(Boolean).join(", ");
      const regels = [new Paragraph({ spacing: { after: 20, line: 270, lineRule: AUTO }, children: [new TextRun({ text: b.titel || b.id, bold: true, size: PT(9.5), color: S.inkt }), ...(sub ? [new TextRun({ text: "  " + sub, size: PT(9.5), color: S.grijs })] : [])] })];
      if (b.url) regels.push(new Paragraph({ spacing: { after: 20, line: 260, lineRule: AUTO }, children: [
        new ExternalHyperlink({ link: b.url, children: [new TextRun({ text: b.url, size: PT(8.5), color: S.accent })] }),
        ...(b.geraadpleegd ? [new TextRun({ text: `  (${L.geraadpleegd} ${b.geraadpleegd})`, size: PT(8.5), color: S.grijs })] : []),
      ] }));
      else if (b.geraadpleegd) regels.push(new Paragraph({ spacing: { after: 20 }, children: [new TextRun({ text: `${L.geraadpleegd} ${b.geraadpleegd}`, size: PT(8.5), color: S.grijs })] }));
      return new TableRow({ cantSplit: true, children: [
        new TableCell({ width: { size: bN, type: WidthType.DXA }, borders: lijn, margins: { top: 100, bottom: 80, left: 0, right: 80 },
          children: [new Paragraph({ spacing: { after: 0 }, children: [new Bookmark({ id: "bron" + (i + 1), children: [new TextRun({ text: `[${i + 1}]`, bold: true, size: PT(9.5), color: S.accent })] })] })] }),
        new TableCell({ width: { size: W - bN, type: WidthType.DXA }, borders: lijn, margins: { top: 100, bottom: 80, left: 0, right: 0 }, children: regels }),
      ] });
    }),
  }));
}

// Bijlage: verantwoording
const V = R.verantwoording;
if (V) {
  lijf.push(...h1(L.verantwoording, { genummerd: false, kicker: L.bijlage }));
  const blok = (titel, inhoudBlok) => {
    if (!inhoudBlok || (Array.isArray(inhoudBlok) && !inhoudBlok.length)) return;
    lijf.push(h2(titel));
    if (Array.isArray(inhoudBlok)) lijf.push(...(inhoudBlok.map((t) => new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 60, line: 276, lineRule: AUTO }, children: runs(t, { size: PT(9.5) }, false) }))));
    else lijf.push(p(inhoudBlok, { run: { size: PT(9.5) }, verzamel: false }));
  };
  blok(L.methode, V.methode);
  blok(L.basis, V.basis);
  blok(L.dekking, V.dekking);
  blok(L.beperkingen, V.beperkingen);
  blok(L.nietOpgenomen, V.niet_opgenomen);
}

lijf.push(new Paragraph({ spacing: { after: 0 }, children: [] })); // een document mag niet op een tabel eindigen

const telling = `${THEMAS.length} thema${THEMAS.length === 1 ? "" : "\u2019s"}, ${VERWACHTINGEN.length} ${VERWACHTINGEN.length === 1 ? L.verwachting : L.verwachtingen} (${verdeling[3]} ${L.zeker3}, ${verdeling[2]} ${L.zeker2}, ${verdeling[1]} ${L.zeker1}), ${AGENDA.length} agendapunten, ${BRONNEN.length} bronnen, ${aantalOpen} punten nog aan te vullen`;
if (flags.check) {
  console.log("Controle geslaagd: " + telling + ".");
  waarschuwingen.forEach((w) => console.log("Let op: " + w));
  process.exit(0);
}
if (!pos[1]) { console.error("Geef een uitvoerbestand op, bijvoorbeeld Glazen-bol-2027-Naam.docx"); process.exit(1); }

const voettekst = new Footer({ children: [new Paragraph({
  style: "voet",
  border: { top: Object.assign(rand(4, S.lijn), { space: 8 }) },
  tabStops: [{ type: TabStopType.RIGHT, position: W }], spacing: { after: 0 },
  children: [
    new TextRun({ text: `${L.rapport} ${meta.jaar}  \u00b7  ${meta.naam}`, size: PT(8.5), color: S.grijs }),
    new TextRun({ children: [new Tab()], size: PT(8.5) }),
    new TextRun({ children: [PageNumber.CURRENT], bold: true, size: PT(8.5), color: S.inkt }),
  ],
})] });

const kop = (font, size, extra = {}) => ({
  run: Object.assign({ font, size: PT(size), color: S.inkt }, extra.run || {}),
  paragraph: Object.assign({ keepNext: true, keepLines: true }, extra.paragraph || {}),
});

const doc = new Document({
  creator: meta.naam, title: `${L.rapport} ${meta.jaar}`, description: meta.ondertitel || L.ondertitel,
  styles: {
    default: {
      document: { run: { font: S.basis, size: PT(10.5), color: S.tekst }, paragraph: { spacing: { after: 130, line: 288, lineRule: AUTO } } },
      heading1: kop(S.kop, 23, { paragraph: { spacing: { before: 0, after: 360, line: 264, lineRule: AUTO } } }),
      heading2: kop(S.kop, 14, { run: { bold: true }, paragraph: { spacing: { before: 380, after: 140 } } }),
      heading3: kop(S.kop, 12, { run: { bold: true }, paragraph: { spacing: { before: 340, after: 40 } } }),
    },
    paragraphStyles: [{ id: "voet", name: "Voettekst glazen bol", basedOn: "Normal", run: { font: S.basis, size: PT(8.5), color: S.grijs }, paragraph: { spacing: { after: 0 } } }],
  },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "\u2022", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 340, hanging: 220 } }, run: { color: S.accent } } }] },
    { reference: "nummers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 440, hanging: 440 } }, run: { color: S.accent, bold: true } } }] },
  ] },
  sections: [{
    properties: { titlePage: true, page: { size: { width: PAGINA.breedte, height: PAGINA.hoogte }, margin: { top: 1300, bottom: 1300, left: PAGINA.marge, right: PAGINA.marge, footer: 600 } } },
    footers: { default: voettekst, first: new Footer({ children: [new Paragraph({ children: [] })] }) },
    children: [...omslag(), ...inhoudsopgave(), ...lijf],
  }],
});

Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(pos[1], buf);
  // Mapvermeldingen uit de zip halen: Word online weigert soms bestanden die ze bevatten. Lukt het niet, dan is dat geen ramp.
  try { execFileSync("zip", ["-d", pos[1], "*/"], { stdio: "ignore" }); } catch (e) { /* zip niet beschikbaar */ }
  console.log(`Geschreven: ${pos[1]} (${telling})`);
  waarschuwingen.forEach((w) => console.log("Let op: " + w));
}).catch((e) => { console.error("Bouwen mislukt: " + e.message); process.exit(1); });

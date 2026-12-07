(() => {
const D = JSON.parse(document.getElementById("data").textContent);
const h = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const $ = s => document.querySelector(s);
const SLEUTEL = "contractpakket:" + D.dossier.naam + ":" + D.dossier.datum;
const STATUS = [["open","Open"],["bezig","In onderhandeling"],["klaar","Afgerond"],["risico","Risico geaccepteerd"]];
let staat = {};
try { staat = JSON.parse(localStorage.getItem(SLEUTEL)) || {}; } catch (e) { staat = {}; }
const bewaar = () => { try { localStorage.setItem(SLEUTEL, JSON.stringify(staat)); } catch (e) {} };
const st = id => (staat[id] ||= {status: "open", optie: null, notitie: ""});
const afgehandeld = t => ["klaar","risico"].includes(st(t.id).status);
const taak = id => D.taken.find(t => t.id === id);
let gekozen = null, filter = "open", linkFilter = null, subtab = "opties";

/* navigatie */
function toon(tab) {
  document.querySelectorAll(".tabs button").forEach(b => b.setAttribute("aria-selected", b.dataset.tab === tab));
  document.querySelectorAll("main > section").forEach(s => s.hidden = s.id !== tab);
  window.scrollTo(0, 0);
}
document.querySelectorAll(".tabs button").forEach(b => b.addEventListener("click", () => toon(b.dataset.tab)));

/* overzicht */
function overzicht() {
  const k = D.kern || {};
  let strook = "";
  D.partijen.forEach((p, i) => {
    if (i) {
      const l = D.links[i - 1];
      const n = D.taken.filter(t => t.groep !== "kennis" && t.links.includes(l.idx)).length;
      strook += n ? `<button class="schakel gat" data-link="${l.idx}" aria-label="${n} open taken tussen ${h(l.afnemer)} en ${h(l.leverancier)}"><span class="num">${n} ${n === 1 ? "taak" : "taken"}</span></button>`
                  : `<div class="schakel"><span>sluit aan</span></div>`;
    }
    const rol = i === 0 ? "eindklant" : i === D.partijen.length - 1 ? "onderaan de keten" : "levert en neemt af";
    strook += `<div class="partij${p === D.dossier.wij ? " wij" : ""}">${h(p)}<small>${p === D.dossier.wij ? "uw positie" : rol}</small></div>`;
  });
  const nu = D.taken.filter(t => t.groep === "nu").slice(0, 3);
  $("#overzicht").innerHTML = `
    <div class="kern"><div class="wat">Managementsamenvatting</div>
      <div class="kern-in"><h1>${h(k.kernboodschap || "Overzicht van het contractpakket")}</h1><p>${h(k.toelichting || D.dossier.toelichting)}</p></div></div>
    <div class="strook">${strook}</div>
    <p class="strook-uitleg">Een onderbroken lijn betekent dat de afspraken tussen twee partijen niet op elkaar aansluiten. Klik op een aantal om die taken te zien.</p>
    <div class="cijfers">
      <div><b class="num">€ ${h(D.cijfers.bloot)}</b><span>aansprakelijkheid per jaar die ${h(D.dossier.wij)} niet kan verhalen</span></div>
      <div><b class="num">${D.cijfers.ketengaten}</b><span>punten waarop ${h(D.dossier.wij)} meer belooft dan het heeft ingekocht</span></div>
      <div><b class="num">${D.cijfers.onopgelost}</b><span>${D.cijfers.onopgelost === 1 ? "tegenstrijdigheid" : "tegenstrijdigheden"} die het contract zelf niet beslist</span></div>
    </div>
    <h2>Eerst regelen</h2>
    <ul class="eerst">${nu.map(t => `<li><button data-taak="${t.id}"><b>${h(t.actie)}</b><span class="why">${h(t.samenvatting)}</span><span class="wie">met ${h(t.wederpartij)} &rarr;</span></button></li>`).join("")}</ul>
    <p class="voet">${h(D.disclaimer)}</p>`;
  document.querySelectorAll("#overzicht [data-taak]").forEach(b => b.addEventListener("click", () => openTaak(b.dataset.taak)));
  document.querySelectorAll("#overzicht [data-link]").forEach(b => b.addEventListener("click", () => { linkFilter = +b.dataset.link; filter = "alle"; toon("taken"); lijst(); }));
}

/* takenlijst */
const GROEPEN = [["nu","Nu regelen"],["daarna","Daarna"],["kennis","Ter kennisname"]];
function lijst() {
  const werk = D.taken.filter(t => t.groep !== "kennis");
  const klaar = werk.filter(afgehandeld).length;
  const zicht = D.taken.filter(t => (filter === "alle" || (filter === "open" ? !afgehandeld(t) : afgehandeld(t)))
                                  && (linkFilter === null || t.links.includes(linkFilter)));
  const l = linkFilter !== null ? D.links.find(x => x.idx === linkFilter) : null;
  let html = `<div class="lijstkop">
    <div class="voortgang"><span><b class="num">${klaar}</b> van ${werk.length} afgehandeld</span><button class="link" id="mailknop">Open vragen mailen</button></div>
    <div class="meter"><i style="width:${werk.length ? Math.round(100 * klaar / werk.length) : 0}%"></i></div>
    <div class="filters" role="group" aria-label="Filter">
      ${[["open","Open"],["klaar","Afgehandeld"],["alle","Alles"]].map(([k, n]) => `<button data-f="${k}" aria-pressed="${filter === k}">${n}</button>`).join("")}
      ${l ? `<button data-wis aria-pressed="true">${h(l.leverancier)} &times;</button>` : ""}
    </div></div><div id="mail" class="mail" hidden></div>`;
  for (const [g, naam] of GROEPEN) {
    const ts = zicht.filter(t => t.groep === g);
    if (!ts.length) continue;
    html += `<div class="groep">${naam}<span class="num">${ts.length}</span></div>`;
    html += ts.map(t => {
      const s = st(t.id).status;
      return `<button class="taak${afgehandeld(t) ? " afgehandeld" : ""}" data-taak="${t.id}" aria-current="${t.id === gekozen}">
        <span class="vink ${s}" aria-hidden="true">${s === "klaar" ? "&#10003;" : ""}</span>
        <span><b>${h(t.actie)}</b><small>${h(t.onderwerp)}${s === "bezig" ? " · in onderhandeling" : s === "risico" ? " · risico geaccepteerd" : ""}</small></span></button>`;
    }).join("");
  }
  if (!zicht.length) html += `<p class="groep" style="font-weight:400">Geen taken in deze selectie. Kies "Alles" om ook afgehandelde taken te zien.</p>`;
  $("#lijst").innerHTML = html;
  $("#lijst").querySelectorAll("[data-taak]").forEach(b => b.addEventListener("click", () => openTaak(b.dataset.taak)));
  $("#lijst").querySelectorAll("[data-f]").forEach(b => b.addEventListener("click", () => { filter = b.dataset.f; lijst(); }));
  const wis = $("#lijst [data-wis]"); if (wis) wis.addEventListener("click", () => { linkFilter = null; lijst(); });
  $("#mailknop").addEventListener("click", mail);
}

function openTaak(id) {
  gekozen = id; subtab = taak(id).opties.length ? "opties" : "bronnen";
  toon("taken"); lijst(); detail();
  $(".werk").classList.add("open");
}

function detail() {
  const t = taak(gekozen);
  if (!t) return;
  const s = st(t.id);
  const tabs = [["opties", `Oplossingen <span class="zacht num">${t.opties.length}</span>`, t.opties.length],
                ["vraag", `Vraag aan ${h(t.wederpartij)}`, !!t.vraag],
                ["bronnen", `Wat de contracten zeggen <span class="zacht num">${t.bronnen.length}</span>`, true],
                ["analyse", "Analyse", true]].filter(x => x[2]);
  if (!tabs.some(x => x[0] === subtab)) subtab = tabs[0][0];
  let inhoud = "";
  if (subtab === "opties") inhoud = t.opties.map((o, i) => `
    <div class="optie${s.optie === i ? " gekozen" : ""}">
      <div class="optie-kop"><b>${h(o.titel)}</b><button class="kies" data-optie="${i}">${s.optie === i ? "Gekozen route" : "Kies deze route"}</button></div>
      <p>${h(o.toelichting)}</p>
      ${o.tekst ? `<div class="clausule">${h(o.tekst)}</div><div class="acties"><button class="knop" data-kopieer="${h(o.tekst)}">Kopieer tekst</button></div>` : ""}
    </div>`).join("");
  if (subtab === "vraag") inhoud = `<p class="vraagtekst">${h(t.vraag)}</p><div class="acties" style="margin-top:16px">
      <button class="knop" data-kopieer="${h(t.vraag)}">Kopieer vraag</button><button class="knop" id="naarmail">Alle open vragen bundelen</button></div>`;
  if (subtab === "bronnen") inhoud = t.bronnen.map(b => `<div class="bron"><div class="wat">${b.kop ? `<b>${h(b.kop)}</b> · ` : ""}${h(b.titel)}, ${h(b.vindplaats)}
      ${b.ok ? `<span class="ok" title="Letterlijk teruggevonden in de brontekst">&#10003;</span>` : `<span class="nok">niet geverifieerd</span>`}</div><q>${h(b.citaat)}</q></div>`).join("");
  if (subtab === "analyse") inhoud = `<p class="analyse">${h(t.analyse)}</p>${t.eigen ? `<p class="zacht" style="font-size:12.5px;margin-top:14px">Gevonden in de juridische analyse, niet door de automatische vergelijking.</p>` : ""}`;
  $("#detail").innerHTML = `
    <button class="knop terug" id="terug">&larr; Alle taken</button>
    <div class="meta">${h(t.typeLabel)} · ${h(t.onderwerp)} · ${h(t.wederpartij)}</div>
    <h3>${h(t.actie)}</h3>
    <p class="samen">${h(t.samenvatting)}</p>
    <div class="status" role="group" aria-label="Status">${STATUS.map(([k, n]) => `<button data-status="${k}" aria-pressed="${s.status === k}">${n}</button>`).join("")}</div>
    <div class="subtabs" role="tablist">${tabs.map(([k, n]) => `<button role="tab" data-sub="${k}" aria-selected="${subtab === k}">${n}</button>`).join("")}</div>
    <div>${inhoud}</div>
    <div class="notitie"><label for="noti">Notitie <span id="opgeslagen" class="melding"></span></label>
      <textarea id="noti" placeholder="Bijvoorbeeld: besproken met Wolkendek op 12 december, wachten op tegenvoorstel">${h(s.notitie)}</textarea></div>`;
  const d = $("#detail");
  d.querySelectorAll("[data-status]").forEach(b => b.addEventListener("click", () => { s.status = b.dataset.status; bewaar(); lijst(); detail(); }));
  d.querySelectorAll("[data-sub]").forEach(b => b.addEventListener("click", () => { subtab = b.dataset.sub; detail(); }));
  d.querySelectorAll("[data-optie]").forEach(b => b.addEventListener("click", () => {
    const i = +b.dataset.optie; s.optie = s.optie === i ? null : i;
    if (s.optie !== null && s.status === "open") s.status = "bezig";
    bewaar(); lijst(); detail(); }));
  d.querySelectorAll("[data-kopieer]").forEach(b => b.addEventListener("click", () => kopieer(b.dataset.kopieer, b)));
  const nm = $("#naarmail"); if (nm) nm.addEventListener("click", mail);
  $("#terug").addEventListener("click", () => { $(".werk").classList.remove("open"); window.scrollTo(0, 0); });
  let timer;
  $("#noti").addEventListener("input", e => { s.notitie = e.target.value; clearTimeout(timer);
    timer = setTimeout(() => { bewaar(); $("#opgeslagen").textContent = "Opgeslagen"; }, 400); });
}

function kopieer(tekst, knop) {
  const klaar = () => { const o = knop.textContent; knop.textContent = "Gekopieerd"; setTimeout(() => knop.textContent = o, 1400); };
  if (navigator.clipboard) navigator.clipboard.writeText(tekst).then(klaar, () => {});
  else { const t = document.createElement("textarea"); t.value = tekst; document.body.appendChild(t); t.select(); document.execCommand("copy"); t.remove(); klaar(); }
}

function mail() {
  $(".werk").classList.remove("open");
  const open = D.taken.filter(t => t.vraag && !afgehandeld(t) && t.groep !== "kennis");
  const per = {};
  open.forEach(t => (per[t.wederpartij] ||= []).push(t));
  const p = Object.keys(per)[0];
  if (!p) { $("#mail").hidden = false; $("#mail").textContent = "Er zijn geen open vragen meer."; return; }
  const tekst = `Beste ${p},\n\nBij het naast elkaar leggen van onze afspraken zijn ons een aantal punten opgevallen waarover we graag met u in gesprek gaan:\n\n`
    + per[p].map((t, i) => `${i + 1}. ${t.actie}\n${t.vraag}`).join("\n\n")
    + `\n\nKunt u aangeven wanneer u hierop kunt reageren? Dan plannen we een overleg.\n\nMet vriendelijke groet,\n`;
  const m = $("#mail");
  m.hidden = false;
  m.innerHTML = `<label class="zacht" style="font-size:12.5px" for="mailtekst">Concept aan ${h(p)}, ${per[p].length} vragen</label>
    <textarea id="mailtekst">${h(tekst)}</textarea>
    <div class="acties"><button class="knop vol" id="mailkopie">Kopieer mail</button>
    <a href="mailto:?subject=${encodeURIComponent("Afstemming contractafspraken " + D.dossier.wij)}&body=${encodeURIComponent(tekst)}">Open in mailprogramma</a>
    <button class="knop" id="mailsluit">Sluiten</button></div>`;
  $("#mailkopie").addEventListener("click", e => kopieer($("#mailtekst").value, e.target));
  $("#mailsluit").addEventListener("click", () => m.hidden = true);
  m.scrollIntoView({block: "nearest"});
}

/* keten, afspraken, bronnen */
function overige() {
  const k = D.keten;
  $("#keten").innerHTML = `<p class="intro">Per onderwerp wat elke partij naar beneden belooft, en of zij dat naar boven kan verhalen. Bij een tegenstrijdigheid rekent de kaart met de ongunstigste uitkomst.</p>
    <div class="scroll"><table><tr>${k.koppen.map(x => `<th>${h(x)}</th>`).join("")}</tr>
    ${k.rijen.map(r => `<tr><td>${r.taak ? `<button class="link" data-taak="${r.taak}">${h(r.onderwerp)}</button>` : h(r.onderwerp)}</td>
      ${r.cellen.map(c => `<td class="${c.gat ? "gat" : c.zacht ? "zacht" : ""}">${h(c.t)}</td>`).join("")}</tr>`).join("")}</table></div>`;
  $("#afspraken").innerHTML = `<p class="intro">Wat er per relatie geldt na toepassing van de rangorde.</p>` + D.afspraken.map(a => `
    <div class="rel">${h(a.leverancier)} <span>levert aan</span> ${h(a.afnemer)}</div>
    <div class="rangorde">${a.rangorde.volgorde.length > 1 ? `Rangorde: ${a.rangorde.volgorde.map(x => `<b>${h(x)}</b>`).join(" &gt; ")}. ` : ""}
      ${a.rangorde.buiten.map(x => `<span class="let">${h(x)} staat niet in de rangorde.</span> `).join("")}
      ${a.rangorde.onbeslist.map(o => `<span class="let">${h(o)}</span> `).join("")}
      ${a.rangorde.verworpen.map(v => `${h(v)} `).join("")}</div>
    <div class="scroll"><table><tr><th>Onderwerp</th><th>Geldt</th><th>Bron</th><th></th></tr>
      ${a.rijen.map(r => `<tr><td>${h(r.onderwerp)}</td><td>${h(r.geldt)}</td><td class="zacht">${h(r.bron)}</td>
        <td>${r.taak ? `<button class="link" data-taak="${r.taak}">${h(r.status)}</button>` : `<span class="zacht">${h(r.status)}</span>`}</td></tr>`).join("")}</table></div>`).join("");
  const b = D.bronnen;
  $("#bronnen").innerHTML = `<p class="intro"><b class="num">${b.ok}</b> van ${b.totaal} citaten zijn letterlijk teruggevonden in de brontekst.</p>
    <div class="scroll"><table><tr><th>Document</th><th>Datum</th><th>Relatie</th><th>Bestand</th></tr>
    ${b.docs.map(d => `<tr><td>${h(d.titel)}</td><td class="num">${h(d.datum)}</td><td>${h(d.relatie)}</td><td class="zacht">${h(d.bestand)}</td></tr>`).join("")}</table></div>
    ${b.afgewezen.length ? `<h2>Bewust niet opgenomen</h2><p class="intro">Signalen uit de vergelijking die na beoordeling geen taak opleveren.</p>
      ${b.afgewezen.map(a => `<p style="max-width:70ch"><b>${h(a.wat)}</b><br><span class="serif">${h(a.reden)}</span></p>`).join("")}` : ""}
    <p class="voet">${h(D.disclaimer)}</p>`;
  document.querySelectorAll("#keten [data-taak], #afspraken [data-taak]").forEach(x => x.addEventListener("click", () => openTaak(x.dataset.taak)));
}

gekozen = (D.taken.find(t => t.groep === "nu") || D.taken[0]).id;
overzicht(); overige(); lijst(); detail();
$("#teltaken").textContent = D.taken.filter(t => t.groep !== "kennis").length;
})();

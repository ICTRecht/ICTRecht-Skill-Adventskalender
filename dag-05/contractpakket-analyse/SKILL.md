---
name: contractpakket-analyse
description: Analyseert een pakket samenhangende contracten (raamovereenkomst, SOW, SLA, verwerkersovereenkomst, wijzigingen, algemene voorwaarden, en de contracten verderop in de keten). Stelt de rangorde vast, consolideert per onderwerp wat er nu geldt, vindt conflicten, overlappingen, hiaten, definitieverschillen en ontbrekende bijlagen, en laat met een ketenkaart zien waar een partij meer belooft dan zij kan verhalen. Levert een interactief dashboard en/of een pdf-rapport met gecontroleerde citaten. Gebruik deze skill altijd als iemand meerdere contracten tegelijk wil laten vergelijken, wil weten "wat nu de finale afspraken zijn", een back-to-back- of ketenanalyse wil, of vraagt of de afspraken met leverancier en klant op elkaar aansluiten, ook als het woord contractpakket niet valt.
---

# Contractpakketanalyse

Je analyseert een pakket contracten zoals een ervaren contractjurist dat zou doen, maar dan volledig en herleidbaar. Het eindproduct beantwoordt drie vragen:

1. **Welk document gaat voor?** (rangorde)
2. **Wat geldt er nu per onderwerp?** (geconsolideerde afspraken, met conflicten, overlappingen en hiaten)
3. **Waar sluit de keten niet?** (wat een partij naar beneden belooft tegenover wat zij naar boven kan verhalen, in euro's waar dat kan)

Taakverdeling: jij doet het juridische werk (rangorde, extractie, duiding, voorstellen). De scripts doen wat een script beter doet: citaten controleren, vergelijken, rekenen, dekking bewaken en opmaken.

## Harde regels

- **Geen bewering zonder citaat.** Elke bepaling en elke bronverwijzing heeft een letterlijk citaat met vindplaats. `verify_citations.py` moet slagen voordat je verder gaat. Een citaat dat niet gevonden wordt, corrigeer je vanuit de brontekst. Je gaat nooit "ongeveer" citeren.
- **Verzin geen rangorde.** Als geen clausule beslist, is het conflict `onbeslist`. Je inschatting hoort in de toelichting, niet in `paren`.
- **Elke kandidaat wordt beoordeeld.** Wat `compare.py` vindt, krijgt een bevinding of een gemotiveerde afwijzing (`afgewezen`). `compare.py --check` moet slagen.
- **Kijk verder dan het script.** Tekstuele onderwerpen (subverwerkers, audit, IE, vrijwaring) vergelijkt het script niet door de keten heen. Die gaten zoek je zelf. Markeer zulke bevindingen met `"eigen_waarneming": true`.
- **E-mails en verslagen zijn signalen**, geen onderdeel van de rangorde (zie `references/rangorde.md`, punt f).
- Schrijf in het Nederlands, zonder em dashes.

## Werkwijze

### 0. Twee vragen vooraf

Stel ze in één bericht, met de standaard tussen haakjes. Is de gebruiker er niet, ga dan uit van de standaard en zeg dat.

- **Uitvoer:** dashboard, pdf of beide? (beide)
- **Perspectief:** voor welke partij analyseer je? (de partij in het midden van de keten, of anders de partij die de stukken aanlevert). Het perspectief bepaalt de ernst van de bevindingen en de blootstelling in de kerncijfers.

### 1. Inventaris

```bash
python scripts/extract_text.py <werkmap>/tekst <bestanden...>
```

Lees elke tekst helemaal. Vul `dossier`, `documenten` (id, titel, bestand, datum, relatie, `bevat`: de bijlagen die het document zelf is of bevat) en `relaties` (afnemer, leverancier). Meld meteen wat opvalt aan het pakket zelf: ongetekende stukken, ontbrekende versies, een scan zonder tekst.

### 2. Rangorde

Volg `references/rangorde.md`. Vul per relatie `rangorde.paren`, `onbeslist` en `verworpen`, met een citaat bij elke stap.

### 3. Bepalingen extraheren

Gebruik de onderwerpen uit `references/onderwerpen.json` en stel voor elk document per onderwerp de vraag: wat staat hier? Normaliseer de waarde naar de eenheid van het onderwerp en zet de nuance in `waarde_tekst`:

- **Termijnen in uren of dagen.** Werkdagen omrekenen en in `waarde_tekst` vermelden. "Onverwijld" of "zonder onredelijke vertraging" zonder getal: `waarde: null` en de formulering in `waarde_tekst`.
- **Aansprakelijkheid in euro's per jaar.** Alleen een limiet per gebeurtenis: die waarde nemen en dat vermelden. Een limiet gelijk aan het verzekerde bedrag of aan de vergoeding: omrekenen als dat kan, anders `null` met uitleg.
- **Beschikbaarheid in procenten.** Meetperiode en inspanning of resultaat in `waarde_tekst`.
- **Continuïteit in maanden die de afnemer zeker heeft.** Bij een vaste looptijd zonder opzegmogelijkheid is dat de looptijd, bij een opzegbare overeenkomst de opzegtermijn.
- **Onbepaalde tijd:** `"onbeperkt": true`.
- **Definities:** `onderwerp: "definitie"`, `term`, en de kern van de definitie als `waarde`.

Extraheer uit een wijzigingsdocument alleen wat het wijzigt. Neem ook bepalingen uit verworpen documenten op, zodat de bevinding ernaar kan verwijzen. Het script laat ze buiten de vergelijking.

### 4. Controleren en vergelijken

```bash
python scripts/verify_citations.py analyse.json <werkmap>/tekst --write
python scripts/compare.py analyse.json --tekst <werkmap>/tekst --write
```

`compare.py` toont de kandidaten: verschillen binnen een relatie, definitieverschillen, hiaten in kernonderwerpen, verwijzingen naar ontbrekende bijlagen en ketengaten, plus de ongedekte aansprakelijkheid per partij.

### 5. Bevindingen schrijven

Per kandidaat schrijf je een bevinding of een afwijzing. Eén bevinding mag meerdere kandidaten dekken (bijvoorbeeld een hiaat en het ketengat dat eruit volgt). Velden:

| Veld | Inhoud |
|---|---|
| `type` | `conflict_onopgelost`, `conflict_opgelost`, `overlap`, `hiaat`, `ketengat`, `definitie`, `verwijzing` |
| `onderwerp`, `term`, `relatie` | zoals bij de kandidaat; `relatie` weglaten bij een ketengat |
| `ernst` | `hoog`, `midden` of `laag`, gezien vanuit het perspectief |
| `titel` | de bevinding in maximaal acht woorden, liefst met het getal erin |
| `samenvatting` | één zin die een bestuurder begrijpt |
| `analyse` | waarom dit zo is, wat de gevolgen zijn, welke regel meespeelt |
| `bepalingen`, `bronnen` | id's van bepalingen en extra citaten (bijvoorbeeld een rangordeclausule) |
| `actie` | de taak in de gebiedende wijs, maximaal acht woorden ("Dicht het aansprakelijkheidsgat van € 1 miljoen"); bij `conflict_opgelost` en `overlap` zonder actie: "Geen actie: ..." |
| `wederpartij` | met wie de actie besproken moet worden |
| `opties` | twee of drie routes om het op te lossen, elk met `titel`, `toelichting` (wat het oplevert en wat het kost) en waar mogelijk `tekst` (de nieuwe clausule, klaar om te plakken). Varieer echt: heronderhandelen, aan de andere kant van de keten aanpassen, of het risico accepteren en afdekken. Weglaten bij bevindingen zonder actie |
| `vraag_wederpartij` | een vraag die je zo kunt mailen; leeg bij `conflict_opgelost` en `overlap` zonder actie |
| `kandidaten` | de sleutels uit compare.py |

**Verschil tussen typen.** Een `verschil` dat de rangorde beslist, is `conflict_opgelost`. Benoem dan wel of de uitkomst nadelig is. Als bepalingen elkaar niet tegenspreken omdat ze een eigen reikwijdte hebben en naast elkaar gelden, is het `overlap`.

Verwijs in teksten niet naar bevinding-id's (F05): die ziet de gebruiker niet. Verwijs naar de andere taak bij naam.

Schrijf daarna de `managementsamenvatting` (bovenaan de analyse, naast `dossier`):

- `kernboodschap`: één zin die een bestuurder onthoudt. Zeg wat er aan de hand is, niet waar de analyse over gaat. Goed: "Noviqo belooft de gemeente op vijf punten meer dan het zelf bij Wolkendek heeft ingekocht." Fout: "Deze analyse brengt de risico's in het contractpakket in kaart."
- `toelichting`: twee of drie zinnen. Eerst het grootste risico met het bedrag, dan de rest in één zin.

Draai daarna opnieuw:

```bash
python scripts/verify_citations.py analyse.json <werkmap>/tekst --write
python scripts/compare.py analyse.json --tekst <werkmap>/tekst --write --check
```

Beide moeten slagen.

### 6. Uitvoer

```bash
python scripts/render.py analyse.json --uit <uitmap> --formaat beide [--vorige vorige-analyse.json]
```

Dit levert twee bestanden op:

- **`contractanalyse-dashboard.html`**, een werkdossier met tabbladen:
  - **Overzicht:** de managementsamenvatting, een ketenstrook waarin elke schakel die niet aansluit aanklikbaar is, en de eerste drie taken.
  - **Taken:** een takenlijst, gegroepeerd in "nu regelen", "daarna" en "ter kennisname". Per taak kun je de status zetten, een route kiezen, clausuletekst kopiëren, de bronnen bekijken en een notitie maken. Een knop bundelt alle open vragen in een concept-mail per wederpartij.
  - **Keten, Afspraken en Bronnen:** naslag.

  De status, de gekozen route en de notities blijven in de browser bewaard. Werkt ook op mobiel.
- **`contractanalyse-rapport.pdf`**: omslag, managementsamenvatting op één pagina, actielijst, ketenkaart, rangorde, afspraken, de taken met routes en citaten, en de bronnen. Met `--vorige` komt er een paragraaf bij met wat er sinds de vorige analyse nieuw is of is vervallen.

De opmaak staat in `assets/` (dashboard.css, dashboard.js, stijl.css voor de pdf) en volgt de ICTRecht-huisstijl: egale okergele vlakken, petrol voor accenten, Montserrat en Pridi.

Lever beide op. Noem in je antwoord de drie zwaarste bevindingen in één zin elk en het bedrag aan ongedekte aansprakelijkheid. Herhaal de rest van het rapport niet.

## Testdossier

`testdossier/` bevat acht fictieve contracten (Gemeente Lindewoude, Noviqo, Wolkendek, Vaultline) met tien ingebouwde gebreken, de antwoordsleutel `verwachting.json` en een voorbeeldanalyse `analyse.json`, die ook als voorbeeld van het formaat dient. Na een wijziging aan deze skill controleer je met:

```bash
python scripts/eval.py <jouw-analyse.json> testdossier/verwachting.json
```

Een goede analyse vindt tien van de tien gebreken, plus het subverwerkersgat dat niet in de sleutel staat.

## Afhankelijkheden

Python 3.10+, `weasyprint` (pdf), `pdftotext` (poppler) voor pdf-invoer, `pandoc` of `python-docx` voor Word-invoer. Fonts: Montserrat en Pridi, met Verdana en Georgia als terugval.

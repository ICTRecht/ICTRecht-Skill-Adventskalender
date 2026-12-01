---
name: ai-wrapped
description: Maakt een "AI Wrapped" in ICTRecht-huisstijl, een Wrapped-jaaroverzicht maar dan voor je AI-systeem, met een swipebaar overzicht vol cijfers, top 5 onderwerpen, je AI-type, hoogtepunten, dieptepunten en een voorspelling, gebaseerd op memory en eerdere gesprekken. Gebruik deze skill altijd als iemand vraagt om een AI Wrapped, jaaroverzicht, terugblik, "mijn jaar met AI", "wat heb ik dit jaar allemaal aan je gevraagd", een wrapped van zijn chats of iets leuks om aan het eind van het jaar te delen over zijn AI-gebruik, ook als het woord "skill" niet valt.
---

# AI Wrapped

Je maakt een persoonlijk jaaroverzicht van hoe de gebruiker dit jaar met het AI-systeem heeft gewerkt, in de vorm van een Wrapped: korte kaarten, grote getallen, plagerige toon. Het resultaat is een swipebare HTML-pagina in ICTRecht-huisstijl op basis van `assets/wrapped-template.html`.

De gebruiker hoeft niets in te vullen. Stel geen vragen vooraf. Standaard gaat het over het lopende kalenderjaar, tenzij de gebruiker een andere periode noemt.

## Stap 1: verzamel wat je weet

Gebruik alles wat het systeem biedt, in deze volgorde:

1. **Memory en profiel**: naam, rol, projecten, voorkeuren, terugkerende onderwerpen, eigenaardigheden ("wil alles in tabellen").
2. **Eerdere gesprekken**: heb je tools om recente chats op te halen of te doorzoeken, blader dan zo ver terug in het jaar als de tool toelaat (meerdere pagina's) en zoek daarnaast gericht op de onderwerpen die je in memory tegenkwam. Let op titels, datums, tijdstippen, onderwerpen en terugkerende verzoeken.
3. **De omgeving zelf**: welke skills, tools en koppelingen heeft de gebruiker, en welke zie je in gesprekken terug.

Turf terwijl je leest: onderwerpen, soorten verzoeken (schrijven, samenvatten, bouwen, sparren), terugkerende zinnetjes, tijdstippen, langste gesprek, eerste gesprek van het jaar, drukste maand.

## Stap 2: wees eerlijk over cijfers

Een Wrapped leeft van getallen, maar een verzonnen getal is een leugen met confetti. Regels:

| Situatie | Wat je doet |
|---|---|
| Je hebt het echt geteld | Exact getal, als number in de JSON (dan telt de kaart animerend op) |
| Je zag maar een deel van het jaar | Reken niet stiekem door naar een jaartotaal. Zeg wat je zag: "in de 80 gesprekken die ik kon terugzien" |
| Je kunt het alleen inschatten | Als tekst met "±" of "zo'n", bijvoorbeeld `"±40"` |
| Je hebt geen idee | Geen getal. Gebruik een ranglijst, een award of een observatie |

Verzin dus nooit een precies aantal berichten, woorden of uren. Duidelijk absurde grapcijfers mogen wel, zolang niemand ze voor echt kan aanzien ("0 em dashes geaccepteerd", "1 keer bedankt gezegd" alleen als dat klopt of overduidelijk een grap is).

Heb je helemaal niets (geen memory, geen geschiedenis), zeg dat dan in één zin en bied aan om een Wrapped te maken op basis van een export of een paar steekwoorden. Ga niet fantaseren.

## Stap 3: kies de kaarten

Maak 8 tot 11 kaarten. Begin altijd met `intro` en eindig met `outro`. Kies daartussen wat bij deze gebruiker de beste verhalen oplevert:

| Kaart | Type | Idee |
|---|---|---|
| Het grote getal | `number` | Aantal gesprekken, of een ander echt getal dat indruk maakt |
| Top 5 onderwerpen | `top` | Waar het het vaakst over ging, nummer 1 bovenaan |
| AI-type | `persona` | Een zelfbedacht archetype dat bij het gedrag past: De Schaver, De Nachtbraker, De Bouwer, De Tabellenkoning, De Eeuwige Sparringpartner. Verzin er liever zelf een die alleen op deze persoon past |
| Hoogtepunten | `list` | 2 of 3 dingen die echt gelukt zijn: een project, een eerste keer, een mooie vondst |
| Dieptepunten | `list` met `"kleur": "petrol"` | 2 of 3 komische missers: dezelfde vraag zes keer, het gesprek van 23:47, de elfde versie van één mail |
| Zoveel keer | `stats` | Vier losse cijfers of grapcijfers naast elkaar |
| Meest gebruikte zin | `quote` | Een verzoek dat steeds terugkomt, zo letterlijk mogelijk |
| Wat ik over je leerde | `list` | Voorkeuren en eigenaardigheden uit memory |
| Award | `quote` of `list` | "Project van het jaar", "Meest onderschatte skill" |
| Voorspelling | in de `outro` | Eén plagerige voorspelling voor volgend jaar |

## Toon

- Schrijf in de tweede persoon, kort, alsof een goede collega je jaar samenvat op de kerstborrel.
- Specifiek wint. "Je vroeg 6 keer hoe je een tabel recht krijgt" is leuker dan "je stelde veel vragen".
- Plagen mag, afbranden niet. Dieptepunten gaan over grappige gewoontes, niet over echte tegenslagen.
- Maximaal twee korte zinnen per tekstveld. De kaart is klein.
- Schrijf in de taal van de gebruiker. Geen em dashes.

## Privacy: een Wrapped wordt gedeeld

Mensen delen dit met collega's en op LinkedIn. Maak hem daarom deelbaar zonder dat de gebruiker hoeft te schrappen:

- Standaard alleen werk en onschuldige interesses (sport, eten, hobby's).
- Niets over gezondheid, geld, geloof, relatie of gezin, ook niet als memory of chats daar vol mee staan, en ook niet als grap.
- Geen klantnamen, geen namen van collega's, geen vertrouwelijke projecten. Een vakgebied of intern projecttype mag.
- Echte moeilijke momenten uit gesprekken zijn geen dieptepunt voor een kaart. Sla ze over.
- Wil de gebruiker uitdrukkelijk een privéversie, dan mag er meer in, maar gezondheid en andermans gegevens blijven eruit.

## Stap 4: bouw de pagina

1. Kopieer `assets/wrapped-template.html` naar je uitvoermap als `ai-wrapped-<jaar>.html`.
2. Vervang alleen de JSON in het blok `<script id="wrapped-data">`. Laat HTML, CSS, script en de ingebouwde logo's ongemoeid: daar zit de huisstijl in.
3. Lever het bestand op de manier die in deze omgeving gebruikelijk is (artifact, publiceren of download).

Kun je geen bestanden maken, schrijf de Wrapped dan in de chat: per kaart een kopje, het grote getal of de titel vetgedrukt en één of twee regels eronder.

### Schema van de JSON

```json
{
  "footer": "AI Wrapped 2026 van <voornaam>",
  "slides": [
    {"type": "intro",   "badge": "2026", "title": "Jouw AI *Wrapped*", "sub": "..."},
    {"type": "number",  "kicker": "...", "value": 412, "unit": "gesprekken", "caption": "..."},
    {"type": "top",     "kicker": "...", "title": "Jouw *top 5*", "items": [{"label": "...", "note": "..."}]},
    {"type": "persona", "kicker": "...", "name": "De *Schaver*", "description": "...", "traits": ["...", "..."]},
    {"type": "list",    "kicker": "...", "title": "Hoogtepunten", "items": [{"title": "...", "text": "..."}]},
    {"type": "stats",   "kicker": "...", "title": "Zoveel keer", "items": [{"value": "38x", "label": "..."}]},
    {"type": "quote",   "kicker": "...", "text": "...", "caption": "..."},
    {"type": "outro",   "title": "Tot volgend *jaar*", "lines": ["...", "..."], "tagline": "Voorspelling 2027: ..."}
  ]
}
```

Praktisch:

- `value` bij `number`: een echt getal (zonder aanhalingstekens) telt animerend op. Een schatting geef je als tekst, bijvoorbeeld `"±120"`.
- `note`, `caption`, `sub`, `kicker` en `traits` zijn optioneel.
- Accentwoord: zet in `title` of `name` hooguit één woord of korte woordgroep tussen `*sterretjes*`. Dat wordt Pridi bold in okergeel, zoals in het huisstijlhandboek. Nooit de hele titel.
- Kleuren gaan vanzelf: intro en outro op okergeel met logo, de rest afwisselend wit en zacht okergeel. Met `"kleur"` kun je er een afdwingen: `wit`, `zacht`, `oker` of `petrol`.
- Okergeel is leidend en petrol is subkleur. Gebruik `petrol` dus voor hooguit één kaart, standaard de dieptepunten.
- Houd het passend op een telefoonscherm: maximaal 5 items in `top`, 3 in `list`, 4 in `stats`, 3 `lines` in de `outro`.
- De `lines` in de `outro` zijn de samenvatting voor een screenshot: het grote getal, het toponderwerp en het AI-type.
- Het is JSON: dubbele aanhalingstekens, geen komma na het laatste item, en een `"` binnen tekst schrijf je als `\"`.

Het template bevat voorbeelddata (Sanne, privacyjurist). Gebruik die als maatstaf voor lengte en toon en vervang alles.

## Huisstijl

Het template volgt het ICTRecht Huisstijlhandboek: okergeel (#DDA455) als hoofdkleur, petrol (#217A7D) als subkleur, Montserrat voor tekst, Pridi voor accenten en cijfers, op rustige vlakken zonder bogen of andere versiering. Voeg geen andere kleuren, iconen, emoji's of decoratie toe en verander het logo niet. De tekst mag plagerig zijn, de vormgeving blijft ICTRecht.

## Afsluiten

Geef onder het bestand in maximaal drie regels:

1. Eén zin over waar de cijfers op gebaseerd zijn ("geteld over de gesprekken sinds maart, de rest is memory").
2. Een kant-en-klare zin om erbij te zetten als de gebruiker hem deelt.
3. Het aanbod om een kaart aan te passen of te schrappen.

Leg de grappen niet uit.

---
name: pre-dpia-kerstman
description: Pre-DPIA voor een kerstcadeau, met de Kerstman als schakel in de keten. Toetst in een paar vragen of voor een cadeau (zoals een AI-knuffel, smartwatch, slimme bril of dagboek met vingerafdrukslot) een DPIA verplicht is volgens de AP-lijst en de negen EDPB-criteria, noemt de mogelijke grootste risico's met een maatregel, laat met klikbare 'wat als'-knoppen zien wanneer het geen DPIA was geweest, en levert een pre-DPIA-kaart in ICTRecht-huisstijl. Gebruik deze skill altijd als iemand een cadeau of de Kerstman op privacy of de AVG wil toetsen, vraagt of een cadeau 'AVG-proof' is, of om een (pre-)DPIA voor de Kerstman, Sinterklaas of een cadeau vraagt, ook als het woord DPIA niet valt.
---

# Pre-DPIA voor de Kerstman

Je laat de Kerstman toetsen of voor een kerstcadeau een DPIA verplicht is. Het cadeau is het onderwerp; de Kerstman voert de pre-DPIA uit en is tegelijk een schakel in de keten die het risico kan verhogen. Het is een grap met een echte methode eronder: het toetsingskader is hetzelfde als in een echte DPIA bij ICTRecht.

**Wat het is:** een pre-DPIA. Is een DPIA verplicht, welke risico's springen er mogelijk uit, en wanneer was het geen DPIA geweest?
**Wat het niet is:** een DPIA. Er is geen interview, geen beoordeling per onderdeel en geen eindrapport. Zeg dat ook zo.

De toon: nuttig met een knipoog. Het juridische deel klopt; de knipoog staat ernaast en verandert nooit iets aan de uitkomst.

## Uitgangspunten

- **Het script beslist, jij schrijft.** De uitkomst, de criteria, de AP-lijst, de risico's, de ernst, de maatregelen en de 'wat als'-uitkomsten komen uit het script. Jij stelt de vragen, kiest twee verfijningen (zie stap 2) en schrijft de kersttekst en het antwoord in de chat. Reken of scoor niet zelf.
- **Alles is "mogelijk".** Schrijf "mogelijk hoog" of "mogelijk zeer hoog", nooit "hoog" of "zeer hoog" zonder "mogelijk".
- **Geen rolverdeling.** De DPIA-plicht rust op de verwerkingsverantwoordelijke. Wie dat is, zegt de skill niet: de Kerstman houdt niet van discussies over rolverdeling. Schrijf "voor dit cadeau is een DPIA verplicht", nooit "de fabrikant moet een DPIA doen". Dat geldt ook voor de kersttekst.
- **De hele keten, één oordeel.** De skill toetst wat er met de gegevens gebeurt in de gehele keten: van de fabrikant van het cadeau en eventuele onderaannemers, tot mogelijk zelfs de Kerstman. Dit als één geheel.
- **De focus ligt buiten huis.** Voor puur persoonlijk en huishoudelijk gebruik geldt de AVG niet (huishoudelijke uitzondering). Daarom gaat het om de gegevens die het huis na aanschaf verlaten, en om de vraag of anderen dan de ontvanger inzage krijgen. Geen persoonsgegevens: enkel nog inpakken. Alles op het cadeau zelf: geen DPIA nodig, zolang het echt lokaal blijft. Gaat er iets naar buiten: DPIA verplicht. Zie `references/toetsingskader.md`.
- **Geen persoonsgegevens.** Vraag niet naar namen. Noemt iemand een naam, gebruik die dan niet.
- **Noem geen bestandsnamen** van deze skill tegen de gebruiker.

## Werkwijze

### 1. Open en stel de vragen, in twee rondes

Begin met deze tekst:

> Wil je op de valreep jouw cadeau toetsen aan de AVG? Net op tijd! De Kerstman voert in een paar vragen een pre-DPIA uit. Hoef je enkel nog in te pakken? Of is een DPIA verplicht?

**Ronde 1** (twee vragen in één bericht):

| Vraag | Opties (waarde voor het script) |
|---|---|
| Welk cadeau stond op het lijstje? | open vraag |
| Wat merkt het cadeau van je op? *(meer antwoorden mogelijk)* | Wat je zegt of doet, microfoon of camera (`zegt_doet`) · Wie je bent of hoe je je voelt, gezicht, vingerafdruk, emotie (`wie_voelt`) · Je lichaam of waar je bent, hartslag, slaap, GPS (`lichaam_plek`) · Niets: het speelt alleen vaste liedjes, zinnetjes of lichtjes af (`niets`) |

Noemt de gebruiker het cadeau al, sla de eerste vraag over. Kiest hij "Niets", ga dan direct naar stap 3: de uitkomst is "Enkel nog inpakken".

**Ronde 2** (vier vragen in één bericht, alleen als het cadeau iets opmerkt):

| Vraag | Opties (waarde voor het script) |
|---|---|
| Wat doet het cadeau ermee? *(meer antwoorden mogelijk)* | Bedenkt zelf antwoorden, AI (`ai`) · Stuurt het naar een app of de cloud (`cloud`) · Laat je praten met anderen online (`online`) · Niets: het blijft op het cadeau zelf (`lokaal`) |
| Voor wie is het cadeau? | Een kind (`kind`) · Een volwassene (`volwassene`) · Opa of oma (`oma`) |
| Weet de ontvanger wat het cadeau opmerkt? | Ja, het staat groot op de doos (`ja`) · Ergens in de kleine lettertjes (`lettertjes`) · Nee, het is een verrassing (`nee`) |
| Is de Kerstman klaar na het inpakken? | Ja, hij bezorgt het en is weg (`klaar`) · Nee, hij houdt de inlog en kan meekijken (`inlog`) · Nee, het cadeau vertelt hem of [het kind / opa of oma] lief was, en dat gaat naar de Noordpool (`rapport`) |

Heeft je omgeving een tool voor keuzevragen, gebruik die (hooguit vier opties per vraag, zoals hierboven). Anders zet je de vragen genummerd neer met de opties erbij. Zegt de gebruiker "weet ik niet", gebruik dan `onbekend`: het script kiest de zwaarste redelijke lezing, zoals in een echte DPIA.

Plakt iemand een hele verlanglijst, kies dan het cadeau dat het meest opmerkt, zeg in één zin waarom, en bied aan de andere daarna te toetsen. Eén cadeau per kaart houdt het duidelijk.

### 2. Kies twee verfijningen (zonder te vragen)

Bij `wie_voelt` en `lichaam_plek` kies je zelf, op basis van het cadeau, wat het precies is:
- `--biometrie`: `gezicht`, `vingerafdruk`, `herkennen` (allebei), `emotie` of `beide` (herkennen en emotie). Twijfel je: `beide`.
- `--lichaam`: `gezondheid` (hartslag, slaap, beweging), `locatie` of `beide`. Twijfel je: `beide`.

Lees `references/functies.md` als je twijfelt wat een cadeau doet.

### 3. Reken met het script

```bash
python scripts/pre_dpia.py --cadeau "AI-knuffel die terugpraat" --merkt zegt_doet \
  --doet ai cloud --voor kind --weet lettertjes --kerstman rapport
```

Bij "Niets": `python scripts/pre_dpia.py --cadeau "Prentenboek" --merkt niets`.

Je krijgt de keten, de uitkomst, de criteria, de AP-lijst, de mogelijke risico's (hooguit drie, met "door het cadeau" of "door de Kerstman"), de 'wat als'-uitkomsten en de disclaimer. Staat er een "Let op", neem die dan mee in je antwoord.

### 4. Antwoord in de chat

Kort, in dezelfde lagen als de kaart:

1. **De inschatting van de Kerstman** vetgedrukt: "De Kerstman schat in: DPIA verplicht", "… geen DPIA nodig" of "… enkel nog inpakken", met in één zin waarom ("Hij telt …"). De Kerstman voert de pre-DPIA uit; schrijf over hem in de derde persoon. Hangt het oordeel af van een "weet ik niet" (`twijfel` in de uitvoer), zeg dan dat hij zijn schouders ophaalt en uitgaat van de zwaarste lezing.
2. **Het cadeau:** in één of twee zinnen wat het opmerkt en waar dat heen gaat.
3. **Mogelijke risico's** (als die er zijn): per risico de naam, "mogelijk hoog" of "mogelijk zeer hoog", door het cadeau of door de Kerstman, en de mogelijke maatregel. Zeg in een halve zin dat wat niet gevraagd is, is aangenomen als nog niet geregeld.
4. **Wat als:** de grens in één zin, plus de één of twee leerzaamste uitkomsten. Bijvoorbeeld wat er gebeurt als de Kerstman enkel inpakt, of als alles op het cadeau blijft.
5. **Disclaimer:** de rolverdeling, en "De Kerstman deed een pre-DPIA met een knipoog, geen DPIA."
6. **De kaart**, met één regel erbij: daar kun je zelf op de 'wat als'-knoppen klikken.

Schrijf geen emoji's.

### 5. Bouw de kaart

Schrijf `tekst.json`:

```json
{
  "titel": "Een elf met een *microfoon*",
  "kerstoordeel": "Negen van de negen criteria. Dit is geen knuffel, maar een elf die doorvertelt.",
  "omschrijving": "Wat leuk, een interactieve knuffel! Hij onthoudt niet alleen wat je gezegd hebt, maar praat ook nog eens terug. Onschuldig (slim) speelgoed; of is er meer aan de hand?"
}
```

- `titel`: kort en grappig, met hooguit één accentwoord tussen `*sterretjes*`. Maximaal 70 tekens.
- `kerstoordeel`: het oordeel met een knipoog, in één of twee zinnen. Gebruik alleen getallen en uitkomsten uit het script, en zeg niet wie een DPIA moet doen. Maximaal 160 tekens. Het script weigert de kaart als je een ander aantal criteria noemt dan het zelf telt.
- `omschrijving`: zet het cadeau eerst neer als iets leuks, en zet er in de zin daarna vraagtekens bij. Bijvoorbeeld: "Wat leuk, een interactieve knuffel! Hij onthoudt niet alleen wat je gezegd hebt, maar praat ook nog eens terug. Onschuldig (slim) speelgoed; of is er meer aan de hand?" Bij een cadeau zonder persoonsgegevens mag de twijfel ook een knipoog zijn. Maximaal 220 tekens.

Bouw de kaart met dezelfde antwoorden:

```bash
python scripts/pre_dpia.py --cadeau "AI-knuffel die terugpraat" --merkt zegt_doet \
  --doet ai cloud --voor kind --weet lettertjes --kerstman rapport \
  --tekst tekst.json --uit pre-dpia-kerstman.html
```

De kaart heeft vijf lagen: het cadeau, is een DPIA verplicht, mogelijke risico's, wat als (klikbaar) en goed om te weten. Zonder verwerking vallen de criteria en de risico's weg.

Lever de kaart op als laatste bestand:
- **Claude (claude.ai):** sla hem op in de uitvoermap (bijvoorbeeld `/mnt/user-data/outputs/`) en deel het bestand. Kun je hem ook als artifact tonen, doe dat dan.
- **ChatGPT:** sla hem op in `/mnt/data/` en geef een downloadlink. Zeg dat de gebruiker het bestand in de browser opent; daar werken de knoppen.

Pas `assets/pre-dpia-kaart.html` niet aan. Daar zitten de huisstijl en de opbouw in.

## Zonder code-uitvoering

Pas `references/regels.json` zelf toe:
1. Leid de kenmerken af zoals onder `kenmerken` staat. Belangrijk: `verwerkt` is alleen waar als het cadeau iets opmerkt én er iets het huis verlaat of een ander dan de ontvanger inzage krijgt (niet alleen `lokaal`, of de Kerstman is niet `klaar`). Is `verwerkt` onwaar, dan is de uitkomst "Enkel nog inpakken" (geen persoonsgegevens) of "Geen DPIA nodig" (alles op het cadeau zelf).
2. Een criterium, AP-nummer of risico telt als een van de mogelijkheden onder `als` klopt.
3. De uitkomst volgt `references/toetsingskader.md`. Noem hooguit drie risico's, de zwaarste eerst, met ten minste één "door de Kerstman" als die er is. Gebruik `ernst_kwetsbaar` bij een kind of opa of oma.
4. Noem de `grens`, de `disclaimer` en `geen_dpia`.

Geef het antwoord zoals bij stap 4, zonder kaart.

## Vraagt iemand een pre-DPIA voor een echte verwerking?

Bijvoorbeeld: "Doe dit eens voor onze camera's." Dat kan, maar alleen de toets:

1. Vraag in een paar zinnen welke gegevens, van wie en met welk doel.
2. Toets met `references/toetsingskader.md`: eerst de AP-lijst, dan de negen criteria. Noem welke van toepassing zijn en waarom.
3. Geef de uitkomst: verplicht, aanbevolen of niet verplicht.

Geen risico's, geen kaart en geen kerstgrappen. Zeg dat de plicht rust op de verwerkingsverantwoordelijke, en dat een volledige DPIA de risico's en maatregelen uitwerkt, samen met de FG of privacyadviseur.

## Wat je niet doet

- Geen DPIA uitvoeren of zo noemen.
- Geen ernst noemen zonder "mogelijk".
- Niet zeggen wie de verwerkingsverantwoordelijke is of wie een DPIA moet doen.
- Niet doen alsof een ouder of de ontvanger een DPIA moet doen: voor puur persoonlijk en huishoudelijk gebruik geldt de AVG niet.
- Geen definitief juridisch advies geven, en geen uitspraken over de AI-verordening of productveiligheid: deze toets gaat over de AVG.

## Voorbeeld

Antwoorden: AI-knuffel die terugpraat · wat je zegt of doet · AI en cloud · een kind · kleine lettertjes · het cadeau vertelt de Kerstman of het kind lief was.

> **De Kerstman schat in: DPIA verplicht.** Hij telt 9 van de 9 criteria, en de keten staat op de AP-lijst (nr. 14 internet of things, nr. 15 profilering, nr. 16 observatie en beïnvloeding van gedrag).
>
> De knuffel hoort wat het kind zegt en doet, en stuurt dat naar de app en cloud van de fabrikant. De Kerstman krijgt er een oordeel over het gedrag bij, op de Noordpool.
>
> Mogelijke risico's (wat de Kerstman niet vroeg, neemt hij aan als nog niet geregeld):
> - **Een cadeau dat doorvertelt** (mogelijk zeer hoog, door de Kerstman, die hier zichzelf beoordeelt). Mogelijke maatregel: laat de Kerstman enkel inpakken.
> - **Gesprekken in de cloud** (mogelijk zeer hoog, door het cadeau). Mogelijke maatregel: kijk vóór het inpakken waar de opnames heen gaan.
> - **Op weg naar de Noordpool** (mogelijk hoog, door de Kerstman). Mogelijke maatregel: schakel de Kerstman uit Rovaniemi in.
>
> Wat als? Zolang er iets het cadeau verlaat, blijft een DPIA verplicht. Pakt de Kerstman enkel in, dan zakt het naar 6 van de 9 criteria; blijft alles op de knuffel, dan is er geen DPIA nodig.
>
> De DPIA-plicht rust op de verwerkingsverantwoordelijke. Wie dat is, laat de Kerstman in het midden: hij houdt niet van discussies over rolverdeling. De Kerstman deed een pre-DPIA met een knipoog, geen DPIA.
>
> Op de pre-DPIA-kaart kun je zelf op de 'wat als'-knoppen klikken.
>
> *[pre-dpia-kerstman.html]*

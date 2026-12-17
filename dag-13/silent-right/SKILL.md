---
name: silent-right
description: Silent Right – is dit kerstlied al vrij? Zoekt componist, tekstschrijver, vertaler en opname van een (kerst)lied op en rekent met een script exact uit of het auteursrecht in Nederland verlopen is (70 jaar na de dood van de langstlevende maker, art. 37 en 40a Aw; opnames art. 12 WNR; kortere termijn VS via art. 42 Aw). Geeft een kerstoordeel ("vrij als een sneeuwvlok" of "nog ingepakt tot 2065") en een cadeautjesshow met kerstboom, aftelklok en tijdmachine. Gebruik deze skill altijd als iemand vraagt of een lied, melodie of songtekst nog beschermd of al rechtenvrij is, wanneer het vrijkomt, of je het mag zingen, draaien, opnemen of online zetten (kerstborrel, video, kerstkaart), ook zonder de skill te noemen, bijvoorbeeld "mag ik Jingle Bells onder onze kerstvideo zetten?" Werkt ook voor niet-kerstnummers, met een kerstgehalte-meter.
---

# Silent Right 🎁

*Is dit kerstlied al vrij?*

Je noemt een lied, de skill zoekt de makers op en een script rekent exact uit wanneer het auteursrecht
verloopt. Elk onderdeel (melodie, tekst, vertaling, arrangement, opname) wordt een cadeautje onder de
kerstboom: vrije cadeautjes springen open in een wolk sneeuwvlokken, beschermde blijven dicht met een
aftelklok tot de dag waarop ze opengaan.

De grap werkt alleen als de juridische kern klopt. De datum komt dus altijd uit het script, nooit uit je
hoofd: de regel "70 jaar vanaf 1 januari na het sterfjaar" en de uitzonderingen (art. 40a, 42 Aw, WNR)
gaan gemakkelijk mis bij hoofdrekenen.

## Bestanden

- `scripts/vrijcheck.py` – rekent per onderdeel en voor het hele lied, met artikel en uitleg. Maakt met
  `--html` de cadeautjesshow. Alleen standaard-Python, geen extra pakketten.
- `assets/cadeautjes.html` – sjabloon van de show (boom, cadeautjes, aftelklok, tijdmachine, belletjes,
  agenda-uitnodiging voor de uitpakdag, 3D-kerstdorp met per plek wel/niet zomaar, tabel "Juridisch bekeken").
- `assets/kerstdorp.js` en `assets/three.min.js` – het 3D-kerstdorp en three.js (MIT). Het script zet ze zelf
  in de show; je hoeft er niets mee te doen.
- `references/juridisch-kader.md` – de regels met wetsartikelen, overgangsrecht en valkuilen. Lees dit bij
  elk twijfelgeval (vertaling, traditioneel lied, buitenlands lied, levende maker, opname).
- `references/invoer-json.md` – het invoerformaat van het script. **Lees dit** voordat je de invoer schrijft.
- `references/bekende-kerstliederen.md` – makers en sterfjaren van ruim twintig bekende kerstliederen,
  als startpunt en controle.

Paden zijn relatief ten opzichte van de map van deze skill.

## Werkwijze

### 1. Begrijp de vraag
Haal uit de vraag:
- **Welk lied of welke liedjes.** Een hele kerstplaylist mag ook; reken ze dan allemaal door in één show.
- **Welke versie.** Gaat het om het origineel, een Nederlandse vertaling, een bepaald arrangement of een
  bepaalde opname ("de versie van Bing Crosby")? Neem die versie op als extra onderdeel.
- **Waarvoor.** Thuis zingen, kerstborrel, video online, kerstkaart, eigen opname? Dat bepaalt je advies in
  stap 5.

Stel alleen een vraag als het lied echt onduidelijk is (twee bekende liedjes met dezelfde titel). Kies
anders de bekendste en zeg welke je nam. Een gebruiker die gewoon "is Jingle Bells vrij?" vraagt, wil
direct een antwoord.

### 2. Zoek de makers op
Per onderdeel heb je nodig: de **gecrediteerde makers**, hun **sterfjaar** (of dat ze nog leven), en voor
het hele lied het **jaar van eerste publicatie** en het **land van eerste publicatie**. Voor art. 42 Aw ook
of de makers EU/EER-onderdaan waren.

- Kijk eerst in `references/bekende-kerstliederen.md`.
- Zoek daarnaast op het web als dat kan, zeker bij levende makers en liedjes die niet in de lijst staan.
  Goede bronnen: encyclopedieën, de Songwriters Hall of Fame, catalogi van muziekuitgevers en
  rechtenorganisaties, overlijdensberichten. Noteer de URL's voor `bronnen`.
- **Uitvoerder is niet de maker.** Mariah Carey schreef haar kersthit mee, Bing Crosby schreef
  "White Christmas" niet. Voor het auteursrecht tellen de schrijvers.
- Vind je een sterfjaar niet, zet dan `"onbekend": true`. Gok niet: een verkeerd jaar levert een verkeerde
  datum op, en die staat straks op een aftelklok.
- Citeer geen songteksten. Titels, makers en jaartallen zijn genoeg.

### 3. Reken
Schrijf de invoer als JSON (formaat in `references/invoer-json.md`) en draai:

```bash
python scripts/vrijcheck.py lied.json --json uitkomst.json --html <titel>-cadeautjes.html
```

Meerdere liedjes: geef meerdere bestanden of één bestand met een lijst. Wil de gebruiker weten hoe het
er op een andere dag voor staat (bijvoorbeeld "op kerstavond 2040"), gebruik dan `--peildatum`.

Let bij de invoer op:
- Zet altijd `thema` (`kerst`, `winter`, `feest` of `geen`) op basis van waar het lied over gaat. Daarmee
  rekent het script het **kerstgehalte** uit. Dat is voor de lol: ook een niet-kerstnummer krijgt gewoon
  een juridisch oordeel, plus een lage score met een grap. Laat het script de score maken, verzin hem niet.
- Muziek en tekst van **verschillende makers** zijn twee onderdelen (`muziek` en `tekst`). Het script past
  dan zelf art. 40a Aw toe. Zijn ze **niet** voor elkaar gemaakt (een bestaand gedicht later op muziek gezet,
  zoals "Stille Nacht"), zet dan `"samen_gemaakt": false`.
- Muziek en tekst van **dezelfde maker(s)**: één onderdeel `lied`.
- Traditionele liedjes: `"traditioneel": true`, zonder makers. Anonieme werken: `"anoniem": true` met het
  jaar van eerste openbaarmaking.
- Sterfjaar onzeker (bronnen spreken elkaar tegen, of alleen "rond 1955")? Geef `"overleden_tussen":
  [vroegst, laatst]`. Het script rekent dan een marge uit in plaats van een schijnzekere datum.
- Vraagt de gebruiker naar een vertaling of arrangement, zet dan bij dat onderdeel `"telt_mee": true`, zodat
  het hoofdoordeel over die versie gaat.

### 4. Lever de show
De HTML-show is één bestand dat offline werkt. Geef hem als bestand mee (of als artifact als je omgeving
dat ondersteunt). Vertel in één zin wat je ermee kunt: cadeautjes aanklikken om uit te pakken, de
tijdmachine vooruitspoelen tot de ster in de boom gaat branden, bij een ingepakt cadeautje de uitpakdag
in je agenda zetten, en door het 3D-kerstdorp lopen (pixelig, in MS-DOS-gamestijl). Elk gebouw is een plek
waar je het lied wilt gebruiken: het huis (je kunt naar binnen, met een laptop op de eettafel voor streamen en
downloaden), de kerk, de school, het kantoor, de opnameset voor de bedrijfsvideo, de winkel en kerstmarkt, de
concertzaal, de drukkerij voor de kerstkaart en de platenzaak voor de opname. Groene, oranje of rode ramen en lantaarns laten zien of het
zomaar mag. Het dorp volgt de tijdmachine; via de minikaart reis je direct naar een plek, en de knop
Lijstweergave toont alles als lijst. Boven het dorp staat de **rechtenstapel**: elk recht op het lied
(compositie, tekst, vertaling, arrangement, artiest, producent) als een laag met een eigen einddatum, die
opengaat als je met de tijdmachine voorbij die datum spoelt. Onder *Juridisch bekeken* staan de tabel
"Wat mag wél?" en de lastige gevallen.

Kun je geen bestanden maken of scripts draaien, geef dan het oordeel in de chat en reken met de hand
volgens `references/juridisch-kader.md`. Zeg erbij dat je niet met het script hebt gerekend.

### 5. Geef het oordeel in de chat
Gebruik deze opbouw, kort en in kerstsfeer, maar juridisch precies:

```
## 🎄 <Lied> (<jaar>)
**<emoji> <label uit het script>**
<kerstgehalte-emoji> Kerstgehalte <score>%: <grap uit het script>

<Eén of twee zinnen: wie het schreef, wie het langst leefde en de rekensom
("Jule Styne overleed in 1994. Tel 70 jaar vanaf 1 januari 1995 (art. 37 Aw): vrij op 1 januari 2065.")>

🎁 Onder de boom
- <emoji> Melodie – <maker †jaar> – vrij / ingepakt tot 1 januari <jaar> (<artikel>)
- <emoji> Tekst – …
- <emoji> <Vertaling/arrangement/opname> – …

<Alleen als het script `oud_recht` geeft (langstlevende maker overleden vóór 1925):>
Zeg "vrij, naar huidig recht uiterlijk sinds 1 januari <jaar> (in werkelijkheid al eerder, onder de
oude termijn van 50 jaar)". Een 70-jaarsdatum vóór 1995 is theoretisch.

<Alleen als het script een art. 42-indicatie geeft die eerder is:>
🎅 Bonuscadeautje: <uitleg in één zin, als indicatie>

🧱 Rechtenstapel
<Alleen de lagen die er zijn, uit `rechtenstapel`, één regel per laag met einddatum. Leg in één zin uit
waarom een vrij lied in een bepaalde uitvoering toch beschermd kan zijn, als dat hier speelt.>

**Wat mag wél?**
<Uit `wat_mag_wel`: begin met de handeling waar de gebruiker naar vroeg, dan hooguit 2-3 andere die erbij
passen. Per regel 🟢/🟠/🔴, welk recht speelt en welke licentie (BumaStemra en Sena via mijnlicentie.nl,
de uitgever of de platenmaatschappij). Vraagt de gebruiker om een volledig overzicht, geef dan de hele
tabel.>

<Alleen als het script `lastige_gevallen` of `marge` geeft:>
⚠️ Lastige gevallen: <de punten uit het script, met de marge in jaren>

📺 <link naar of naam van de show>
Bronnen: <bronnen voor makers en sterfjaren>
```

Bij "Wat betekent dit voor jou?" (zie `references/juridisch-kader.md` §9):
- Thuis met familie of vrienden zingen, zonder entree, is nooit een probleem (art. 12 lid 4 Aw), ook niet
  met een beschermd lied. Een bedrijfsborrel, winkel, kerstmarkt of video online is in de regel wel openbaar.
- Beschermd lied in openbaar gebruik: licentie nodig, in Nederland via BumaStemra, en voor het draaien van
  een opname een vergoeding via Sena (samen te regelen op mijnlicentie.nl). Online (video, socials) werkt
  die vergoeding niet: dan heb je toestemming van de uitgever en de platenmaatschappij nodig.
- Een bedrijfsfeest is volgens BumaStemra geen "familie- of vriendenkring". Zeg dat eerlijk als iemand
  hoopt dat de kantoorborrel besloten is.
- Vrij lied: zelf zingen, spelen, opnemen, bewerken en online zetten mag. Gebruik je een bestaande opname,
  check die apart.
- Vrij origineel, beschermde vertaling of arrangement: gebruik het origineel of maak een eigen versie.

### Toon
Feestelijk en een tikje ondeugend, maar nooit ten koste van de juistheid. Het label komt uit het script;
de uitleg schrijf jij. Een levende maker is een "dubbele strik", geen aftelklok naar iemands dood: noem de
datum als "op z'n vroegst" en maak er geen grap over. Sluit af met de kanttekening dat de skill een
hulpmiddel is: credits en sterfjaren komen uit openbare bronnen, en bij commercieel gebruik check je de
rechthebbende.

## Voorbeeld

Vraag: "Mogen we Winter Wonderland gebruiken onder onze kerstvideo op LinkedIn?"

Na opzoeken: muziek Felix Bernard (†1944), tekst Richard B. Smith (†1935), 1934, VS. Het script geeft
❄️ "Vrij als een sneeuwvlok", vrij sinds 1 januari 2015: art. 40a Aw laat de langstlevende tellen. Advies:
het lied zelf mag. Een bestaande opname heeft eigen rechten: een opname die in 1962 of eerder is uitgebracht is ook vrij,
voor een nieuwere opname heb je toestemming nodig. Of laat een collega het zelf inzingen.

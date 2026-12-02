# Termijnregels: Atw, Verordening 1182/71 en contracten

Inhoud
1. Welk regime? (beslisboom)
2. Algemene termijnenwet (Atw)
3. Verordening (EEG, Euratom) nr. 1182/71
4. Contractuele termijnen
5. Rekenregels die overal gelden
6. Veelvoorkomende termijnen (cheat sheet)
7. Bronnen

---

## 1. Welk regime?

| De termijn staat in… | Regime | `--regime` |
|---|---|---|
| Een Nederlandse wet in formele zin (Awb, Rv, BW, Woo, UAVG) | Atw | `atw` |
| Een AMvB | Atw (art. 5 Atw), tenzij de AMvB anders bepaalt | `atw` |
| Een EU-verordening (AVG, AI Act, DSA, Data Act, CRA) | Verordening 1182/71 | `eu` |
| DORA-incidentrapportage (financiële sector) | Verordening 1182/71 met de weekendregel van Gedelegeerde Verordening 2025/301 | `eu --dora ja` of `--dora uitgezonderd` |
| Een Nederlandse implementatiewet van een EU-richtlijn (Cbw voor NIS2, Wwke voor CER, BW voor consumentenrecht) | Atw, want het is een Nederlandse wet | `atw` |
| Een contract, algemene voorwaarden, SLA, offerte | Contract | `contract` |
| Een ministeriële regeling, gemeentelijke verordening | Niet automatisch Atw; controleer de regeling zelf. Reken voorzichtig (`contract`) |  |

Twijfel je tussen twee regimes? Reken beide door en adviseer de vroegste datum.

## 2. Algemene termijnenwet (Atw)

**Art. 1 lid 1.** Een in een wet gestelde termijn die op een zaterdag, zondag of algemeen erkende feestdag eindigt, wordt verlengd tot en met de eerstvolgende dag die dat niet is.

**Art. 1 lid 2.** Lid 1 geldt niet voor termijnen die worden bepaald door terugrekening vanaf een tijdstip of gebeurtenis, bijvoorbeeld 'uiterlijk acht dagen vóór de vergadering'. Daar schuift niets op.

**Art. 2.** Een termijn van ten minste drie dagen wordt zo nodig zoveel verlengd dat er ten minste twee dagen in zitten die geen zaterdag, zondag of feestdag zijn. Art. 1 lid 2 zondert alleen art. 1 uit. Art. 2 geldt dus ook voor terugrekentermijnen: dan komt de deadline eerder te liggen. Het script telt bij terugrekenen alleen de dagen strikt tussen deadline en eindmoment. Dat is de voorzichtige lezing. Voorbeeld: dagvaardingstermijnen van art. 114-116 Rv gelden als terugrekentermijnen (art. 1077 lid 2 Rv).

**Art. 3.** Algemeen erkende feestdagen zijn:
- lid 1: Nieuwjaarsdag, tweede Paasdag, tweede Pinksterdag, beide Kerstdagen, Hemelvaartsdag, de dag waarop de verjaardag van de Koning wordt gevierd (27 april, of 26 april als 27 april op zondag valt) en 5 mei (elk jaar, ook in de Atw)
- lid 2: Goede Vrijdag wordt gelijkgesteld
- lid 3: bij KB kunnen andere dagen worden gelijkgesteld, meestal brugdagen. Bekend t/m 2028: 2 jan 2026, 15 mei 2026, 7 mei 2027, 28 apr 2028, 26 mei 2028 (Stcrt. 2025, 24713). Eerdere jaren: zie `scripts/feestdagen.py`.

**24 en 31 december zijn géén feestdag** in de zin van de Atw. Ze zijn alleen in losse jaren bij KB gelijkgesteld (2007, 2012, 2018). In 2026 en 2027 tellen ze gewoon mee als werkdag.

**Art. 4.** De Atw geldt niet voor termijnen:
- a. in uren, van meer dan 90 dagen, meer dan twaalf weken, meer dan drie maanden, of van een of meer jaren
- b. over bekendmaking, inwerkingtreding of buitenwerkingtreding van wettelijke voorschriften
- c. van vrijheidsbeneming

Let op de grenzen: precies 3 maanden (hoger beroep) valt er nog onder. 13 weken en 91 dagen vallen erbuiten.

**Art. 5.** Art. 1-4 gelden ook voor termijnen in een AMvB, tenzij de AMvB anders bepaalt.

**Bijzondere wetten zonderen soms termijnen uit.** Controleer de slotbepaling van de wet. Bekende voorbeelden:
- Rv: art. 1077 lid 1 (art. 443 lid 1 eerste zin en 479g lid 2 Rv)
- Faillissementswet: art. 362
- Arbeidsovereenkomst (titel 7.10 BW): de Atw is grotendeels uitgezonderd (art. 7A:2031 BW). Wel van toepassing op de vervaltermijn van art. 7:686a lid 4 BW.
- Belastingen die op aangifte worden betaald: geen Atw-verlenging voor de betaling (zie rijksoverheid.nl).

## 3. Verordening (EEG, Euratom) nr. 1182/71

Deze verordening geldt voor termijnen in EU-handelingen. De EDPB past haar toe op de maandtermijn van art. 12 lid 3 AVG (Richtsnoeren 01/2022, recht op inzage). De Nederlandse Atw geldt niet voor EU-verordeningen, want die zijn geen 'wet' in de zin van art. 1 Atw.

- **Art. 3 lid 1.** Het uur of de dag van de gebeurtenis telt niet mee.
- **Art. 3 lid 2.** Een termijn in dagen loopt van het begin van de eerste dag tot het einde van de laatste dag. Een termijn in weken, maanden of jaren eindigt op dezelfde weekdag of datum als de dag van de gebeurtenis. Bestaat die datum niet (31 → februari), dan geldt de laatste dag van de maand.
- **Art. 3 lid 3.** Feestdagen en weekenden tellen mee, tenzij de termijn in werkdagen is uitgedrukt.
- **Art. 3 lid 4.** Valt de laatste dag van een termijn die niet in uren is uitgedrukt op een feestdag, zaterdag of zondag, dan loopt de termijn door tot het einde van de volgende werkdag. Dit geldt niet voor terugrekentermijnen.
- **Art. 3 lid 5.** Een termijn van twee dagen of meer bevat ten minste twee werkdagen.
- **Art. 2.** Feestdagen zijn de dagen die de lidstaat (of de EU-instelling) als zodanig aanwijst. Voor Nederland zijn dat de Atw-feestdagen (e-justice.europa.eu). Of KB-brugdagen meetellen is onzeker. Het script telt ze als werkdag, de veilige kant.

**Verschillen met de Atw:**
- Er is geen uitzondering voor lange termijnen. Ook 1 jaar of 6 maanden schuift door naar de volgende werkdag.
- Uren worden nooit verlengd. Een datalekmelding (72 uur, art. 33 AVG) gaat dwars door kerst heen.
- De twee-werkdagenregel geldt al vanaf 2 dagen (Atw: vanaf 3).

## 4. Contractuele termijnen

- De Atw geldt alleen voor termijnen 'in een wet' (art. 1) of AMvB (art. 5). Een contractuele termijn wordt dus niet automatisch verlengd.
- Partijen kunnen de Atw van toepassing verklaren, bijvoorbeeld: "Op de in deze overeenkomst genoemde termijnen is de Algemene termijnenwet van toepassing." Zoek naar zo'n bepaling, ook in de algemene voorwaarden. Gevonden → `--atw-contract ja`.
- Zonder zo'n bepaling: reken met de kale einddatum. Of een rechter de Atw naar analogie of via redelijkheid en billijkheid (art. 6:248 BW) toepast, is onzeker. Adviseer daar niet op te vertrouwen.
- Valt de kale einddatum op een vrije dag, dan geeft het script als praktisch veilige datum de laatste werkdag ervóór.
- Terugrekenen bij opzegging ('uiterlijk 1 maand voor het einde van de looptijd'): stel eerst het exacte eindmoment vast. 'Eindigt op 31 december' geeft 30 november. 'Per 1 januari' geeft 1 december.
- Termijnen in werkdagen: het script gebruikt de Atw-feestdagen. Kijk of het contract 'werkdag' zelf definieert.
- Ontvangsttheorie (art. 3:37 lid 3 BW): een opzegging moet de ander bereikt hebben. Versturen op de laatste dag is dus riskant.

## 5. Rekenregels die overal gelden

- De dag van de gebeurtenis (bekendmaking, ontvangst, uitspraak, factuurdatum) telt niet mee. De termijn begint de dag erna.
- Dagen: de gebeurtenis plus N dagen. Weken: dezelfde weekdag N weken later. Maanden en jaren: dezelfde datum, of de laatste dag van de maand als die datum niet bestaat.
- Een termijn loopt 'tot en met' de laatste dag, dus tot 24:00. Let op het ontvangstmoment: Awb art. 6:9 rekent een bezwaarschrift tijdig als het vóór het einde van de termijn ter post is bezorgd en uiterlijk een week na afloop is ontvangen. Voor contracten geldt dat niet.
- Het startmoment telt. Bij 'na ontvangst' gaat het om de ontvangstdatum, niet de datum op de brief.

## 6. Veelvoorkomende termijnen

| Termijn | Lengte | Start | Regime | Bron |
|---|---|---|---|---|
| Bezwaar of beroep bestuursrecht | 6 weken | dag na bekendmaking | atw | art. 6:7 en 6:8 Awb |
| Beslistermijn op bezwaar | 6 weken (12 met adviescommissie) + max. 6 weken verdaging | na afloop bezwaartermijn | atw | art. 7:10 Awb |
| Woo-besluit | 4 weken + max. 2 weken verdaging | ontvangst verzoek | atw | art. 4.4 Woo |
| Hoger beroep (civiel) | 3 maanden | dag van uitspraak | atw | art. 339 lid 1 Rv |
| Hoger beroep kort geding | 4 weken | dag van uitspraak | atw | art. 339 lid 2 Rv |
| Cassatie (civiel) | 3 maanden | dag van uitspraak | atw | art. 402 lid 1 Rv |
| Herroepingsrecht consument | 14 dagen | ontvangst zaak of sluiting dienstovereenkomst | atw (*) | art. 6:230o BW |
| AI Act: ernstig incident | 15 dagen; 2 dagen bij wijdverbreide inbreuk of kritieke infrastructuur; 10 dagen bij overlijden | kennisneming | eu | art. 73 lid 2-4 AI Act |
| Opzegging of betaling uit contract | volgens contract | volgens contract | contract | contract en art. 3:37 BW |

(*) Implementatie van Richtlijn 2011/83/EU, die in overweging 41 zelf naar Verordening 1182/71 verwijst. Beide regimes verlengen een termijn die op een weekend of feestdag eindigt. In de praktijk komt de uitkomst overeen.

### 6a. AVG en UAVG

| Termijn | Lengte | Start | Regime | Bron |
|---|---|---|---|---|
| Reageren op verzoek betrokkene (inzage, rectificatie, wissen, bezwaar, overdraagbaarheid) | 1 maand | ontvangst verzoek | eu | art. 12 lid 3 AVG |
| Verlenging bij complexe of veel verzoeken | + 2 maanden; de verlenging met redenen melden binnen de eerste maand | einde eerste maand | eu | art. 12 lid 3 AVG |
| Weigeren of niet ingaan op verzoek: dit meedelen, met redenen en klacht- en beroepsmogelijkheid | 1 maand | ontvangst verzoek | eu | art. 12 lid 4 AVG |
| Datalekmelding bij de AP | 72 uur; later melden kan alleen met redenen voor de vertraging | kennisneming | eu (uren) | art. 33 lid 1 AVG |
| Verwerker meldt datalek aan verwerkingsverantwoordelijke | 'zonder onredelijke vertraging'; de verwerkersovereenkomst noemt vaak 24 of 48 uur | kennisneming | contract (uren) | art. 33 lid 2 AVG en de verwerkersovereenkomst |
| Datalek melden aan betrokkenen | 'onverwijld', geen vaste termijn | | | art. 34 AVG |
| Voorafgaande raadpleging AP (na DPIA): schriftelijk advies | 8 weken, verlengbaar met 6 weken; de verlenging meldt de AP binnen 1 maand | ontvangst verzoek | eu | art. 36 lid 2 AVG |
| Bestuursorgaan beslist op AVG-verzoek: bezwaar | 6 weken | dag na bekendmaking | atw | art. 34 UAVG jo. art. 6:7-6:8 Awb |
| Private verwerker: verzoekschrift bij de rechter | 6 weken na ontvangst antwoord, of 6 weken na afloop van de termijn als er geen antwoord kwam | ontvangst antwoord of einde AVG-termijn | atw | art. 35 lid 2 UAVG |
| Bezwaar tegen boetebesluit AP | 6 weken | dag na bekendmaking | atw | art. 6:7-6:8 Awb |

Een mooi randgeval: de AVG-termijn (EU-regime) en de UAVG-termijn erna (Atw) lopen achter elkaar, elk met een eigen regime. Reken ze dus apart: eerst de maand van art. 12 AVG met `--regime eu`, daarna de 6 weken van art. 35 UAVG met `--regime atw`, vanaf de einddatum die de eerste berekening gaf.

### 6b. Cyberwetgeving

Cbw en Wwke gelden sinds 15 augustus 2026. Het zijn Nederlandse wetten, dus de Atw geldt: uren schuiven nooit op (art. 4 Atw), maar het eindverslag van 1 maand wel. DORA en CRA zijn EU-verordeningen: daar geldt Verordening 1182/71.

| Termijn | Lengte | Start | Regime | Bron |
|---|---|---|---|---|
| Cbw (NIS2): vroegtijdige waarschuwing | onverwijld, uiterlijk 24 uur | kennisneming significant incident | atw (uren) | art. 26 lid 1 Cbw |
| Cbw: melding met initiële beoordeling | onverwijld, uiterlijk 72 uur (vertrouwensdiensten: 24 uur) | kennisneming | atw (uren) | art. 27 Cbw |
| Cbw: eindverslag | uiterlijk 1 maand | de 72-uursmelding | atw | art. 29 lid 1 Cbw |
| Cbw: incident duurt nog | voortgangsverslag na 1 maand; eindverslag binnen 1 maand na afhandeling | afhandeling incident | atw | art. 29 lid 2 Cbw |
| Wwke (CER): eerste melding incident | uiterlijk 24 uur | kennisneming | atw (uren) | Wwke, implementatie art. 15 lid 1 Richtlijn 2022/2557 |
| Wwke: gedetailleerd verslag | uiterlijk 1 maand (waar relevant) | eerste melding | atw | idem |
| DORA: initiële melding ernstig ICT-incident | 4 uur na classificatie als ernstig, uiterlijk 24 uur na kennisneming | classificatie of kennisneming | eu (uren) + `--dora` | art. 19 DORA; art. 5 lid 1 sub a Gedel. Vo 2025/301 |
| DORA: tussentijds rapport | 72 uur | indiening initiële melding | eu (uren) + `--dora` | art. 5 lid 1 sub b Gedel. Vo 2025/301 |
| DORA: eindrapport | 1 maand | laatste (bijgewerkte) tussentijdse rapport | eu + `--dora ja` | art. 5 lid 1 sub c Gedel. Vo 2025/301 |
| CRA: vroegtijdige waarschuwing (actief misbruikte kwetsbaarheid of ernstig incident) | 24 uur | kennisneming | eu (uren) | art. 14 lid 2 sub a en lid 4 sub a CRA |
| CRA: kennisgeving | 72 uur | kennisneming | eu (uren) | art. 14 lid 2 sub b en lid 4 sub b CRA |
| CRA: eindverslag kwetsbaarheid | 14 dagen | beschikbaar komen van een corrigerende maatregel (patch) | eu | art. 14 lid 2 sub c CRA |
| CRA: eindverslag ernstig incident | 1 maand | de 72-uurskennisgeving | eu | art. 14 lid 4 sub c CRA |

**De DORA-weekendregel** (art. 5 lid 4-6 Gedelegeerde Verordening 2025/301). Valt een termijn op een weekend of een feestdag in de lidstaat van de entiteit, dan mag de melding tot 12:00 uur op de eerstvolgende werkdag. Dat is eerder dan het einde van de dag dat art. 3 lid 4 Vo 1182/71 zou geven. De regel geldt niet voor de initiële melding en het tussentijdse rapport van:
- kredietinstellingen
- centrale tegenpartijen
- handelsplatformen
- entiteiten die onder NIS2 essentieel of belangrijk zijn

Voor die entiteiten en rapporten gebruik je `--dora uitgezonderd`. Het eindrapport valt altijd onder de regel. De toezichthouder kan de regel ook voor andere systeemrelevante entiteiten uitzetten (lid 6).

**Let op bij Cbw en CRA:** 'onverwijld' is de hoofdregel. De 24 of 72 uur is de uiterste grens, geen streefdatum. Een CMS-publicatie noemt voor entiteiten die ook onder DORA of de Netcode elektriciteit vallen een kortere termijn van 4 uur. Controleer dat in het Cyberbeveiligingsbesluit en de sectorregeling.

**Eén incident, meer klokken.** Een ransomware-aanval met persoonsgegevens bij een Cbw-entiteit start in één keer drie termijnen: Cbw 24 uur, Cbw 72 uur en AVG 72 uur. Elke klok loopt vanaf de eigen kennisneming. Reken ze alle drie door en zet ze in één tabel.

## 7. Bronnen

- Algemene termijnenwet, Stb. 1964, 314. Art. 3 gewijzigd bij Stb. 1982, 70 (5 mei toegevoegd). Actuele tekst: wetten.overheid.nl (BWBR0002448).
- Gelijkstellingsbesluiten: Stcrt. 2016, 58653; 2019, 53179; 2022, 7812; 2025, 24713.
- Verordening (EEG, Euratom) nr. 1182/71 van de Raad van 3 juni 1971 (PB L 124).
- Rijksoverheid: 'Zijn feestdagen van invloed op een termijn waarbinnen ik moet reageren of betalen?'
- EDPB, Richtsnoeren 01/2022 over het recht op inzage, versie 2.1.

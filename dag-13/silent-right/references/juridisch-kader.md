# Juridisch kader: wanneer is een lied vrij?

Nederlands recht, gecontroleerd op wetten.overheid.nl op 11 december 2026 (Auteurswet en Wet op de
naburige rechten, versie geldend vanaf 1 januari 2026). Het script `scripts/vrijcheck.py` past deze regels
toe. Lees dit bestand bij twijfelgevallen en om je uitleg te onderbouwen.

## Inhoud
1. De hoofdregel
2. Meerdere makers
3. Muziek met woorden (art. 40a Aw)
4. Anoniem en traditioneel
5. Vertalingen en arrangementen
6. Opnames (naburige rechten)
7. Buitenlandse liederen (art. 42 Aw)
8. Overgangsrecht en herleving
9. Wanneer heb je eigenlijk toestemming nodig?
10. Valkuilen

## 1. De hoofdregel
**Art. 37 lid 1 Aw**: het auteursrecht vervalt door verloop van 70 jaren na 1 januari van het jaar volgend op
het sterfjaar van de maker. De telregel staat in het artikel zelf (en in art. 38 en 40a Aw).
Let op: art. 40 Aw gaat over filmwerken, niet over muziek.

Rekenvoorbeeld: maker overleden op 3 maart 1955. De termijn loopt vanaf 1 januari 1956 en eindigt op
31 december 2025. Het werk is vrij vanaf **1 januari 2026**. Formule: `vrij vanaf = sterfjaar + 71`.

De sterfdatum binnen het jaar doet er dus niet toe. Elk jaar op 1 januari komt een nieuwe lichting vrij
(Public Domain Day).

## 2. Meerdere makers
**Art. 37 lid 2 Aw**: bij gezamenlijke makers van hetzelfde werk telt het sterfjaar van de langstlevende.
Dat geldt bijvoorbeeld als twee componisten samen een melodie schreven.

## 3. Muziek met woorden (art. 40a Aw)
**Art. 40a Aw**: als bij een muziekwerk met woorden het auteursrecht op de muziek en op de woorden bij
verschillende personen ligt, vervalt het auteursrecht 70 jaar na 1 januari volgend op het sterfjaar van de
langstlevende van hen.

- Ingevoerd ter uitvoering van Richtlijn 2011/77/EU, die art. 1 lid 7 toevoegde aan de Termijnrichtlijn
  2006/116/EG (Stb. 2013, 383). De richtlijn stelt als voorwaarde dat beide bijdragen **speciaal voor dit
  muziekwerk met woorden zijn gemaakt**. Een bestaand gedicht dat later op muziek is gezet, valt er niet
  onder; dan hebben tekst en muziek elk een eigen termijn. Leg art. 40a richtlijnconform uit.
- Gevolg: ook de melodie zonder tekst komt pas vrij als de langstlevende van tekstdichter en componist 70
  jaar dood is. Wil iemand "alleen de melodie" gebruiken van een lied dat samen geschreven is, dan helpt dat
  dus niet.
- In het script: `"samen_gemaakt": false` op het hoogste niveau van de invoer als tekst en muziek los van
  elkaar zijn ontstaan. Standaard is `true` (het gebruikelijke geval bij popliedjes en kerstsongs).

## 4. Anoniem en traditioneel
**Art. 38 lid 1 Aw**: als de maker niet bekend is, vervalt het auteursrecht 70 jaar na 1 januari volgend op
de eerste rechtmatige openbaarmaking. Maakt de maker binnen die termijn zijn identiteit bekend, dan geldt
weer art. 37 (lid 3).

**Art. 39 Aw**: een werk dat niet binnen 70 jaar na het maken rechtmatig openbaar is gemaakt, en waarvoor
art. 37 niet geldt, is ook vrij.

**Onzeker sterfjaar.** Spreken bronnen elkaar tegen of weet je alleen "rond 1955", geef dan in de invoer
`overleden_tussen: [vroegst, laatst]`. Het script rekent een marge uit (vrij tussen `vroegst + 71` en
`laatst + 71`) en zegt "misschien al vrij" als de peildatum daartussen valt. Reken met de laatste datum:
dat is de enige die zeker is. Geen schijnzekerheid dus.

**Maker of rechthebbende onvindbaar.** Een "verweesd werk" (art. 16o Aw) mag alleen worden gebruikt door
publiek toegankelijke bibliotheken, onderwijsinstellingen, musea, archieven, erfgoedinstellingen en
publieke omroepen, na zorgvuldig onderzoek (art. 16p Aw). Een bedrijf of particulier kan daar geen beroep
op doen: geen toestemming is geen toestemming. Zoek de credits na, vraag het de uitgever of zoek in het
repertoire van BumaStemra.

Traditionele kerstliederen ("Midden in de winternacht", "We Wish You a Merry Christmas") zijn al
eeuwen openbaar en daarom vrij. Let op: een **bekende bewerking of vertaling** van een traditioneel lied
kan wél beschermd zijn (zie 5).

## 5. Vertalingen en arrangementen
**Art. 10 lid 2 Aw**: vertalingen, muziekschikkingen (arrangementen) en andere bewerkingen worden,
onverminderd het auteursrecht op het oorspronkelijke werk, als zelfstandige werken beschermd.

- Een vrije melodie in een nieuw arrangement: het arrangement heeft een eigen termijn (70 jaar na de dood
  van de arrangeur), maar alleen voor wat de arrangeur zelf heeft toegevoegd. Je mag altijd een eigen
  arrangement maken van de vrije melodie.
- Een Nederlandse vertaling van een vrij lied kan nog beschermd zijn. Zoek de vertaler op. Zing je de
  originele tekst of een vertaling waarvan de vertaler lang genoeg dood is, dan zit je goed.
- Een bewerking moet wel oorspronkelijk genoeg zijn om zelf beschermd te zijn. Een simpele transpositie
  of het zetten van akkoorden is dat meestal niet.

## 6. Opnames (naburige rechten)
Een vrij lied betekent niet dat elke opname vrij is. Producenten en uitvoerende artiesten hebben eigen
naburige rechten.

- **Art. 12 lid 4 WNR**: rechten van producenten van fonogrammen vervallen 70 jaar na 1 januari volgend op
  het jaar waarin het fonogram voor het eerst rechtmatig in het verkeer is gebracht (of openbaar gemaakt).
- **Art. 12 lid 3 WNR**: voor uitvoerende artiesten op een fonogram dezelfde 70 jaar.
- Overgangsrecht: de termijn ging per 1 november 2013 van 50 naar 70 jaar (Richtlijn 2011/77/EU; art. 10
  lid 5 Termijnrichtlijn). Alleen opnames die op die datum nog beschermd waren, kregen de verlenging. Een
  opname uitgebracht in **1962 of eerder** was op 1 januari 2013 al vrij en bleef vrij. Een opname die in
  1963 of later is uitgebracht: `vrij vanaf = jaar van uitbreng + 71`. Het gaat om het jaar van uitgave,
  niet om het jaar van de opnamesessie: een opname uit 1960 die pas in 1965 uitkwam, is nog beschermd.
- Een geremasterde heruitgave levert in de regel geen nieuw fonogram op; een echt nieuwe opname wel.
- **Wat koop je met een plaat?** Het exemplaar, niet de rechten. Thuis draaien mag altijd. Kopiëren,
  samplen en online zetten vereisen toestemming van de uitvoerende kunstenaar (art. 2 WNR) en de producent
  (art. 6 WNR), en voor het lied van de maker of uitgever. Een commercieel uitgebracht fonogram openbaar
  draaien (feest, winkel, radio) mag wel zonder toestemming, tegen een billijke vergoeding via Sena
  (art. 7 lid 1 WNR). Die regeling geldt uitdrukkelijk niet voor online beschikbaar stellen (art. 7 lid 1,
  tweede zin).
- Rechten van de **uitvoerende kunstenaar** lopen even lang als die van de producent zodra de opname is
  uitgebracht: 70 jaar na de eerste uitgave (art. 12 lid 3 WNR). Het kerstdorp heeft daarvoor een
  platenzaak; de tip daar (persjaar op het label of de eerste persing in Discogs zoeken) is een hulpmiddel,
  geen bewijs.
- Bij buitenlandse opnames kan de vraag óf de WNR van toepassing is (art. 3 en 4 WNR) meespelen. Ga
  daar niet diep op in; noem het hooguit als aandachtspunt.

## 7. Buitenlandse liederen (art. 42 Aw)
**Art. 42 Aw**: in Nederland kun je geen beroep doen op auteursrecht waarvan de duur in het land van
oorsprong al verstreken is. Dit geldt niet voor werken van makers die onderdaan zijn van een EU- of
EER-staat. (Zie ook art. 7 lid 1 Termijnrichtlijn en art. 7 lid 8 Berner Conventie.)

Belangrijk voor Amerikaanse kerstklassiekers. In de VS geldt voor werken gepubliceerd vóór 1978 een
termijn van 95 jaar na publicatie (mits correct geregistreerd en verlengd). Werken uit jaar *J* komen daar
vrij op 1 januari *J* + 96. Op 1 januari 2026 kwamen de werken uit 1930 vrij.

Voorbeeld: "Let It Snow!" (1945) van Jule Styne (†1994) en Sammy Cahn (†1993):
- EU-termijn: vrij op 1 januari 2065.
- VS-termijn: vrij op 1 januari 2041. Via art. 42 Aw mogelijk dan ook in Nederland.

Waarom is dit een **indicatie** en geen harde datum?
- Het land van oorsprong is bij gepubliceerde werken het land van eerste publicatie (art. 5 lid 4 BC). Veel
  Amerikaanse liedjes werden tegelijk in Canada of het VK uitgegeven om Berner bescherming te krijgen. Dan
  kan een ander land het land van oorsprong zijn, met een andere termijn.
- De Amerikaanse termijn hangt af van registratie en verlenging (voor 1964).
- Er is weinig Nederlandse rechtspraak over de toepassing bij muziek.

Presenteer daarom altijd de EU-datum als veilige hoofdconclusie en art. 42 als "bonuscadeautje: mogelijk
eerder vrij". Voor Amerikaanse werken vanaf 1978 levert art. 42 niets op (ook in de VS: 70 jaar na
overlijden). Het VK heeft dezelfde termijn als de EU (70 jaar na overlijden), dus Britse liedjes zoals
"Last Christmas" leveren via art. 42 ook niets op, ook al is het VK sinds de Brexit geen EU-lid.

## 8. Overgangsrecht en herleving
- **Art. 51 Aw**: de termijn van 70 jaar geldt sinds 1995 voor alle werken die op 1 juli 1995 in ten minste
  één EU/EER-land beschermd waren. Daardoor herleefde in Nederland soms auteursrecht dat onder de oude
  termijn (50 jaar) al was verlopen. Rechtmatige exploitatie van vóór 24 november 1993 mocht worden
  voortgezet (lid 4).
- **Art. 40a Aw** (2013) geldt voor liedjes waarvan muziek of tekst op 1 november 2013 nog ergens in de EU
  beschermd was (art. 10 lid 6 Termijnrichtlijn). Dat kan ertoe leiden dat een tekst die op eigen kracht al
  vrij was, toch weer meeliep met de componist. Gebruik van vóór 1 november 2013 blijft rechtmatig.
- **Al eerder vrij onder de oude termijn.** Tot 1995 gold in Nederland 50 jaar na overlijden (Auteurswet
  1912; daarvoor was de bescherming nog beperkter). Is de langstlevende maker vóór 1925 overleden, dan liep
  ook de 70 jaar al af vóór 1 juli 1995 (uiterlijk op 31 december 1994). Dan herleefde er niets en is de
  70-jaarsdatum theoretisch: het werk was in Nederland al uiterlijk op `sterfjaar + 51` vrij. Het script
  zet dit in `oud_recht`. Formuleer het als "vrij, naar huidig recht uiterlijk sinds 1 januari 19xx (in
  werkelijkheid al eerder, onder de oude termijn van 50 jaar)". Voorbeeld: Pierpont (†1893), *Jingle Bells*:
  naar huidig recht vrij sinds 1 januari 1964, in werkelijkheid al uiterlijk sinds 1 januari 1944.
  Of het werk op 1 juli 1995 elders nog beschermd was (Duitsland kende al sinds 1965 70 jaar, Spanje 80 jaar
  voor oudere werken) maakt dan niet uit: ook bij herleving zou de Nederlandse 70-jaarstermijn al voorbij zijn.
- **Overleden tussen 1925 en 1944.** Dan kan het werk in Nederland vrij zijn geweest onder de oude 50 jaar en
  op 1 juli 1995 weer beschermd zijn geraakt, bijvoorbeeld omdat het in Duitsland nog beschermd was. Dan is
  de 70-jaarsdatum juist de goede datum en hoeft de opmerking over de oude termijn er niet bij.
- Nederland kent geen oorlogsverlenging (Frankrijk wel, voor sommige werken). Voor gebruik in Nederland
  telt de Nederlandse termijn.

## 9. Wanneer heb je eigenlijk toestemming nodig?
Auteursrecht gaat over openbaarmaken en verveelvoudigen (art. 1 en 12 Aw). Het script maakt per handeling
een rij "wat mag wél" (`wat_mag_wel` in de uitkomst) en kleurt met dezelfde rijen het kerstdorp, zodat
rapport en dorp hetzelfde zeggen (🟢 mag zomaar, 🟠 met licentie of vergoeding, 🔴 alleen met toestemming).
De regels erachter:

| Handeling | Beschermd lied | Vrij lied | Licentie of toestemming | Grondslag |
|---|---|---|---|---|
| Thuis met familie en vrienden, zonder entree | 🟢 | 🟢 | geen | art. 12 lid 4 Aw (geen openbaarmaking) |
| Streamen of downloaden voor jezelf | 🟢 alleen uit legale bron | 🟢 | geen | art. 16c Aw; art. 10 WNR; HvJ EU 10 april 2014, C-435/12 (ACI Adam) |
| Gemeentezang in een eredienst | 🟢 | 🟢 | geen | art. 17c Aw (koorconcert of opname afspelen valt er niet onder) |
| In de les (onderwijs van de overheid of zonder winstoogmerk, deel van het leerplan) | 🟢 | 🟢 | geen | art. 12 lid 5 Aw (kerstmusical voor ouders valt er niet onder) |
| Kantoorborrel, winkel, café, kerstmarkt | 🟠 | 🟢 zelf zingen; 🟠 beschermde opname draaien | BumaStemra (lied) en Sena (opname), samen via mijnlicentie.nl | art. 12 lid 1 onder 4° en lid 4 Aw; art. 7 WNR |
| Kerstconcert met entree | 🟠 | 🟢 (let op vertaling/arrangement) | BumaStemra, meestal via organisator of podium | art. 12 lid 4 Aw |
| Bedrijfsvideo online | 🔴 | 🟢 eigen opname; 🟠 beschermde opname | uitgever (synchronisatie) en platenmaatschappij en artiesten | art. 12 lid 1 onder 7° Aw; art. 2, 6 en 7 lid 1 WNR |
| Songtekst op een kerstkaart of in een liedboekje | 🔴 | 🟢 (check vertaling) | muziekuitgever | art. 13 Aw; citaatrecht art. 15a Aw geldt niet voor versiering |
| Plaat kopiëren, samplen of online zetten | 🔴 | 🟢 als ook de opname vrij is | platenmaatschappij en artiesten, plus uitgever als het lied beschermd is | art. 2, 6 en 12 WNR; art. 13 Aw |

Toelichting:
- **Zingen in familie- of vriendenkring** zonder entreegeld is geen openbaarmaking (art. 12 lid 4 Aw). Kerst
  thuis rond de boom mag dus altijd, ook met "All I Want for Christmas Is You".
- **Besloten kring is smal.** Art. 12 lid 4 Aw noemt "de familie-, vrienden- of daaraan gelijk te stellen
  kring" zonder betaling voor de toegang. BumaStemra legt dat zo uit dat alle gasten een familie- of
  vriendschapsband met elkaar moeten hebben, en zegt uitdrukkelijk dat een bedrijfsfeest er niet onder valt
  (bumastemra.nl, FAQ "Do I have to pay for music at my party?", geraadpleegd 16 december 2026). Een borrel
  met alleen het eigen team is een grijs gebied, maar reken op een licentie. De KVK noemt kantoren
  uitdrukkelijk als plek waar meestal een licentie nodig is; die regel je via mijnlicentie.nl, het
  gezamenlijke platform van BumaStemra en Sena (kvk.nl, geraadpleegd 16 december 2026).
- Een **bedrijfsborrel, winkel, kerstmarkt of video online** is in de regel wel openbaar. Dan heb je voor een
  beschermd lied een licentie nodig (in Nederland meestal via Buma/Stemra; voor opnames via Sena).
- Is het lied vrij, dan mag je het zelf zingen, spelen, opnemen, bewerken en online zetten. Gebruik je een
  bestaande opname, check dan de opname apart (zie 6).
- Het persoonlijkheidsrecht (art. 25 Aw) eindigt in Nederland bij het overlijden, tenzij de maker het bij
  testament heeft doorgegeven; dan loopt het zo lang als het auteursrecht. Bij vrije werken speelt het dus
  niet meer, maar netjes de maker noemen blijft goede stijl.

## 10. Valkuilen
- **Verkeerde maker**: credits verschillen per bron, en soms zijn credits omstreden (bijvoorbeeld wie
  "Jingle Bell Rock" echt schreef). Neem de officieel gecrediteerde makers en noem twijfel.
- **Titelverwarring**: er zijn meerdere liedjes met dezelfde titel ("Christmas Time", "Merry Christmas").
  Check het jaar en de uitvoerende artiest.
- **Uitvoerder ≠ maker**: Bing Crosby zong "White Christmas", maar Irving Berlin schreef het. Voor het
  auteursrecht telt de maker; de uitvoerder telt alleen voor de opname.
- **Vertaling vergeten**: "Stille Nacht" is vrij, maar een moderne Nederlandse vertaling misschien niet.
- **Leeft de maker nog?** Dan bestaat er geen vaste datum. Het script geeft de vroegst mogelijke datum
  (als de maker dit jaar zou overlijden). Formuleer dat met een knipoog, nooit als voorspelling.

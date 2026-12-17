# Dag 13 · Silent Right 🎁

*Is dit kerstlied al vrij?*

Mag je *Jingle Bells* onder je kerstvideo zetten? En *White Christmas* zingen op de borrel? Noem een lied en de skill zoekt de makers op: componist, tekstschrijver en, als je naar een bepaalde versie vraagt, de vertaler, arrangeur of de opname. Een script rekent exact uit wanneer het auteursrecht in Nederland verloopt. Het oordeel komt in kerstsfeer, van ❄️ *Vrij als een sneeuwvlok* tot 📦 *Diep onder de boom: nog ingepakt tot 1 januari 2065*.

Daarbij krijg je een cadeautjesshow: een kerstboom met een cadeautje per onderdeel. Vrije cadeautjes springen open in een wolk sneeuwvlokken, beschermde blijven dicht met een aftelklok. Met de tijdmachine spoel je vooruit tot de ster in de boom gaat branden, en de uitpakdag zet je met één klik in je agenda. Vraag je naar een nummer dat helemaal geen kerstlied is? Dan krijg je gewoon het juridische oordeel, plus een kerstthermometer: *What a Wonderful World* scoort 3% ("Juridisch maakt het niet uit, de Kerstman wel.") en de boom krijgt dan geen slingers.

En dan het kerstdorp: een pixelig 3D-dorpje in MS-DOS-gamestijl waar je doorheen loopt (pijltjes of WASD, of de knoppen op je telefoon). Elk gebouw is een plek waar je het lied wilt gebruiken: een woonhuis waar je naar binnen kunt (met een laptop op de eettafel voor streamen en downloaden), een kerk, een school, een kantoor met kerstborrel, een opnameset voor de bedrijfsvideo, een winkel met kerstmarkt, een concertzaal en een drukkerij voor de kerstkaart. Groene ramen: mag zomaar. Oranje: met een licentie of vergoeding. Rood: alleen met toestemming van de rechthebbenden. Loop je naar binnen of naar de deur, dan lees je waarom, met het wetsartikel erbij. Onderweg kom je kerstbomen, sneeuwpoppen, kerstelfen, andere dorpelingen en de kerstman tegen. Op de minikaart klik je een plek aan om erheen te reizen. Nieuw is de platenzaak: daar lees je wat je met een plaat mag (thuis draaien altijd, kopiëren of samplen alleen met toestemming), met een tip om het persjaar op te zoeken.

Daarnaast krijg je een **rechtenstapel**: compositie, tekst, vertaling, arrangement, artiest en producent als losse lagen, elk met een eigen einddatum. Zo zie je meteen waarom een vrij lied in een bepaalde uitvoering toch beschermd kan zijn. Onder *Juridisch bekeken* staat een tabel **Wat mag wél?**: per handeling of het mag, welk recht speelt en welke licentie je nodig hebt (BumaStemra en Sena via mijnlicentie.nl, de uitgever of de platenmaatschappij). Bij een onbekende maker of een onzeker sterfjaar krijg je een marge in plaats van schijnzekerheid.

## Zo gebruik je hem

1. Download [`ICTRecht-silent-right.skill`](ICTRecht-silent-right.skill) en voeg hem toe aan Claude of ChatGPT (zie de [installatie-uitleg](../README.md#een-skill-installeren)).
2. Vraag bijvoorbeeld:
   - *"Is Stille Nacht al vrij? We willen de Nederlandse tekst op onze kerstkaart zetten."*
   - *"Mogen we op de kerstborrel Let It Snow van Dean Martin draaien en met z'n allen White Christmas zingen?"*
   - *"Maak een vrijcheck van mijn kerstplaylist: Last Christmas, Driving Home for Christmas, All I Want for Christmas Is You, Jingle Bells en Rudolph."*
   - *"Mogen we What a Wonderful World draaien op onze nieuwjaarsborrel?"*
3. Je krijgt het oordeel in de chat, met de rekensom, de wetsartikelen en wat het betekent voor jouw gebruik, plus een `…-cadeautjes.html`. Open die in je browser en klik op een cadeautje.

## Wat zit erin

| Bestand | Wat het is |
|---|---|
| `ICTRecht-silent-right.skill` | Kant-en-klaar bestand om te uploaden in Claude of ChatGPT |
| `silent-right/SKILL.md` | De instructies van de skill |
| `silent-right/scripts/vrijcheck.py` | Rekent per onderdeel en voor het hele lied uit wanneer het vrijkomt, met artikel en uitleg, en maakt de show. Alleen standaard-Python |
| `silent-right/assets/cadeautjes.html` | Sjabloon van de cadeautjesshow: boom, cadeautjes, aftelklok, tijdmachine, belletjes, het 3D-kerstdorp en een tabel *Juridisch bekeken* |
| `silent-right/assets/kerstdorp.js` | Het 3D-kerstdorp: gebouwen, interieur, bewoners, minikaart en besturing. Wordt door het script in de show gezet |
| `silent-right/assets/three.min.js` | three.js r159 (MIT-licentie, zie `three-LICENSE.txt`), meegeleverd zodat de show offline werkt |
| `silent-right/references/juridisch-kader.md` | De regels met wetsartikelen: art. 37, 38, 39, 40a, 42 en 51 Aw, art. 10 lid 2 Aw (vertalingen en arrangementen), art. 12 WNR (opnames), de Termijnrichtlijn en wanneer je eigenlijk toestemming nodig hebt (art. 12 lid 4 Aw) |
| `silent-right/references/bekende-kerstliederen.md` | Makers en sterfjaren van ruim twintig bekende kerstliederen en een paar beroemde opnames |
| `silent-right/references/invoer-json.md` | Het invoerformaat van het script |
| `silent-right/agents/openai.yaml` | Weergavenaam en korte omschrijving voor ChatGPT |
| `silent-right/evals/` | Vijf testcases: kerstborrel, Stille Nacht op de kerstkaart, een kerstplaylist, een niet-kerstnummer en een lied met een onzeker sterfjaar |

## Goed om te weten

- **De rekenregel.** 70 jaar na de dood van de maker, te tellen vanaf 1 januari van het jaar daarna (art. 37 Aw). Overleed de maker in 1994, dan is het werk vrij op 1 januari 2065.
- **Muziek met woorden.** Schreven twee mensen samen een lied, dan telt de langstlevende, voor muziek én tekst (art. 40a Aw). Ook de melodie zonder tekst komt dan niet eerder vrij. Was de tekst er eerst (zoals bij *Stille Nacht*), dan heeft elk onderdeel een eigen termijn.
- **Vertalingen en arrangementen** zijn zelfstandige werken (art. 10 lid 2 Aw). *Stille Nacht* is vrij, een moderne Nederlandse vertaling misschien niet.
- **Opnames** hebben eigen rechten: 70 jaar na uitbreng (art. 12 WNR). Opnames die in 1962 of eerder zijn uitgebracht, zijn vrij gebleven, want die waren al vrij toen de termijn in 2013 werd verlengd.
- **Amerikaanse klassiekers** zijn in de VS vrij 95 jaar na publicatie. Via art. 42 Aw kan dat in Nederland eerder vrij betekenen dan de EU-termijn. De skill noemt dat als *bonuscadeautje*, als indicatie: het hangt af van het land van eerste publicatie.
- **Thuis zingen mag altijd.** In familie- of vriendenkring zonder entree is er geen openbaarmaking (art. 12 lid 4 Aw). Ook gemeentezang in de kerk (art. 17c Aw) en zingen in de les (art. 12 lid 5 Aw) mogen. Een kantoorborrel, winkel of video online is in de regel wel openbaar. Downloaden voor jezelf mag, maar alleen uit een legale bron (art. 16c Aw, ACI Adam).
- **Uitvoerder is niet de maker.** Bing Crosby zong *White Christmas*, Irving Berlin schreef het.
- De skill citeert geen songteksten, alleen titels en makers.
- Voor het script moet code-uitvoering aanstaan (Python 3, geen extra pakketten). Zonder code-uitvoering rekent de skill met de hand en zegt hij dat erbij.
- Het blijft een hulpmiddel: makers en sterfjaren komen uit openbare bronnen. Check bij commercieel gebruik de credits en de rechthebbende.

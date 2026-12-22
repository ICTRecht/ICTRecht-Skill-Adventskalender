# Toetsingskader pre-DPIA

Dit is het kader dat het script toepast (de regels staan in `regels.json`). Lees dit als je zonder code-uitvoering werkt, of als de gebruiker vraagt waarom iets wel of niet meetelt.

## Beslisregel

1. **AP-lijst.** Valt de verwerking onder een van de 17 soorten verwerkingen op de lijst van de Autoriteit Persoonsgegevens? Dan is een DPIA verplicht.
2. **EDPB-criteria.** Zo niet: voldoet de verwerking aan twee of meer van de negen criteria uit de richtsnoeren van de Europese toezichthouders? Dan is een DPIA verplicht.
3. Uitkomst:
   - **DPIA verplicht**: een match op de AP-lijst, of twee of meer criteria.
   - **DPIA aanbevolen**: één criterium, of een twijfelgeval.
   - **DPIA niet verplicht**: geen match en minder dan twee criteria. Vrijwillig blijft altijd mogelijk.

Het is een vuistregel. Ook bij één criterium kan een DPIA nodig zijn, en de verwerkingsverantwoordelijke beslist zelf. Twijfel je, doe dan de DPIA: dat mag altijd.

De namen van de criteria sluiten aan bij hoe ICTRecht ze in DPIA's gebruikt.

## De negen EDPB-criteria

1. **Evaluatie of scoring**: mensen beoordelen op gedrag, voorkeuren, betrouwbaarheid, ook profileren en voorspellen.
2. **Geautomatiseerde besluitvorming met rechtsgevolg**: een volledig automatisch besluit met juridische of vergelijkbare gevolgen.
3. **Stelselmatige monitoring**: mensen observeren, volgen of controleren.
4. **Gevoelige gegevens**: bijzondere persoonsgegevens (artikel 9 AVG) of gegevens van zeer persoonlijke aard, zoals gezondheid, locatie of de inhoud van communicatie.
5. **Grootschalige verwerking**: veel betrokkenen, veel gegevens, lange duur of groot gebied.
6. **Koppeling of combinatie van datasets**: gegevens uit verschillende bronnen of voor verschillende doelen samenvoegen, op een manier die betrokkenen niet verwachten.
7. **Kwetsbare betrokkenen**: mensen die moeilijk kunnen weigeren of bezwaar maken, zoals kinderen.
8. **Nieuwe technologie**: technologie die nieuw is voor deze toepassing, of waarvan de risico's nog niet goed bekend zijn. Bij twijfel telt het mee.
9. **Blokkering van rechten of diensten**: de verwerking bepaalt of iemand toegang krijgt tot een dienst, recht of overeenkomst.

## De AP-lijst (17 soorten verwerkingen)

1. Heimelijk onderzoek
2. Zwarte lijsten
3. Fraudebestrijding
4. Kredietscores
5. Financiële situatie
6. Genetische persoonsgegevens
7. Gezondheidsgegevens
8. Samenwerkingsverbanden
9. Cameratoezicht
10. Flexibel cameratoezicht
11. Controle werknemers
12. Locatiegegevens
13. Communicatiegegevens
14. Internet of things (de AP noemt hier expliciet verbonden speelgoed)
15. Profilering
16. Observatie en beïnvloeding van gedrag
17. Biometrische gegevens

In deze skill tellen vooral nr. 1 (als de ontvanger niet weet wat het cadeau opmerkt), 7, 12, 13, 14 (de AP noemt verbonden speelgoed met name), 15, 16 en 17. Nr. 15 en 16 gaan over geautomatiseerde beoordeling en beïnvloeding van gedrag; die tellen bij emotieherkenning en als het cadeau de Kerstman vertelt of iemand lief was.

## Bronnen

- Autoriteit Persoonsgegevens, Besluit inzake lijst van verwerkingen van persoonsgegevens waarvoor een DPIA verplicht is, Stcrt. 2019, 64418.
- Artikel 29-werkgroep, Richtsnoeren voor gegevensbeschermingseffectbeoordelingen (WP 248 rev.01), overgenomen door de EDPB.
- AVG, artikel 35 en 36.

## Wat we toetsen: de keten buiten huis

De skill toetst wat er met de gegevens gebeurt in de gehele keten: van de fabrikant van het cadeau en eventuele onderaannemers, tot mogelijk zelfs de Kerstman. Dit als één geheel. Voor puur persoonlijk en huishoudelijk gebruik geldt de AVG niet (huishoudelijke uitzondering, artikel 2 lid 2 sub c AVG). Daarom ligt de focus op de gegevens die het huis na aanschaf verlaten en of anderen dan de ontvanger van het cadeau inzage krijgen in de persoonsgegevens:

- Worden er helemaal geen persoonsgegevens verwerkt bij gebruik van het cadeau? Dan staat de AVG niet meer in de weg aan speelplezier: **enkel nog inpakken** dus!
- Wel persoonsgegevens, maar wordt alles opgeslagen op het cadeau zelf (bijvoorbeeld een vingerafdrukslot dat de afdruk nergens heen stuurt), dan komt niemand buiten huis aan de gegevens: **geen DPIA nodig**, zolang het echt lokaal blijft. Een update, back-up of app kan dat veranderen wanneer anderen toegang kunnen krijgen tot de persoonsgegevens.
- Gaat er iets naar buiten, dan tellen 'grootschalige verwerking' (het cadeau ligt in de winkel; dus mogelijk worden gegevens van veel afnemers verwerkt) en 'gevoelige gegevens' (gesprekken, een gezichtsscan, emotieherkenning, medische informatie of een locatie) altijd mee. Twee criteria is genoeg: **DPIA verplicht**.

## Ouderen als kwetsbare groep

De richtsnoeren noemen ouderen als mogelijk kwetsbare groep. Bij een cadeau voor opa of oma telt dat criterium daarom mee, met die uitleg erbij.

## Risico's in de pre-DPIA

De skill noemt hooguit drie risico's, en de ernst is steeds "mogelijk": mogelijk hoog of mogelijk zeer hoog. De pre-DPIA rust op een paar antwoorden. Wat niet gevraagd is, nemen we aan als nog niet geregeld. Ernst is kans maal impact, en bij twijfel geldt de hogere score. Bij een kind, of opa of oma, gaat de ernst van een aantal risico's een stap omhoog. Zit er een risico "door de Kerstman" bij, dan staat er minstens één in de top drie, zodat zichtbaar blijft wat hij toevoegt.

## Wie moet de DPIA doen?

De DPIA-plicht rust op de verwerkingsverantwoordelijke. De skill zegt niet wie dat is: de Kerstman houdt niet van discussies over rolverdeling.

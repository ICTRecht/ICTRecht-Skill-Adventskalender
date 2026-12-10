# De drie standen

Elke stand doet alles van de stand eronder, plus meer. Bij elke stand geldt `geen-vuil.md`.

## Standje laag: de stofzuiger 🧹
**Wat:** alleen taal. Geen inhoudelijke wijzigingen, geen bepalingen weg.
- Wolwoorden uit `assets/wolwoorden.tsv` vervangen (let op de kolom "let op").
- Aanloopzinnen weg: "Partijen komen hierbij overeen dat", "Het is van belang om op te merken dat".
- Dubbele woorden weg: "aanvaardt en accepteert", "nietig en van generlei waarde", "dertig (30)" mag
  blijven (cijfer tussen haakjes is een bekende stijlkeuze, laat staan tenzij de gebruiker anders wil).
- Naamwoordstijl terug naar werkwoorden: "overgaan tot betaling" → "betalen".
- Dubbele ontkenningen recht: "niet onaannemelijk" → "aannemelijk" (alleen als de betekenis gelijk is).
- Zinnen blijven in principe heel. Splitsen mag als dat zonder inhoudsverschil kan.
- Soort in wijzigingen.json: `wollig`.

**Typisch resultaat:** 10-25% minder woorden, vuilscore 15-30 punten lager.

## Standje hoog: de hogedrukspuit 💦
**Wat:** laag + dood hout eruit. Bepalingen mogen weg als ze niets doen.
- **Dubbelop** (`dubbelop`): een bepaling die een andere bepaling herhaalt. Behoud de sterkste of
  meest volledige; schrap de andere. Check eerst of ze écht hetzelfde zeggen (8.1 "vertrouwelijk
  houden" en 8.2 "niet aan derden verstrekken" overlappen, maar 8.2 voegt een verbod toe; voeg samen
  in plaats van schrappen).
- **Ongebruikte definities** (`definitie`): de vuilmeter noemt ze. Schrap de definitie. Controleer
  ook bijlagen en enkelvoud/meervoud voordat je schrapt.
- **Dode verwijzingen** (`verwijzing`): verwijst de tekst naar een artikel dat niet bestaat, herstel
  de verwijzing als duidelijk is welk artikel bedoeld is. Is dat niet duidelijk, schrap de verwijzing
  alleen als de bepaling zonder ook werkt, en zet anders een opmerking (`let-op`).
- **Herhaling van de wet** (`wetsherhaling`): een zin die alleen herhaalt wat de wet al regelt en
  daar niets aan toevoegt (bijv. een overmachtsartikel dat letterlijk art. 6:75 BW overschrijft).
  Niet in een verwerkersovereenkomst (art. 28 lid 3 AVG). Wijkt de zin ook maar iets af van de wet,
  dan is het een afspraak en blijft hij staan.
- **Dode bepalingen** (`dood-hout`): bepalingen over iets wat in dit document niet voorkomt
  (bijv. een artikel over "het Kerstpakket" dat nergens wordt afgenomen), lege of tegenstrijdige
  restanten van een sjabloon.
- **Nummering:** schrap je een heel artikel of lid, kijk dan eerst of er naar de nummers die erna
  komen wordt verwezen (in dit document, in bijlagen, of mogelijk in andere documenten). Zo ja: nummer
  niet om, maar laat het nummer staan met "[vervallen]", of vervang de inhoud door een korte verwijzing
  (bijv. "6.1 Voor overmacht geldt artikel 6:75 BW."). Zo nee (bijv. definities aan het eind van een
  lijst of het laatste lid): schrappen en omnummeren mag. Zeg in de opmerking wat je deed.

**Typisch resultaat:** 20-35% minder woorden.

## Kärcher-modus 🚿
**Wat:** hoog + herschrijven naar taalniveau B1. Voor wie wil dat een niet-jurist het snapt.
- Korte zinnen, gemiddeld 15 woorden of minder, één gedachte per zin.
- Actief: "Leverancier bewaart de gegevens" in plaats van "De gegevens worden door Leverancier bewaard".
- Gewone woorden, maar **gedefinieerde begrippen en vaktermen met juridische lading blijven**
  ("ingebrekestelling", "verzuim", "grondslag"). Leg ze zo nodig uit in een bijzin, maar vervang ze niet.
- Mag één alinea opsplitsen in meerdere (gebruik `"na": p` voor de extra alinea's).
- Spreek de lezer aan waar dat past (privacyverklaring: "u"/"je" zoals het document al doet). In
  contracten blijven de partijnamen.
- Soort: `b1`. Geef in de toelichting kort wat er inhoudelijk hetzelfde bleef als dat niet vanzelf
  spreekt (bijv. "inspanningsverplichting behouden").
- **De grootste valkuil:** bij vereenvoudigen verschuift de betekenis. Controleer na het herschrijven
  elk artikel tegen `geen-vuil.md` paragraaf 2 (modaliteit, uitzonderingen, termijnen, uitsluitend,
  inspanning versus resultaat). Doe dat als aparte stap, niet tijdens het schrijven.

**Typisch resultaat:** 25-45% minder woorden, Flesch-Douma boven de 60.

## Per documenttype

| Type | Let vooral op |
|---|---|
| Contract / algemene voorwaarden | Hoofdletterbegrippen gelijk houden; nummering niet breken; exoneratie, battle of forms en termijnen intact. |
| Privacyverklaring | Alle verplichte art. 13/14-informatie blijft; per verwerking doel + grondslag; het gerechtvaardigd belang benoemd. Kärcher is hier vaak de beste stand (art. 12 AVG). |
| Advies / memo | Mate van zekerheid behouden; feiten, aannames en peildatum blijven; herhalingen en aanloopzinnen eruit. Conclusie bovenaan zetten is een goed advies, maar doe dat als opmerking, niet door te verplaatsen. |

# Rangorde bepalen

De rangorde komt eerst. Zonder rangorde kun je een conflict niet als opgelost of onopgelost aanmerken. Leg elke stap vast met een citaat. Een rangorde die je niet met een citaat kunt onderbouwen, bestaat niet: dan is het `onbeslist`.

## 1. Relaties afbakenen

Een relatie is één contractuele verhouding tussen twee partijen (afnemer en leverancier). Elk document hoort bij precies één relatie. Een raamovereenkomst met bijlagen, wijzigingen en verwerkersovereenkomst is één relatie. De klantovereenkomst en de inkoopovereenkomst daarachter zijn twee relaties: die vormen samen de keten.

## 2. Gronden, op volgorde van gewicht

**a. Voorrangsclausule in het hoofddocument.** Dit is meestal de basis. Controleer welke documenten hij noemt. Een document dat er niet in staat (vaak de verwerkersovereenkomst of een later toegevoegde bijlage) komt niet in de `paren` terecht. compare.py ziet het dan terecht als niet te vergelijken.

**b. Latere schriftelijke wijziging.** Een getekende wijziging gaat voor op wat zij wijzigt, maar alleen voor de bepalingen die zij wijzigt. Extraheer uit een wijzigingsdocument daarom alleen de bepalingen die het echt wijzigt. Controleer of het hoofddocument een vormvereiste stelt (schriftelijk, getekend door bevoegde personen) en of de wijziging daaraan voldoet. Twijfel daarover is een bevinding.

**c. Eigen voorrangsclaims in onderliggende documenten.** Bijvoorbeeld een verwerkersovereenkomst die "prevaleert voor zover het persoonsgegevens betreft", of een SLA die voorrang claimt voor incidenten. Als twee van zulke claims botsen, of als zo'n claim botst met de voorrangsclausule uit het hoofddocument: leg dat vast als `onbeslist` en los het niet zelf op. Benoem in de toelichting welke kant waarschijnlijker is en waarom.

**d. Geen clausule.** Dan beslist de uitleg (Haviltex-maatstaf; bij commerciële contracten tussen professionele partijen weegt de taalkundige betekenis zwaar). "Later gaat voor eerder" en "bijzonder gaat voor algemeen" zijn hulpmiddelen bij die uitleg, geen harde regels. Leg het vast als `onbeslist` met je inschatting in de toelichting.

**e. Algemene voorwaarden.**
- Zijn ze in een getekend document uitgesloten? Dan `verworpen`, met dat artikel als bron.
- Verwijzen aanbod en aanvaarding naar verschillende voorwaarden? Dan art. 6:225 lid 3 BW: de eerste verwijzing wint, tenzij bij de tweede de eerste uitdrukkelijk van de hand is gewezen.
- Bij internationale koop kan het Weens Koopverdrag een andere uitkomst geven. Signaleer dat.
- Twijfel over de terhandstelling (art. 6:233 sub b BW) is een bevinding, geen rangorde.

**f. Entire agreement-clausule.** E-mails, offertes, gespreksverslagen en side letters komen niet in de rangorde. Als ze iets anders lijken te regelen, noem dat dan als signaal in een bevinding (type `overlap` of `conflict_onopgelost`, met de clausule als bron). Of ze een afspraak bevatten, is een bewijsvraag.

**g. Ongetekende of ongedateerde stukken.** Neem ze op met een opmerking in de titel ("concept, niet getekend") en vraag de gebruiker of ze gelden.

## 3. Vastleggen

```json
"rangorde": {
  "paren": [{"hoger": "CR03", "lager": "RAAM", "grond": "...", "bron": {"document": "RAAM", "vindplaats": "art. 2.3", "citaat": "..."}}],
  "onbeslist": [{"documenten": ["VWO", "SLA"], "toelichting": "...", "bronnen": [{"document": "...", "vindplaats": "...", "citaat": "..."}]}],
  "verworpen": [{"document": "AVW", "grond": "...", "bron": {"document": "RAAM", "vindplaats": "art. 2.4", "citaat": "..."}}]
}
```

Paren hoeven niet transitief volledig te zijn. compare.py berekent zelf dat A boven C gaat als A boven B en B boven C gaat.

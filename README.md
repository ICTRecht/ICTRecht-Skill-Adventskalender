# ICTRecht Skill-adventskalender 2026

Elke werkdag een deurtje open, elke werkdag een nieuwe ICTRecht-skill.

Van 1 tot en met 24 december verschijnt hier iedere werkdag een skill voor Claude en ChatGPT, 18 deurtjes in totaal: een klein pakketje instructies dat je AI-assistent leert hoe hij een specifieke taak op de ICTRecht-manier doet. Download het `.skill`-bestand van de dag, voeg het toe aan Claude of ChatGPT en je kunt meteen aan de slag.

## De kalender

| Dag | Skill | Wat het doet |
|---:|---|---|
| 1 | [AI Wrapped](dag-01/) | Jouw jaaroverzicht met AI, als swipebare Wrapped in ICTRecht-huisstijl |
| 2 | [Jouw glazen bol voor 2027](dag-02/) | Een persoonlijk visiedocument (Word) met toetsbare verwachtingen voor volgend jaar, op basis van je eigen AI-gesprekken |
| 3 | [Termijnen rond de feestdagen](dag-03/) | Rekent juridische termijnen exact uit, inclusief kerst, oud en nieuw en brugdagen |
| 4 | [Gedichtenhulp](dag-04/) | Persoonlijke Sinterklaas- en kerstgedichten op basis van een kort interview, plus rijmhulp bij lastige regels |
| 5 | [Contractpakketanalyse](dag-05/) | Analyseert een pakket samenhangende contracten: rangorde, wat er nu geldt, conflicten en hiaten, en waar de keten niet sluit, als dashboard en pdf-rapport |
| 6 | [Kerst out-of-office](dag-06/) | Drie grappige afwezigheidsberichten voor de feestdagen, één op rijm, gepersonaliseerd met wat je AI-assistent al over je weet |
| 7 | [Grinch Code](dag-07/) | Een chagrijnige, sarcastische programmeermaat die moppert, sneert en je code roast, maar het werk gewoon goed doet |
| 8 | [Na-aap-detector](dag-08/) | Legt twee teksten of beelden naast elkaar, meet wat overeenkomt en toetst dat aan het auteursrecht na het Mio-arrest, met een risico-inschatting en een kerstoordeel |
| 9 | [Sneeuwbol](dag-09/) | Een geanimeerde sneeuwbol die bij elke schud een juridisch dilemma onthult over de AVG, AI Act, NIS2, auteursrecht of ICT-contracten, met antwoord en bron |
| 10 | [Jaarrapportage](dag-10/) | Een kort, zakelijk jaarverslag (Word, maximaal vijf pagina's) van wat je dit jaar deed, voor wie en met welk resultaat, op basis van je eigen AI-gesprekken |
| 11 | [Goede voornemens naar OKR](dag-11/) | Zet één goed voornemen voor je werk in een paar klikvragen om in een OKR met projectcanvas, als Word-document van één pagina |
| 12 | [AI-geletterdheid](dag-12/) | Helpt je organisatie artikel 4 van de AI-verordening in te richten: een AI-geletterdheidsplan, een curriculum per rol en niveau en een visuele roadmap |
| 13 | [Silent Right](dag-13/) | Is dit kerstlied al vrij? Rekent per componist, tekstschrijver, vertaler en opname exact uit wanneer het auteursrecht verloopt, met een kerstboom vol cadeautjes en een aftelklok |
| 14 | [Kerstvakantie-leeslijst](dag-14/) | Een persoonlijke leeslijst voor de kerstvakantie als feestelijke boekenkast: de uitspraken, besluiten en artikelen van dit jaar die passen bij je eigen AI-gesprekken, met een leesplan van 27 december tot en met 1 januari |
| 15 | [De Kerstrechtbank](dag-15/) | Beslecht je feestdagenruzie, van de laatste oliebol tot de afwas, met een plechtig-absurd vonnis van mr. R. Rendier, kantonrechter bij de Rechtbank Noordpool |
| 16 | [Pre-DPIA voor de Kerstman](dag-16/) | Toetst in een paar vragen of je kerstcadeau, van AI-knuffel tot smartwatch, een DPIA nodig heeft, met de grootste risico's, klikbare 'wat als'-knoppen en een boze, blije of twijfelende Kerstman |
| 17 | [Volgend boek advies](dag-17/) | Helpt je kiezen welk boek je nu gaat lezen, uit je eigen stapel of als nieuwe tip op basis van je stemming en recente favorieten: één duidelijke keuze met twee alternatieven |
| 18 | [Een schone lei voor 2027](dag-18/) | Zoekt in je gesprekken van de afgelopen maanden naar werk dat is blijven liggen, maakt er een aanvinklijst van voor de rustige dagen tussen kerst en oud en nieuw en doet voor de klussen die je kiest alvast het voorwerk |

## Een skill installeren

Elke skill werkt in Claude én in ChatGPT. Het is hetzelfde `.skill`-bestand, je uploadt het alleen op een andere plek.

**In Claude (claude.ai of de Claude-app)**

1. Open de map van de dag, bijvoorbeeld [`dag-01`](dag-01/), en download het `.skill`-bestand.
2. Ga in Claude naar *Settings* › *Capabilities* › *Skills*.
3. Kies *Upload skill* en selecteer het gedownloade bestand.
4. Begin een nieuw gesprek. Claude herkent vanzelf wanneer de skill van pas komt, maar je kunt hem ook gewoon bij naam vragen.

**In ChatGPT**

1. Open de map van de dag, bijvoorbeeld [`dag-01`](dag-01/), en download het `.skill`-bestand.
2. Ga in ChatGPT naar *Skills* en kies *Add* › *Upload from your computer*.
3. Selecteer het gedownloade bestand. ChatGPT controleert het bestand even voordat de skill beschikbaar is.
4. Begin een nieuw gesprek en vraag om de skill, bijvoorbeeld *"Maak mijn AI Wrapped"*.

Skills uploaden in ChatGPT kan op dit moment met een Business-, Enterprise- of Edu-account. Heb je een persoonlijk account, maak dan een Project aan, voeg de `SKILL.md` uit de skill-map toe als projectbestand en plak de tekst ervan in de instructies van het project.

**In Claude Code**

Kopieer de skill-map (de map met `SKILL.md` erin) naar `~/.claude/skills/`. Bijvoorbeeld voor dag 1:

```bash
cp -R dag-01/ai-wrapped ~/.claude/skills/ai-wrapped
```

**Elders**

Een skill is gewoon een map met een `SKILL.md` en eventueel een `assets`-map. Elke omgeving die dat formaat ondersteunt kan de map rechtstreeks gebruiken.

## Hoe de repo is opgebouwd

```
dag-01/
  README.md                      uitleg van de skill van die dag
  ICTRecht-ai-wrapped.skill      kant-en-klaar uploadbestand voor Claude en ChatGPT
  ai-wrapped/
    SKILL.md                     de instructies
    assets/                      templates en andere bestanden die de skill gebruikt
dag-02/
  ...
scripts/
  package-skill.sh               maakt van een skill-map een .skill-bestand
```

Ieder deurtje krijgt zijn eigen map `dag-XX`. Daarin staat altijd de uitgepakte skill (zodat je kunt lezen en aanpassen wat hij doet) én het `.skill`-bestand om direct te uploaden.

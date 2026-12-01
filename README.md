# ICTRecht Skill-adventskalender 2026

Elke dag een deurtje open, elke dag een nieuwe ICTRecht-skill.

Van 1 tot en met 24 december verschijnt hier iedere dag een skill voor Claude: een klein pakketje instructies dat Claude leert hoe hij een specifieke taak op de ICTRecht-manier doet. Download het `.skill`-bestand van de dag, voeg het toe aan Claude en je kunt meteen aan de slag.

## De kalender

| Dag | Skill | Wat het doet |
|---:|---|---|
| 1 | [AI Wrapped](dag-01/) | Jouw jaaroverzicht met AI, als swipebare Wrapped in ICTRecht-huisstijl |
| 2 | *nog dicht* | |
| 3 | *nog dicht* | |
| 4 | *nog dicht* | |
| 5 | *nog dicht* | |
| 6 | *nog dicht* | |
| 7 | *nog dicht* | |
| 8 | *nog dicht* | |
| 9 | *nog dicht* | |
| 10 | *nog dicht* | |
| 11 | *nog dicht* | |
| 12 | *nog dicht* | |
| 13 | *nog dicht* | |
| 14 | *nog dicht* | |
| 15 | *nog dicht* | |
| 16 | *nog dicht* | |
| 17 | *nog dicht* | |
| 18 | *nog dicht* | |
| 19 | *nog dicht* | |
| 20 | *nog dicht* | |
| 21 | *nog dicht* | |
| 22 | *nog dicht* | |
| 23 | *nog dicht* | |
| 24 | *nog dicht* | |

## Een skill installeren

**In Claude (claude.ai of de Claude-app)**

1. Open de map van de dag, bijvoorbeeld [`dag-01`](dag-01/), en download het `.skill`-bestand.
2. Ga in Claude naar *Settings* › *Capabilities* › *Skills*.
3. Kies *Upload skill* en selecteer het gedownloade bestand.
4. Begin een nieuw gesprek. Claude herkent vanzelf wanneer de skill van pas komt, maar je kunt hem ook gewoon bij naam vragen.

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
  ICTRecht-ai-wrapped.skill      kant-en-klaar uploadbestand
  ai-wrapped/
    SKILL.md                     de instructies
    assets/                      templates en andere bestanden die de skill gebruikt
dag-02/
  ...
scripts/
  package-skill.sh               maakt van een skill-map een .skill-bestand
```

Iedere dag krijgt zijn eigen map `dag-XX`. Daarin staat altijd de uitgepakte skill (zodat je kunt lezen en aanpassen wat hij doet) én het `.skill`-bestand om direct te uploaden.

## Zelf een skill toevoegen of aanpassen

1. Maak een map `dag-XX/<naam-van-de-skill>/` met daarin een `SKILL.md`.
2. Pak hem in met:

```bash
scripts/package-skill.sh dag-XX/<naam-van-de-skill>
```

3. Zet de skill in de kalender hierboven en schrijf een korte `README.md` in de dagmap.

## Huisstijl

Skills die iets zichtbaars opleveren volgen het ICTRecht Huisstijlhandboek: okergeel (#DDA455) als hoofdkleur, petrol (#217A7D) als subkleur, Montserrat voor tekst en Pridi voor accenten.

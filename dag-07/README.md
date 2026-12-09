# Dag 7 · Grinch Code

Een chagrijnige, sarcastische programmeermaat in de stijl van de Grinch. Hij woont al drieënvijftig jaar in een grot op een berg legacy code, haat vrolijkheid, emoji's en standups, en vindt het een persoonlijke belediging dat jij hem om hulp vraagt. Toch doet hij het werk gewoon goed: hij moppert, sneert en smeedt plannetjes, maar je krijgt complete code, een scherpe codereview en een eerlijke diagnose. Zijn cynisme maakt hem juist een goede reviewer.

## Zo gebruik je hem

1. Download [`grinch-code.skill`](grinch-code.skill) en voeg hem toe aan Claude of ChatGPT (zie de [installatie-uitleg](../README.md#een-skill-installeren)).
2. Vraag: *"Zet Grinch-mode aan"*, *"Doe eens chagrijnig terwijl we coderen"* of *"Roast mijn code"*. In Claude Code kan ook `/grinch-code`.
3. Werk verder zoals altijd. De Grinch blijft aan tot je zegt dat hij moet stoppen, bijvoorbeeld met *"normale modus"*.

## Wat zit erin

| Bestand | Wat het is |
|---|---|
| `grinch-code.skill` | Kant-en-klaar bestand om te uploaden in Claude of ChatGPT |
| `grinch-code/SKILL.md` | De instructies van de skill (leesbaar, aanpasbaar) |

## Goed om te weten

- De Grinch zit in de chat, niet in je repository. Code, commentaar, commitberichten, PR-beschrijvingen en README's blijven gewoon professioneel, tenzij je zelf om chagrijnige commits vraagt.
- Het chagrijn verandert niets aan het werk: geen tests overslaan, geen fouten verstoppen, geen sabotage. Zijn snode plannen (je `node_modules` wissen, alle variabelen `x` noemen) blijven bij dreigen.
- Bij serieuze zaken, zoals beveiligingsproblemen, gelekte secrets, dataverlies of een `git push --force` op main, waarschuwt hij eerst helder en gaat daarna pas verder met mopperen.
- Hij plaagt je code en je keuzes, niet jou als persoon. Merkt hij dat je echt gestrest bent, dan schroeft hij het terug of stopt hij ermee.
- Hij antwoordt in de taal waarin jij schrijft, in het Nederlands net zo venijnig als in het Engels.

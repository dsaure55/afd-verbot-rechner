# Was wäre, wenn die AfD vor der nächsten Wahl verboten würde?

Ein allgemein verständlicher Wenn-dann-Rechner. Er spielt ein Gedankenexperiment durch: Die AfD wird vor der nächsten Bundestagswahl verboten. Was passiert dann mit den Mehrheiten im Bundestag?

**Zum Rechner:** https://dsaure55.github.io/afd-verbot-rechner/

Ein Szenario-Modell zum Durchdenken. Keine Prognose, keine Wahlempfehlung und kein Urteil darüber, ob ein Verbot geboten ist. Version 1.1, Stand: 19. Dezember 2026.

## Inhalt

| Datei | Inhalt |
|---|---|
| `index.html` | Der Rechner (eine Datei, kein Build-Schritt) |
| `METHODIK.md` | Vollständige Modellbeschreibung: Formeln, Parameter, Quellen, Belegstärke, Referenzergebnisse, bekannte Schwächen |
| `data/parameter.json` | Alle Parameter und Szenarien maschinenlesbar |
| `referenz/modell.py` | Unabhängige Referenzimplementierung in Python (nur Standardbibliothek, fester Seed) |
| `referenz/test_modell.py` | Tests (Sainte-Laguë, Summen, Grenzfälle, Reproduzierbarkeit) |
| `referenz/erwartet.json` | Erwartete Werte des Referenzlaufs, gegen die Webseite abgeglichen |

## Nachrechnen

```
python3 referenz/modell.py
python3 referenz/test_modell.py
```

## Rückmeldungen

Fehler, Einwände und bessere Daten bitte als Issue: https://github.com/dsaure55/afd-verbot-rechner/issues

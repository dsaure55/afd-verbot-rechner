# Methodik: Szenario-Rechner „Was wäre, wenn die AfD vor der nächsten Wahl verboten würde?“

Stand: 19. Dezember 2026 · Version 1.2 · Rechner: https://dsaure55.github.io/afd-verbot-rechner/

Dieses Dokument beschreibt das Modell vollständig, damit es extern nachgerechnet und kritisiert werden kann. Alle Zahlen der Webseite lassen sich mit der Referenzimplementierung in `referenz/modell.py` reproduzieren. Sie braucht nur die Python-Standardbibliothek.

## 1. Zweck und Abgrenzung

Der Rechner ist ein **Wenn-dann-Modell**. Er beantwortet die Frage: *Wenn die AfD vor der nächsten Bundestagswahl verboten würde und sich ihre Wähler auf eine bestimmte Weise neu verteilen, welche Sitzverteilung und welche rechnerischen Mehrheiten ergäben sich dann?*

Er beantwortet ausdrücklich **nicht**:

- ob die AfD verfassungswidrig ist oder verboten werden sollte (das entscheidet das Bundesverfassungsgericht nach Verfassungsrecht, nicht nach Wahlfolgen),
- wann ein Verbot käme (ein Urteil vor 2029 ist unwahrscheinlich),
- wie sich Wähler tatsächlich verhalten würden (die Aufteilung ist eine Annahme, keine Messung).

## 2. Notation

| Symbol | Bedeutung |
|---|---|
| $P$ | bestehende Parteien: Union, SPD, Grüne, Linke, BSW, FDP, Sonstige |
| $b_p$ | Umfrageanteil von Partei $p$ in % (Ausgangslage, auf 100 normiert) |
| $A$ | Umfrageanteil der AfD in % |
| $n_v$ | Anteil der AfD-Wähler, die nicht wählen (in %) |
| $n_f$ | Anteil der AfD-Wähler, die eine Auffangpartei wählen (in %) |
| $w_p$ | relatives Gewicht für den Wechsel zu Partei $p$ |
| $z$ | zusätzlicher Zulauf zur Auffangpartei aus anderen Parteien (Prozentpunkte) |
| $k$ | Konzentration der Dirichlet-Verteilung (Unsicherheit der Annahmen) |

## 3. Modell Schritt für Schritt

### 3.1 Aufteilung der AfD-Wähler (Erwartungswert)

Ist $n_v + n_f > 100$, wird $n_f$ auf $100 - n_v$ gekürzt. Der Rest $r = 100 - n_v - n_f$ verteilt sich proportional zu den Gewichten. Der Erwartungsvektor der Aufteilung (Summe 1) ist

$$\mu = \tfrac{1}{100}\left(n_v,\; n_f,\; r \cdot \tfrac{w_{p_1}}{\sum w},\; \dots,\; r \cdot \tfrac{w_{p_7}}{\sum w}\right).$$

### 3.2 Ein Simulationsdurchgang

1. **Umfragefehler:** Für jede Partei inklusive AfD wird $\tilde b_p = \max\!\left(0,\; b_p + \varepsilon_p\right)$ mit $\varepsilon_p \sim N(0, \sigma_p^2)$, $\sigma_p = \max(0{,}8;\; 0{,}06 \cdot b_p)$ gezogen und anschließend auf 100 normiert. Die Fehler sind unabhängig.
2. **Aufteilung:** $f \sim \text{Dirichlet}(k \cdot \mu)$, jedes $\alpha$ mindestens 0,02.
3. **Stimmen:** $v_p = \tilde b_p + \tilde A \cdot f_{p}$ für $p \in P$, $v_{\text{Auffang}} = \tilde A \cdot f_{n_f}$.
4. **Zulauf (optional):** Für $z > 0$ wird $z$ proportional von allen $v_p$ abgezogen und $v_{\text{Auffang}}$ zugeschlagen.
5. **Gültige Stimmen:** Die Nichtwähler fallen heraus. Gültig sind $100 - \tilde A \cdot f_{n_v}$, alle $v$ werden darauf normiert. Der Rückgang der Wahlbeteiligung ist $\tilde A \cdot f_{n_v}$ (Prozentpunkte, bezogen auf alle bisherigen Wähler).
6. **Sitze:** 630 Sitze nach Sainte-Laguë (Höchstzahlverfahren, Divisoren 0,5; 1,5; 2,5 …) auf alle Parteien mit mindestens 5 %. „Sonstige“ ist ein Sammelposten vieler Kleinparteien und bekommt nie Sitze.
7. **Mehrheiten:** Eine Koalition hat eine Mehrheit, wenn sie mindestens 316 Sitze hat.

Standard sind 2.500 Durchgänge.

### 3.3 Ausgaben

| Ausgabe | Definition |
|---|---|
| Mittleres Ergebnis | Median über alle Durchgänge |
| Spanne | 10. bis 90. Perzentil (8 von 10 Durchgängen) |
| Einzugschance | Anteil der Durchgänge mit Stimmenanteil ≥ 5 % |
| Mehrheitschance | Anteil der Durchgänge mit ≥ 316 Sitzen |
| Sitzverteilung „nach dem Verbot“ | Sainte-Laguë auf die Mediananteile |
| Verbale Einordnung | ≥ 90 %: sehr wahrscheinlich; 60 bis < 90 %: wahrscheinlich; > 40 bis < 60 %: offen; > 10 bis 40 %: unwahrscheinlich; ≤ 10 %: sehr unwahrscheinlich |

### 3.4 Faustregel

Ab welchem Anteil $n_f^*$ (von 100 AfD-Wählern) kommt die Auffangpartei bei gegebener Nichtwahl über 5 %? Ohne Zufall gilt

$$n_f^* = \frac{5 \cdot (100 - A \cdot n_v / 100) - 100 \cdot z}{A}.$$

### 3.5 Szenario-Karte

Deterministisch (ohne Zufall) für $n_v, n_f \in \{0, 10, \dots, 60\}$ mit den übrigen Einstellungen. Kategorien: Union und SPD haben ≥ 316 Sitze; sonst Union, SPD und Grüne; sonst keine der beiden. Felder mit $n_v + n_f > 100$ entfallen.

## 4. Parameter und Belegstärke

| Annahme | Startwert | Grundlage | Belegstärke |
|---|---|---|---|
| Verbot vor der nächsten Wahl | ja | Gedankenexperiment | Annahme |
| Ausgangslage | Mittelwert von 8 Instituten, Mitte Dez. 2026: AfD 28,0; Union 20,1; Grüne 15,5; SPD 13,8; Linke 10,3; FDP 3,4; BSW 3,1; Sonstige 5,8 | wahlrecht.de; BSW nur von 4 Instituten ausgewiesen | teilweise |
| Umfragefehler | $\sigma = \max(0{,}8;\; 0{,}06 \cdot b)$ | übliche Abweichung Umfrage–Wahlergebnis | gut |
| Nichtwahl $n_v$ | 35 % | KAS 2021: 50 % der AfD-Anhänger ohne Zweitpräferenz; INSA 2025: 30 % würden nicht wählen; weitere Befragung (zitiert bei Volksverpetzer): rund 46 % | teilweise |
| Auffangpartei $n_f$ | 25 % | Vlaams Blok/Vlaams Belang (BE), Batasuna (ES), DKP nach KPD-Verbot; Ersatzorganisationen nach § 33 PartG verboten | Schätzung |
| Gewichte des Rests | Union 45, Sonstige 18, BSW 12, SPD 10, FDP 8, Linke 5, Grüne 2 | Richtung: KAS 2021 (Union häufigste Zweitpräferenz); widersprochen von INSA 2025 (BSW vorn, Union 8 %); Höhe geschätzt | Schätzung |
| Zulauf $z$ | 0 | keine Daten | Schätzung |
| Unsicherheit $k$ | 60 („mittel“); 300 / 15 für gering / hoch | Setzung | Annahme |
| Wahlrecht | 630 Sitze, Sainte-Laguë, 5 %-Hürde | geltendes Bundeswahlrecht, vereinfacht | gut |

### Szenarien

| Szenario | $n_v$ | $n_f$ | $z$ | Gewichte (Union/SPD/Grüne/Linke/BSW/FDP/Sonst.) |
|---|---|---|---|---|
| Startwerte | 35 | 25 | 0 | 45/10/2/5/12/8/18 |
| Zurück zur Herkunft | 40 | 19 | 0 | 29/22/5/5/0/20/19 |
| Auffangpartei etabliert sich | 20 | 60 | 1 | 45/10/2/5/12/8/18 |
| Rückzug und Zersplitterung | 50 | 10 | 0 | 30/8/1/5/14/7/35 |
| Laut Umfrage (INSA 2025) | 30 | 0 | 0 | 8/4/3/4/24/8/19 |
| Rückkehr zur Mitte | 25 | 5 | 0 | 65/12/2/4/7/6/4 |

„Zurück zur Herkunft“ leitet sich aus der Bertelsmann-Schätzung der Wählerwanderung 2025 ab: Stammwähler (38 %) je zur Hälfte Nichtwahl und Auffangpartei; Zugänge aus dem Nichtwählerlager und Erstwähler zurück in die Nichtwahl; Zugänge von anderen Parteien proportional zurück. Annahme: Die Zugewinne seit 2025 folgen demselben Muster.

„Laut Umfrage (INSA 2025)“ übernimmt die berichteten Anteile einer INSA-Umfrage für die Bild-Zeitung (Mai 2025) direkt: 30 % Nichtwahl, 24 % BSW, je 8 % Union und FDP, je 4 % SPD und Linke, 3 % Grüne. Die rund 19 % ohne Angabe werden als Kleinparteien gezählt; sie könnten auch Unentschlossene oder Nichtwähler sein. Eine Auffangpartei stand nicht zur Auswahl, deshalb ist $n_f = 0$. Plausibilitätsprüfung: Das Szenario ergibt für das BSW rund 11 %, genau den Wert, den die Umfrage selbst für eine Wahl ohne AfD auswies.

## 5. Referenzergebnisse

Ausgangslage Mittelwert, Unsicherheit mittel, 2.500 Durchgänge, `seed=1`. Mehrheitschancen in %:

| Szenario | Union + SPD | Union + Grüne | Union + SPD + Grüne | SPD + Grüne + Linke | Union + Auffang | Auffangpartei (Median) | Rückgang Beteiligung |
|---|---|---|---|---|---|---|---|
| Startwerte | 66 | 77 | 100 | 86 | 0 | 7,6 % | 9,7 Pp. |
| Zurück zur Herkunft | 72 | 70 | 100 | 99 | 0 | 5,9 % | 11,2 Pp. |
| Auffangpartei etabliert sich | 1 | 5 | 100 | 34 | 40 | 18,9 % | 5,5 Pp. |
| Rückzug und Zersplitterung | 88 | 95 | 100 | 100 | 0 | 3,1 % | 13,9 Pp. |
| Laut Umfrage (INSA 2025) | 11 | 25 | 100 | 94 | 0 | 0 % | 8,3 Pp. |
| Rückkehr zur Mitte | 100 | 100 | 100 | 87 | 0 | 1,4 % | 7,0 Pp. |

**Hinweis zur Lesart:** Ein großer Teil der Mehrheitsverschiebung entsteht durch *verlorene Stimmen*. In den Startwerten liegen Sonstige, BSW und FDP zusammen bei rund 18 % der gültigen Stimmen und bekommen meist keine Sitze. Dadurch reichen schon gut 41 % der gültigen Stimmen für eine Mehrheit der Sitze. Wie BSW und FDP an der 5 %-Hürde abschneiden, beeinflusst die Ergebnisse deshalb stark.

## 6. Validierung

### Selbst nachrechnen

```
python3 referenz/modell.py                       # alle Szenarien
python3 referenz/modell.py --basis afd_hoch_insa --unsicherheit hoch --n 10000 --seed 7
python3 referenz/test_modell.py                  # 7 Tests
```

Alle Parameter stehen in `data/parameter.json`. Erwartete Werte für den Referenzlauf stehen in `referenz/erwartet.json`.

### Was die Tests prüfen

- Sainte-Laguë gegen Handrechnungen, darunter ein Fall, in dem D'Hondt anders verteilen würde
- 5 %-Hürde und Ausschluss des Sammelpostens „Sonstige“
- Summen: Anteile ergeben 100 %, Sitze ergeben 630
- Grenzfall: Gehen alle AfD-Wähler nicht wählen, bleiben die Verhältnisse der übrigen Parteien unverändert
- Die Faustregel ist exakt die 5 %-Schwelle
- Reproduzierbarkeit der Referenzergebnisse

### Abgleich Webseite und Referenz

Die Webseite (JavaScript, `index.html`) und die Referenz (Python) wurden am 19.12.2026 unabhängig abgeglichen. Die Szenario-Karten waren in allen fünf Szenarien identisch. Die Mehrheitschancen wichen um höchstens 2 Prozentpunkte voneinander ab, was bei 2.500 Durchgängen und unterschiedlichem Zufall dem Monte-Carlo-Fehler entspricht (Standardfehler bis etwa 1 Prozentpunkt).

### Vorschläge für externe Prüfung

1. Gewichte durch gemessene Werte ersetzen, zum Beispiel aus der GLES (Wahlwahrscheinlichkeit je Partei für AfD-Anhänger) oder aus direkten Umfragen zum Verbotsfall.
2. Sensitivität für die 5 %-Hürde von BSW und FDP prüfen.
3. Korrelierte Umfragefehler (statt unabhängiger) testen.
4. Direktmandate und Grundmandatsklausel ergänzen.

## 7. Bekannte Schwächen und offene Punkte

- **Die Datenlage zur Kernfrage ist dünn und widersprüchlich.** Die Gewichte der Startwerte stützen sich in der Richtung auf die KAS-Studie von Februar 2021, als die AfD bei rund 10 % lag. Die einzige gefundene direkte Umfrage zum Verbotsfall (INSA 2025, als Szenario eingebaut) sieht das BSW statt der Union als Hauptziel. Mit diesen Werten wird eine Mehrheit von Union und SPD unwahrscheinlich (11 %), während sie in den Startwerten wahrscheinlich ist (66 %). Eine weitere, hier nicht geprüfte Umfrage der Zeit soll die FDP als erste Anlaufstelle sehen. Eine aktuelle, repräsentative Befragung zur Frage „Was würden Sie nach einem Verbot wählen?“ wäre der wichtigste nächste Schritt.
- **Sonstige** werden als ein Posten modelliert. Eine einzelne Kleinpartei, die über 5 % springt, ist nicht abgebildet, außer als „Auffangpartei“.
- **Unabhängige Umfragefehler.** In der Praxis sind Fehler oft korreliert, zum Beispiel zwischen Lagern.
- **Dirichlet-Struktur.** Die Unsicherheit der Aufteilung ist über einen einzigen Parameter $k$ gesteuert, unabhängig von der Belegstärke der einzelnen Annahmen.
- **Nur eine Wahl, keine Dynamik.** Studien zu Verboten (Arenas 2021 zu Batasuna; Kao u. a., Arbeitspapier 2026, zu 1.850 Verboten) zeigen, dass Effekte sich über mehrere Wahlen verändern.
- **Bund statt Länder.** In Ostdeutschland wären die Effekte viel größer.
- **Vereinfachtes Wahlrecht.** Keine Direktmandate, keine Grundmandatsklausel, keine SSW-Ausnahme.

## 8. Änderungen

- **1.2 (19.12.2026):** Szenario „Laut Umfrage (INSA 2025)“ ergänzt. Belegstärke der Union-Annahme auf „Schätzung“ herabgestuft, KAS-Studie überall mit Jahr 2021 gekennzeichnet.
- **1.1 (19.12.2026):** Fehler behoben: Der Sammelposten „Sonstige“ bekam Sitze, sobald er zusammen 5 % erreichte. Das verringerte die Sitze aller anderen Parteien und unterschätzte die Mehrheitschancen deutlich (zum Beispiel Union + SPD in den Startwerten 66 % statt 10 %). Referenzimplementierung, Tests und diese Methodik ergänzt. Verbale Schwellen im Glossar präzisiert.
- **1.0 (19.12.2026):** Erste Veröffentlichung.

## 9. Quellen

- wahlrecht.de, Sonntagsfragen aller Institute, Stand Mitte Dezember 2026: https://www.wahlrecht.de/umfragen/index.htm
- Konrad-Adenauer-Stiftung, Viola Neu: Des Wählers Herz (Februar 2021): https://www.kas.de/de/einzeltitel/-/content/des-waehlers-herz
- Bertelsmann-Stiftung: Wohin des Weges? Wählerwanderungen bei der Bundestagswahl 2025 (Einwurf 01/2026): https://www.bertelsmann-stiftung.de/fileadmin/files/BSt/Publikationen/GrauePublikationen/EINWURF_01_2026_Waehlerwanderung.pdf
- INSA für Bild, Mai 2025, berichtet in: https://jungefreiheit.de/politik/deutschland/2025/so-wuerden-die-deutschen-nach-einem-afd-verbot-waehlen/
- Arenas (2021): Party Bans: Deterrence or Backlash? Evidence from the Basque Country, Quarterly Journal of Political Science: https://doi.org/10.1561/100.00018119
- Kao u. a. (2026), Arbeitspapier zu Parteiverboten: https://andrew-kao.github.io/files/party_bans_20261102.pdf
- § 33 Parteiengesetz (Ersatzorganisationen): https://www.gesetze-im-internet.de/partg/__33.html
- beck-aktuell, Interview mit Markus Thiel zu Mandatsverlust und Neuwahlen: https://www.beck-aktuell.de/heute-im-recht/rechtspolitik-gesetzgebung/interview-afd-verbot-neuwahlen-misstrauensvotum-bundestag-mehrheit-2025-07-24
- GLES bei GESIS: https://www.gesis.org/gles

## 10. Rückmeldungen

Fehler, Einwände und bessere Daten bitte als Issue in diesem Repository: https://github.com/dsaure55/afd-verbot-rechner/issues

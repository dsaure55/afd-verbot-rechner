"""Referenzimplementierung des AfD-Verbot-Szenario-Rechners.

Rechnet dasselbe Modell wie index.html, aber in Python und mit festem
Zufalls-Seed, damit Ergebnisse unabhängig nachgeprüft werden können.
Nur Python-Standardbibliothek, keine weiteren Pakete nötig.

Aufruf:
    python3 referenz/modell.py                  # alle Szenarien, Ausgangslage Mittelwert
    python3 referenz/modell.py --seed 7 --n 10000

Methodik: siehe METHODIK.md
"""
import argparse
import json
import random
from pathlib import Path

PARAM = json.loads((Path(__file__).resolve().parent.parent / "data" / "parameter.json").read_text(encoding="utf-8"))
PARTEIEN = PARAM["parteien"]
OHNE_SITZE = set(PARAM["ohne_sitze"])


def sainte_lague(anteile, sitze=PARAM["sitze"], huerde=PARAM["huerde_prozent"]):
    """Höchstzahlverfahren nach Sainte-Laguë (Divisoren 0,5; 1,5; 2,5 ...).

    Teilnehmen alle Parteien mit Anteil >= Hürde, außer Sammelposten
    ohne Sitze ("sonst"). Gleichstand wird wie in index.html zugunsten
    der zuerst aufgeführten Partei entschieden.
    """
    teilnehmer = [k for k, v in anteile.items() if k not in OHNE_SITZE and v >= huerde]
    erg = {k: 0 for k in teilnehmer}
    for _ in range(sitze):
        best, bester_wert = None, -1.0
        for k in teilnehmer:
            wert = anteile[k] / (2 * erg[k] + 1)
            if wert > bester_wert:
                best, bester_wert = k, wert
        erg[best] += 1
    return erg


def mittelwerte(szenario):
    """Erwartete Aufteilung der AfD-Wähler (als Anteile, Summe 1).

    Reihenfolge: Nichtwahl, Auffangpartei, dann PARTEIEN.
    Liegen Nichtwahl + Auffang über 100, wird der Auffang-Anteil gekürzt.
    """
    nv = szenario["nichtwahl"]
    nf = min(szenario["auffang"], 100 - nv)
    rest = 100 - nv - nf
    w = szenario["gewichte"]
    wsum = sum(w[p] for p in PARTEIEN) or 1
    return [nv / 100, nf / 100] + [rest * w[p] / wsum / 100 for p in PARTEIEN]


def anteile_nach_verbot(basis, f, zulauf_pp):
    """Stimmenanteile (% der gültigen Stimmen) für eine gegebene Aufteilung f."""
    a = basis["afd"]
    v = {p: basis[p] + a * f[2 + i] for i, p in enumerate(PARTEIEN)}
    v["auffang"] = a * f[1]
    if zulauf_pp > 0:
        summe = sum(v[p] for p in PARTEIEN)
        for p in PARTEIEN:
            v[p] -= zulauf_pp * v[p] / summe
        v["auffang"] += zulauf_pp
    gueltig = 100 - a * f[0]
    return {k: x / gueltig * 100 for k, x in v.items()}, a * f[0]


def normiert(basis):
    s = sum(basis.values())
    return {k: v / s * 100 for k, v in basis.items()}


def deterministisch(basis, szenario):
    """Rechnung ohne Zufall: Anteile und Sitze bei genau den Mittelwerten."""
    b = normiert(basis)
    anteile, verlust = anteile_nach_verbot(b, mittelwerte(szenario), szenario["zulauf_pp"])
    return anteile, sainte_lague(anteile), verlust


def dirichlet(rng, alpha):
    g = [rng.gammavariate(max(a, PARAM["dirichlet_alpha_min"]), 1.0) for a in alpha]
    s = sum(g)
    return [x / s for x in g]


def simulation(basis, szenario, konzentration=60, n=PARAM["durchgaenge"], seed=1):
    rng = random.Random(seed)
    b0 = normiert(basis)
    mean = mittelwerte(szenario)
    uf = PARAM["umfragefehler"]
    schluessel = PARTEIEN + ["auffang"]
    anteile = {k: [] for k in schluessel}
    sitze = {k: [] for k in schluessel}
    koal = [0] * len(PARAM["koalitionen"])
    verluste = []
    for _ in range(n):
        b = {}
        for k, v in b0.items():
            sd = max(uf["sd_min_prozentpunkte"], uf["sd_relativ"] * v)
            b[k] = max(0.0, v + rng.gauss(0, sd))
        b = normiert(b)
        f = dirichlet(rng, [m * konzentration for m in mean])
        a, verlust = anteile_nach_verbot(b, f, szenario["zulauf_pp"])
        s = sainte_lague(a)
        verluste.append(verlust)
        for k in schluessel:
            anteile[k].append(a[k])
            sitze[k].append(s.get(k, 0))
        for j, c in enumerate(PARAM["koalitionen"]):
            if sum(s.get(k, 0) for k in c) >= PARAM["mehrheit_sitze"]:
                koal[j] += 1
    return anteile, sitze, [x / n for x in koal], verluste


def quantil(werte, p):
    s = sorted(werte)
    return s[min(len(s) - 1, int(p * len(s)))]


def verbal(p):
    if p >= 0.9:
        return "sehr wahrscheinlich"
    if p >= 0.6:
        return "wahrscheinlich"
    if p > 0.4:
        return "offen"
    if p > 0.1:
        return "unwahrscheinlich"
    return "sehr unwahrscheinlich"


def faustregel(basis, nichtwahl, zulauf_pp=0.0):
    """Ab wie vielen von 100 AfD-Wählern kommt die Auffangpartei über 5 %?"""
    b = normiert(basis)
    a = b["afd"]
    gueltig = 100 - a * nichtwahl / 100
    return max(0.0, min(100.0, (5 * gueltig - 100 * zulauf_pp) / a))


def karte(basis, szenario, schritte=(0, 10, 20, 30, 40, 50, 60)):
    """Szenario-Karte: Kategorie je (Nichtwahl, Auffang)-Feld.

    c1 = Union + SPD >= 316 Sitze, c2 = erst Union + SPD + Grüne,
    c3 = auch das reicht nicht, None = Feld unmöglich (Summe > 100).
    Zeilen von oben (Auffang 60) nach unten (Auffang 0).
    """
    raster = []
    for y in reversed(schritte):
        zeile = []
        for x in schritte:
            if x + y > 100:
                zeile.append(None)
                continue
            sz = dict(szenario, nichtwahl=x, auffang=y)
            a, s, _ = deterministisch(basis, sz)
            us = s.get("union", 0) + s.get("spd", 0)
            if us >= PARAM["mehrheit_sitze"]:
                zeile.append("c1")
            elif us + s.get("gruene", 0) >= PARAM["mehrheit_sitze"]:
                zeile.append("c2")
            else:
                zeile.append("c3")
        raster.append(zeile)
    return raster


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--basis", default="mittel_8_institute", choices=PARAM["ausgangslagen"].keys())
    ap.add_argument("--unsicherheit", default="mittel", choices=PARAM["unsicherheit_konzentration"].keys())
    ap.add_argument("--n", type=int, default=PARAM["durchgaenge"])
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    basis = PARAM["ausgangslagen"][args.basis]
    k = PARAM["unsicherheit_konzentration"][args.unsicherheit]
    for name, sz in PARAM["szenarien"].items():
        anteile, sitze, koal, verl = simulation(basis, sz, k, args.n, args.seed)
        print(f"\n== {name} (Ausgangslage {args.basis}, Unsicherheit {args.unsicherheit}, n={args.n}, seed={args.seed})")
        for p in sorted(anteile, key=lambda p: -quantil(anteile[p], .5)):
            einzug = sum(x >= 5 for x in anteile[p]) / args.n if p != "sonst" else 0
            print(f"  {p:8s} Median {quantil(anteile[p], .5):5.1f} %  (80 %: {quantil(anteile[p], .1):4.1f}–{quantil(anteile[p], .9):4.1f})"
                  f"  Sitze {quantil(sitze[p], .5):3d}  Einzug {einzug:4.0%}")
        print(f"  Rückgang Wahlbeteiligung (Median): {quantil(verl, .5):.1f} Prozentpunkte")
        print(f"  Faustregel Auffangpartei: ab {faustregel(basis, min(sz['nichtwahl'], 100), sz['zulauf_pp']):.0f} von 100 AfD-Wählern")
        for c, p in zip(PARAM["koalitionen"], koal):
            print(f"  Mehrheit {' + '.join(c):24s} {p:5.1%}  {verbal(p)}")


if __name__ == "__main__":
    main()

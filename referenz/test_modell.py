"""Tests für die Referenzimplementierung. Aufruf: python3 referenz/test_modell.py

Prüft das Sitzzuteilungsverfahren an bekannten Beispielen, innere
Konsistenz des Modells und die Übereinstimmung mit referenz/erwartet.json
(dessen Karten gegen die Webseite index.html abgeglichen wurden).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modell as m  # noqa: E402

ERW = json.loads((Path(__file__).resolve().parent / "erwartet.json").read_text(encoding="utf-8"))
BASIS = m.PARAM["ausgangslagen"]["mittel_8_institute"]


def test_sainte_lague_proportional():
    assert m.sainte_lague({"union": 50, "spd": 30, "gruene": 20}, sitze=10) == {"union": 5, "spd": 3, "gruene": 2}


def test_sainte_lague_nicht_dhondt():
    # Sainte-Laguë: 3/2/2. D'Hondt ergäbe 4/2/1.
    assert m.sainte_lague({"union": 53, "spd": 24, "gruene": 23}, sitze=7) == {"union": 3, "spd": 2, "gruene": 2}


def test_huerde_und_sonstige():
    s = m.sainte_lague({"union": 40, "spd": 30, "fdp": 4.9, "sonst": 25.1})
    assert "fdp" not in s and "sonst" not in s
    assert sum(s.values()) == 630


def test_anteile_summieren_zu_100():
    for sz in m.PARAM["szenarien"].values():
        a, s, _ = m.deterministisch(BASIS, sz)
        assert abs(sum(a.values()) - 100) < 1e-9
        assert sum(s.values()) == 630


def test_ohne_verbot_effekt():
    # Wenn alle AfD-Wähler nicht wählen, behalten die anderen ihr Verhältnis zueinander.
    sz = {"nichtwahl": 100, "auffang": 0, "zulauf_pp": 0, "gewichte": {p: 1 for p in m.PARAM["parteien"]}}
    a, _, verlust = m.deterministisch(BASIS, sz)
    b = m.normiert(BASIS)
    assert abs(verlust - b["afd"]) < 1e-9
    assert abs(a["union"] / a["spd"] - b["union"] / b["spd"]) < 1e-9
    assert a["auffang"] == 0


def test_faustregel_ist_schwelle():
    for sz in m.PARAM["szenarien"].values():
        f = m.faustregel(BASIS, sz["nichtwahl"], sz["zulauf_pp"])
        knapp_drunter = dict(sz, auffang=f - 0.01)
        knapp_drueber = dict(sz, auffang=f + 0.01)
        assert m.deterministisch(BASIS, knapp_drunter)[0]["auffang"] < 5
        assert m.deterministisch(BASIS, knapp_drueber)[0]["auffang"] > 5


def test_erwartete_werte():
    for name, sz in m.PARAM["szenarien"].items():
        e = ERW["szenarien"][name]
        a, s, _ = m.deterministisch(BASIS, sz)
        for k, v in e["anteile_deterministisch"].items():
            assert abs(a[k] - v) < 1e-3, (name, k)
        assert {k: v for k, v in s.items()} == e["sitze_deterministisch"], name
        assert m.karte(BASIS, sz) == e["karte"], name
        _, _, koal, _ = m.simulation(BASIS, sz, 60, 2500, seed=1)
        assert [round(p, 4) for p in koal] == e["koalitionen_seed1_n2500"], name


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print("ok ", t.__name__)
    print(f"{len(tests)} Tests bestanden")

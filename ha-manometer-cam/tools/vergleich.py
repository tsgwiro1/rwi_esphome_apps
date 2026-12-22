#!/usr/bin/env python3
"""Vergleicht die C++-Auswertung der Komponente mit zeiger.py.

Aufruf: vergleich.py testbilder/*.jpg

Rechnet jedes Bild mit beiden Fassungen, die lesbaren zusätzlich mit
versetztem Zeiger über die ganze Skala.
"""
import os
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
sys.dont_write_bytecode = True
pfade, sys.argv = sys.argv[1:], sys.argv[:1]
import pruefen as p
import zeiger as z

QUELLE = os.path.join(HIER, "..", "components", "manometer")
with tempfile.TemporaryDirectory() as t:
    prog = os.path.join(t, "vergleich")
    subprocess.run(["clang++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-fsanitize=address,undefined", "-I", QUELLE,
                    os.path.join(HIER, "vergleich.cpp"), os.path.join(QUELLE, "zeiger.cpp"), "-o", prog], check=True)
    faelle = []
    for pfad in pfade:
        bild = p.Image.open(pfad).convert("RGB")
        if bild.size != (800, 600):
            continue
        faelle.append((os.path.basename(pfad), bild))
        try:
            e = z.ablesen(bild)
        except z.Ungueltig:
            continue
        for i in range(0, 41, 2):
            faelle.append((f"{os.path.basename(pfad)} auf {i / 10:.1f} bar",
                           p.versetzen(bild, e["mitte"], e["winkel"], p.winkel_zu(i / 10))))
    skala = [str(v) for punkt in z.SKALA for v in punkt]
    aus = subprocess.run([prog, *skala], input=b"".join(b.tobytes() for _, b in faelle), capture_output=True, check=True)
    zeilen = aus.stdout.decode().splitlines()
    assert len(zeilen) == len(faelle)
    groesste, gelesen, falsch = 0.0, 0, 0
    for (name, bild), zeile in zip(faelle, zeilen):
        cpp, grund = zeile.split(";")
        try:
            py = z.ablesen(bild)["bar"]
        except z.Ungueltig as g:
            if grund == "OK":
                falsch += 1
                print(f"ABWEICHUNG {name}: C++ {cpp}, Python verworfen: {g}")
            continue
        gelesen += 1
        if grund != "OK" or abs(py - float(cpp)) > 0.002:
            falsch += 1
            print(f"ABWEICHUNG {name}: C++ {cpp} {grund}, Python {py:.4f}")
        else:
            groesste = max(groesste, abs(py - float(cpp)))
    print(f"{len(faelle)} Bilder, davon {gelesen} lesbar, {falsch} Abweichungen, grösster Unterschied {groesste:.4f} bar")
    sys.exit(falsch > 0)

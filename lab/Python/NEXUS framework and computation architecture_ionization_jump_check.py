#!/usr/bin/env python3
"""Independent first-ionization-energy check against value-then-view closures.

Data: NIST Atomic Spectra Database, Ionization Energies Data, neutral atoms
(H through Fr; Z=1..87), values in eV.  Source table queried 2026-10-14:
https://physics.nist.gov/cgi-bin/ASD/ie.pl?at_num_out=on&biblio=on&e_out=0&el_name_out=on&level_out=on&shells_out=on&spectra=H-DS+i&unc_out=on&units=1

The closure list is fixed independently by the uploaded Madelung-order script:
Z = 2, 10, 18, 36, 54, 86. No ionization-energy value is fitted.
This checks a qualitative prediction (local rises and post-closure resets), not
an energy model and not a derivation of numerical ionization energies.
"""
from dataclasses import dataclass
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUTDIR = Path(__file__).resolve().parent

@dataclass(frozen=True)
class Atom:
    z: int
    symbol: str
    name: str
    ie1_ev: float

# NIST ASD neutral-atom first ionization energies, Z=1..87.
# Each value is the first ionization energy in eV.
RAW = [
("H","Hydrogen",13.598434599702), ("He","Helium",24.587389011),
("Li","Lithium",5.391714996), ("Be","Beryllium",9.322699),
("B","Boron",8.298019), ("C","Carbon",11.2602880),
("N","Nitrogen",14.53413), ("O","Oxygen",13.618055),
("F","Fluorine",17.42282), ("Ne","Neon",21.564541),
("Na","Sodium",5.13907696), ("Mg","Magnesium",7.646236),
("Al","Aluminum",5.985769), ("Si","Silicon",8.15168),
("P","Phosphorus",10.486686), ("S","Sulfur",10.3600167),
("Cl","Chlorine",12.967633), ("Ar","Argon",15.7596119),
("K","Potassium",4.34066373), ("Ca","Calcium",6.1131549210),
("Sc","Scandium",6.56149), ("Ti","Titanium",6.828120),
("V","Vanadium",6.746187), ("Cr","Chromium",6.76651),
("Mn","Manganese",7.4340380), ("Fe","Iron",7.9024681),
("Co","Cobalt",7.88101), ("Ni","Nickel",7.639878),
("Cu","Copper",7.726380), ("Zn","Zinc",9.394197),
("Ga","Gallium",5.9993020), ("Ge","Germanium",7.899435),
("As","Arsenic",9.78855), ("Se","Selenium",9.752368),
("Br","Bromine",11.81381), ("Kr","Krypton",13.9996055),
("Rb","Rubidium",4.1771281), ("Sr","Strontium",5.69486745),
("Y","Yttrium",6.21726), ("Zr","Zirconium",6.634126),
("Nb","Niobium",6.75885), ("Mo","Molybdenum",7.09243),
("Tc","Technetium",7.11938), ("Ru","Ruthenium",7.36050),
("Rh","Rhodium",7.45890), ("Pd","Palladium",8.336839),
("Ag","Silver",7.576234), ("Cd","Cadmium",8.993820),
("In","Indium",5.7863558), ("Sn","Tin",7.343918),
("Sb","Antimony",8.608389), ("Te","Tellurium",9.009808),
("I","Iodine",10.451236), ("Xe","Xenon",12.1298437),
("Cs","Cesium",3.89390572743), ("Ba","Barium",5.2116646),
("La","Lanthanum",5.5769), ("Ce","Cerium",5.5386),
("Pr","Praseodymium",5.4702), ("Nd","Neodymium",5.52475),
("Pm","Promethium",5.58187), ("Sm","Samarium",5.643722),
("Eu","Europium",5.670385), ("Gd","Gadolinium",6.14980),
("Tb","Terbium",5.8638), ("Dy","Dysprosium",5.939061),
("Ho","Holmium",6.0215), ("Er","Erbium",6.1077),
("Tm","Thulium",6.184402), ("Yb","Ytterbium",6.254160),
("Lu","Lutetium",5.425871), ("Hf","Hafnium",6.825070),
("Ta","Tantalum",7.549571), ("W","Tungsten",7.86403),
("Re","Rhenium",7.83352), ("Os","Osmium",8.43823),
("Ir","Iridium",8.96702), ("Pt","Platinum",8.95883),
("Au","Gold",9.225554), ("Hg","Mercury",10.437504),
("Tl","Thallium",6.1082873), ("Pb","Lead",7.4166799),
("Bi","Bismuth",7.285516), ("Po","Polonium",8.418070),
("At","Astatine",9.31751), ("Rn","Radon",10.74850),
("Fr","Francium",4.0727411),
]
ATOMS = [Atom(i+1, *v) for i, v in enumerate(RAW)]
CLOSURES = {2:"He", 10:"Ne", 18:"Ar", 36:"Kr", 54:"Xe", 86:"Rn"}

assert len(ATOMS) == 87 and [a.z for a in ATOMS] == list(range(1, 88))
assert all(ATOMS[z-1].symbol == symbol for z, symbol in CLOSURES.items())

ie = np.array([a.ie1_ev for a in ATOMS], dtype=float)
delta = np.diff(ie)  # delta[z-1] = IE1(Z+1) - IE1(Z), for Z=1..86
# For a closure at Z, entering delta index Z-2; leaving delta index Z-1.
rows = []
for z, sym in CLOSURES.items():
    rise = float(ie[z-1] - ie[z-2])
    reset = float(ie[z] - ie[z-1])
    rows.append({"closure_Z":z,"noble_gas":sym,"IE_before_eV":float(ie[z-2]),
                 "IE_closure_eV":float(ie[z-1]),"IE_after_eV":float(ie[z]),
                 "rise_into_closure_eV":rise,"drop_after_closure_eV":reset})

# Rank each selected transition against all adjacent transitions in Z=1..87.
positive_steps = [(float(v), i+1) for i, v in enumerate(delta) if v > 0]
negative_steps = [(float(v), i+1) for i, v in enumerate(delta) if v < 0]
positive_steps.sort(reverse=True)
negative_steps.sort(key=lambda item: item[0])  # most negative first
for r in rows:
    entering_z = r["closure_Z"] - 1
    leaving_z = r["closure_Z"]
    r["rise_rank_among_positive_steps"] = next(i for i, (_, z) in enumerate(positive_steps, 1) if z == entering_z)
    r["drop_rank_among_negative_steps"] = next(i for i, (_, z) in enumerate(negative_steps, 1) if z == leaving_z)

assert all(r["rise_into_closure_eV"] > 0 for r in rows)
assert all(r["drop_after_closure_eV"] < 0 for r in rows)
# Key observed check: the six closure->next-element drops are the six largest negative steps.
assert sorted(r["drop_rank_among_negative_steps"] for r in rows) == list(range(1, 7))

csv_path = OUTDIR / "ionization_jump_results.csv"
with csv_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader(); writer.writerows(rows)

print("NIST first-ionization-energy jump check (neutral atoms, Z=1..87)")
print("Independent predicted noble-gas closures:", list(CLOSURES.keys()))
print("No model parameter was fitted to ionization energies.\n")
print(" Z  gas  IE(prev)    IE(gas)    IE(next)   rise-in    reset-out  rise-rank  drop-rank")
for r in rows:
    print(f"{r['closure_Z']:2d}  {r['noble_gas']:>2s}  {r['IE_before_eV']:9.6f}  {r['IE_closure_eV']:9.6f}  "
          f"{r['IE_after_eV']:9.6f}  {r['rise_into_closure_eV']:+8.6f}  {r['drop_after_closure_eV']:+9.6f}  "
          f"{r['rise_rank_among_positive_steps']:9d}  {r['drop_rank_among_negative_steps']:9d}")
print("\nKEY RESULT: all six transitions into predicted closures rise; all six next-step resets are the six largest negative adjacent IE1 changes in Z=1..87.")
print("This validates the qualitative closure/reset signature. It does NOT derive the numeric IE values or the quantum-mechanical cause of the pattern.")
print(f"CSV: {csv_path}")

# Figure: IE1 sequence and adjacent differences, with predicted closure edges marked.
fig, axes = plt.subplots(2, 1, figsize=(10, 6.8), sharex=True, gridspec_kw={"height_ratios":[1.5,1]})
zs = np.arange(1, len(ie)+1)
axes[0].plot(zs, ie, marker=".", ms=3, lw=0.9, color="#2b6cb0")
axes[0].scatter(list(CLOSURES.keys()), [ie[z-1] for z in CLOSURES], s=32, color="#c05621", zorder=3, label="Predicted closure")
for z, sym in CLOSURES.items():
    axes[0].axvline(z, color="#a0aec0", lw=0.6, ls=":")
axes[0].set_ylabel("First ionization energy (eV)")
axes[0].set_title("Value–view closure check against NIST neutral-atom ionization energies")
axes[0].legend(frameon=False, ncol=1)
step_z = np.arange(1, len(ie))
colors = ["#2f855a" if d > 0 else "#9b2c2c" for d in delta]
axes[1].bar(step_z, delta, color=colors, width=0.82)
for z in CLOSURES:
    axes[1].axvline(z-1, color="#c05621", lw=1.0, ls="--")
    axes[1].axvline(z, color="#c05621", lw=1.0, ls=":")
axes[1].set_ylabel(r"$\Delta IE_1$ (eV)")
axes[1].set_xlabel("Atomic number Z; each bar is IE₁(Z+1) − IE₁(Z)")
axes[1].axhline(0, color="#1f2933", lw=0.6)
axes[1].set_xlim(1, 87)
fig.tight_layout()
fig_path = OUTDIR / "ionization_jump_check.png"
fig.savefig(fig_path, dpi=220)
plt.close(fig)
print(f"Figure: {fig_path}")

"""Known-answer tests for every program, run on the real TI-BASIC code.

Each case: program, the keys typed (menu picks and inputs, in order),
and what must appear on screen. "=x" means a whole screen line equals x;
anything else must appear somewhere in a line. "ERROR" means the program
must show its own error message (lines starting "ERROR") and not crash.
Answers were worked out by hand or with exact formulas, not by the program.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from tibasic import run, load_sources, TIError, NeedInput

SRC, _G = load_sources()
# Each program must work alone on the calculator: test with only that
# program loaded (CHEMCALC gets the others, since it launches them).
ALONE = {k: v for k, v in SRC.items() if k not in _G["HELPERS"]}

T = []


def t(prog, keys, *want):
    T.append((prog, keys, want))


# ---------- DENSITY ----------
t("DENSITY", [1, "10", "2"], "=5")
t("DENSITY", [1, "10.5", "3"], "=3.5")
t("DENSITY", [2, "2.7", "10"], "=27")
t("DENSITY", [3, "54", "2.7"], "=20")
t("DENSITY", [4, "20.0", "27.5"], "=7.5")
t("DENSITY", [5, "2", "3", "4"], "=24")
t("DENSITY", [5, "1.5", "2.5", "4"], "=15")
t("DENSITY", [1, "10", "0"], "ERROR")
t("DENSITY", [1, "⁻5", "2"], "ERROR")
t("DENSITY", [3, "5", "0"], "ERROR")
t("DENSITY", [4, "30", "20"], "ERROR")
t("DENSITY", [5, "2", "⁻3", "4"], "ERROR")

# ---------- UNITCONV ----------
t("UNITCONV", [1, 1, 4, "2.5"], "=2500")
t("UNITCONV", [1, 7, 8, "3"], "=3000")
t("UNITCONV", [1, 9, "9", 4, "1"], "=1000000000")
t("UNITCONV", [1, 4, 9, "⁻9", "1"], "=1000000000")
t("UNITCONV", [1, 6, 1, "250"], "=.0025")
t("UNITCONV", [2, "60", "5280", "1", "1", "60", "0"], "=5280")
t("UNITCONV", [2, "10", "2", "0", "4", "0"], "ERROR", "=5")
t("UNITCONV", [3, "3", 4, 5, "1"], "=1000")
t("UNITCONV", [3, "3", 2, 4, "1"], "=1000000")
t("UNITCONV", [3, "2", 1, 2, "1"], "=1000000")
t("UNITCONV", [3, "5"], "ERROR")
t("UNITCONV", [4, 1, "25"], "=298")
t("UNITCONV", [4, 2, "300"], "=27")
t("UNITCONV", [4, 3, "100"], "=212")
t("UNITCONV", [4, 4, "212"], "=100")
t("UNITCONV", [4, 3, "⁻40"], "=⁻40")
t("UNITCONV", [4, 1, "⁻300"], "ERROR")
t("UNITCONV", [4, 2, "⁻5"], "ERROR")
t("UNITCONV", [4, 4, "⁻500"], "ERROR")

# ---------- SIGFIGS ----------
for s, n in [("0.00450", 3), ("100", 1), ("100.", 3), ("1.0060", 5), ("6.022ᴇ23", 4),
             ("⁻25.0", 3), ("-25.0", 3), ("4500", 2), ("0.1", 1), ("70.", 2), ("1,000", 1), ("1E3", 1)]:
    t("SIGFIGS", [1, s], f"={n}")
for s in ["abc", "1.2.3", "", "5-3", "."]:
    t("SIGFIGS", [1, s], "ERROR")
t("SIGFIGS", [2, "3.14159", "3"], "=3.14", "=3.14x10^0")
t("SIGFIGS", [2, "1234", "2"], "=1200", "=1.2x10^3")
t("SIGFIGS", [2, "0.0004567", "2"], "=0.00046", "=4.6x10^⁻4")
t("SIGFIGS", [2, "99.96", "3"], "=100.", "=1.00x10^2")
t("SIGFIGS", [2, "⁻2.345", "2"], "=⁻2.3")
t("SIGFIGS", [2, "6.0221408ᴇ23", "4"], "=6.022x10^23")
t("SIGFIGS", [2, "123456789012", "10"], "=123456789000", "=1.234567890x10^11")
t("SIGFIGS", [2, "0", "3"], "=0")
t("SIGFIGS", [2, "5", "0"], "ERROR")
t("SIGFIGS", [2, "5", "2.5"], "ERROR")
t("SIGFIGS", [2, "5", "11"], "ERROR")
t("SIGFIGS", [3, "2.5", "3.42", 1], "=8.6")
t("SIGFIGS", [3, "10.0", "3.0", 2], "=3.3")
t("SIGFIGS", [3, "4.56", "1.4", 1], "=6.4")
t("SIGFIGS", [3, "100", "3.00", 1], "=300")
t("SIGFIGS", [3, "10.0", "0", 2], "ERROR")
t("SIGFIGS", [3, "abc", "2"], "ERROR")
t("SIGFIGS", [4, "12.11", "18.0", 1], "=30.1")
t("SIGFIGS", [4, "10.0", "9.99", 2], "=0.0")
t("SIGFIGS", [4, "1.234", "100", 1], "=101")
t("SIGFIGS", [4, "0.12", "0.034", 1], "=0.15")
t("SIGFIGS", [4, "5.5", "⁻10.25", 1], "=⁻4.8")
t("SIGFIGS", [4, "1.5", "2.5", 1], "=4.0")
t("SIGFIGS", [4, "x", "2"], "ERROR")

# ---------- ACCPREC ----------
t("ACCPREC", ["{2.3,2.34,2.33}", "2.35", "5"], "=1.13", "=1.72", "ACCURATE AND PRECISE")
t("ACCPREC", ["{10,20}", "15", "5"], "=0", "=66.67", "ACCURATE ONLY")
t("ACCPREC", ["{20,20.1}", "15", "5"], "PRECISE ONLY")
t("ACCPREC", ["{10,30}", "40", "5"], "NEITHER")
t("ACCPREC", ["{5}", "5", "5"], "ACCURATE AND PRECISE")
t("ACCPREC", ["{1,2}", "0", "5"], "ERROR")
t("ACCPREC", ["{1,⁻1}", "1", "5"], "ERROR")
t("ACCPREC", ["{1,2}", "1", "⁻5"], "ERROR")

# ---------- ATOM ----------
t("ATOM", [1, "6", "14", "0"], "NEUTRONS:  8", "ELECTRONS: 6", "ELEMENT:   C")
t("ATOM", [1, "0", "CL", "35", "⁻1"], "PROTONS:   17", "NEUTRONS:  18", "ELECTRONS: 18", "GAINED 1 e-")
t("ATOM", [1, "0", "FE", "56", "3"], "ELECTRONS: 23", "LOST 3 e-")
t("ATOM", [1, "6", "5", "0"], "ERROR")
t("ATOM", [1, "8", "16", "9"], "ERROR")
t("ATOM", [1, "0", "XX"], "NOT FOUND")
t("ATOM", [1, "2.5"], "ERROR")
t("ATOM", [1, "119"], "NOT FOUND")
t("ATOM", [2, "11", "12", "10"], "ELEMENT: Na", "MASS #: 23", "CHARGE: 1")
t("ATOM", [2, "17", "18", "18"], "CHARGE: ⁻1")
t("ATOM", [2, "0", "1", "1"], "ERROR")
t("ATOM", [2, "119", "1", "1"], "ERROR")
t("ATOM", [2, "6", "⁻1", "6"], "ERROR")
t("ATOM", [3, "{62.93,64.93}", "{69.15,30.85}"], "=63.547")
t("ATOM", [3, "{62.93,64.93}", "{.6915,.3085}"], "=63.547")
t("ATOM", [3, "{1,2}", "{0,0}"], "ERROR")
t("ATOM", [3, "{1,2}", "{1}"], "NOT SAME LENGTH")
t("ATOM", [4, "63.546", "62.93", "64.93"], "=69.2", "=30.8")
t("ATOM", [4, "10", "10", "10"], "ERROR")
t("ATOM", [4, "70", "62.93", "64.93"], "ERROR")

# ---------- NUCLEAR ----------
t("NUCLEAR", [1, "238", "92", 1], "MASS #:   234", "ATOMIC #: 90", "ELEMENT:  Th")
t("NUCLEAR", [1, "14", "6", 2], "MASS #:   14", "ATOMIC #: 7", "ELEMENT:  N")
t("NUCLEAR", [1, "11", "6", 3], "ATOMIC #: 5", "ELEMENT:  B")
t("NUCLEAR", [1, "60", "27", 4], "ATOMIC #: 27", "ELEMENT:  Co")
t("NUCLEAR", [1, "7", "4", 5], "ATOMIC #: 3", "ELEMENT:  Li")
t("NUCLEAR", [1, "5", "2", 6], "MASS #:   4", "ELEMENT:  He")
t("NUCLEAR", [1, "5", "3", 7], "MASS #:   4", "ELEMENT:  He")
t("NUCLEAR", [1, "4", "2", 1], "ERROR")
t("NUCLEAR", [1, "300", "118", 2], "ERROR")
t("NUCLEAR", [1, "10", "12", 1], "ERROR")
t("NUCLEAR", [2, "234", "90", 1], "MASS #:   238", "ATOMIC #: 92", "ELEMENT:  U")
t("NUCLEAR", [2, "14", "7", 2], "ATOMIC #: 6", "ELEMENT:  C")
t("NUCLEAR", [2, "4", "118", 1], "ERROR")
t("NUCLEAR", [3, "238", "92", "234", "90"], "ALPHA")
t("NUCLEAR", [3, "14", "6", "14", "7"], "BETA")
t("NUCLEAR", [3, "10", "5", "9", "4"], "PROTON")
t("NUCLEAR", [3, "10", "5", "10", "4"], "POSITRON")
t("NUCLEAR", [3, "10", "5", "5", "2"], "NOT ONE SINGLE")
t("NUCLEAR", [4, 1, "100", "30", "10"], "=3", "=12.5")
t("NUCLEAR", [4, 2, "12.5", "30", "10"], "=100")
t("NUCLEAR", [4, 3, "100", "12.5", "10"], "=3", "=30")
t("NUCLEAR", [4, 4, "100", "25", "20"], "=2", "=10")
t("NUCLEAR", [4, 5, "100", "25"], "=2", "=25")
t("NUCLEAR", [4, 1, "100", "30", "0"], "ERROR")
t("NUCLEAR", [4, 4, "100", "100", "20"], "ERROR")
t("NUCLEAR", [4, 3, "10", "20", "5"], "ERROR")
t("NUCLEAR", [4, 5, "0", "5"], "ERROR")
t("NUCLEAR", [4, 1, "⁻5", "1", "1"], "ERROR")

# ---------- WAVE ----------
t("WAVE", [1, "5ᴇ14"], "=3.313ᴇ⁻19")
t("WAVE", [2, "3.313ᴇ⁻19"], "=5ᴇ14")
t("WAVE", [3, "6ᴇ14"], "=5ᴇ⁻7")
t("WAVE", [4, "5ᴇ⁻7"], "=6ᴇ14")
t("WAVE", [5, "5ᴇ⁻7"], "=3.9756ᴇ⁻19")
t("WAVE", [6, "3.9756ᴇ⁻19"], "=5ᴇ⁻7")
for k in range(1, 7):
    t("WAVE", [k, "0"], "ERROR")
    t("WAVE", [k, "⁻1"], "ERROR")

# ---------- ECONFIG ----------
t("ECONFIG", [1, "26", "0"], "=1s2 2s2 2p6 3s2 3p6 4s2 3d6 ", "=[Ar] 4s2 3d6 ", "VALENCE e-: 2")
t("ECONFIG", [1, "24", "0"], "=[Ar] 4s1 3d5 ", "UNPAIRED IN IT: 5")
t("ECONFIG", [1, "0", "CU", "0"], "=[Ar] 4s1 3d10 ")
t("ECONFIG", [1, "26", "2"], "=[Ar] 3d6 ", "4s LOST")
t("ECONFIG", [1, "8", "⁻2"], "=1s2 2s2 2p6 ", "ISOELECTRONIC WITH Ne")
t("ECONFIG", [1, "1", "0"], "=1s1 ")
t("ECONFIG", [1, "1", "1"], "NO ELECTRONS")
t("ECONFIG", [1, "46", "0"], "=[Kr] 4d10 ")
t("ECONFIG", [1, "118", "0"], "=[Rn] 7s2 5f14 6d10 7p6 ")
t("ECONFIG", [1, "11", "1"], "ISOELECTRONIC WITH Ne")
t("ECONFIG", [1, "17", "0"], "VALENCE e-: 7", "UNPAIRED IN IT: 1")
t("ECONFIG", [1, "2", "5"], "ERROR")
t("ECONFIG", [1, "118", "⁻1"], "ERROR")
t("ECONFIG", [1, "0", "QQ"], "NOT FOUND")
t("ECONFIG", [1, "6", "1.5"], "ERROR")
t("ECONFIG", [2, "18", "{2,6}"], "ELECTRONS: 26", "ELEMENT:   Fe")
t("ECONFIG", [2, "0", "{2,2,6}"], "ELEMENT:   Ne")
t("ECONFIG", [2, "5", "{2}"], "ERROR")
t("ECONFIG", [2, "86", "{2,14,10,6,2}"], "ERROR")
t("ECONFIG", [2, "0", "{0}"], "ERROR")
t("ECONFIG", [3, "3"], "ORBITALS: n²=9", "MAX e-: 2n²=18")
t("ECONFIG", [3, "0"], "ERROR")
t("ECONFIG", [3, "2.5"], "ERROR")

# ---------- PTABLE ----------
t("PTABLE", [1, "NA"], "Na SODIUM", "GROUP: 1 PERIOD: 3", "ALKALI METAL", "USUAL ION CHARGE: +1", "ATOMIC MASS: 22.99")
t("PTABLE", [1, "FE"], "TRANSITION METAL", "PERIOD: 4")
t("PTABLE", [1, "CL"], "HALOGEN", "USUAL ION CHARGE: -1", "VALENCE e-: 7")
t("PTABLE", [1, "C"], "+4 OR -4")
t("PTABLE", [1, "SI"], "METALLOID")
t("PTABLE", [1, "U"], "ACTINIDE")
t("PTABLE", [1, "HE"], "NOBLE GAS", "VALENCE e-: 2")
t("PTABLE", [1, "QQ"], "NOT FOUND")
t("PTABLE", [2, "17", "3"], "Cl CHLORINE")
t("PTABLE", [2, "2", "1"], "NO ELEMENT THERE")
t("PTABLE", [2, "0", "6"], "ERROR")
t("PTABLE", [2, "19", "1"], "ERROR")
t("PTABLE", [2, "1", "8"], "ERROR")
t("PTABLE", [3, "NA", "CL", "MG", "0", 1], "=Cl < Mg < Na")
t("PTABLE", [3, "NA", "CL", "MG", "0", 2], "=Na < Mg < Cl")
t("PTABLE", [3, "NA", "0"], "NEED 2 OR MORE")

# ---------- SHAPES ----------
def mol(center, outer, charge="0"):
    return [1, center, str(len(outer))] + outer + [charge]


t("SHAPES", mol("C", ["H"] * 4), "=TETRAHEDRAL", "ANGLE: 109.5", "MOLECULE: NONPOLAR")
t("SHAPES", mol("O", ["H", "H"]), "=BENT", "ANGLE: 104.5", "MOLECULE: POLAR")
t("SHAPES", mol("N", ["H"] * 3), "TRIGONAL PYRAMIDAL", "LONE PAIRS ON CENTER: 1")
t("SHAPES", mol("C", ["O", "O"]), "=LINEAR", "NONPOLAR")
t("SHAPES", mol("S", ["F"] * 6), "OCTAHEDRAL")
t("SHAPES", mol("XE", ["F"] * 4), "SQUARE PLANAR", "NONPOLAR")
t("SHAPES", mol("B", ["F"] * 3), "TRIGONAL PLANAR", "NONPOLAR")
t("SHAPES", mol("N", ["O"] * 3, "⁻1"), "TRIGONAL PLANAR", "VALENCE e- TOTAL: 24")
t("SHAPES", mol("C", ["H", "H", "H", "CL"]), "TETRAHEDRAL", "MOLECULE: POLAR")
t("SHAPES", mol("CL", ["F"] * 3), "T-SHAPED")
t("SHAPES", mol("P", ["CL"] * 5), "TRIGONAL BIPYRAMIDAL")
t("SHAPES", mol("H", ["CL"]), "LINEAR", "MOLECULE: POLAR")
t("SHAPES", mol("S", ["O", "O"]), "BENT")
t("SHAPES", [1, "C", "2", "QQ"], "ERROR")
t("SHAPES", [1, "C", "0"], "ERROR")
t("SHAPES", [1, "C", "7"], "ERROR")
t("SHAPES", [1, "C", "2.5"], "ERROR")
t("SHAPES", [1, "FE"], "MAIN-GROUP")
t("SHAPES", [1, "QQ"], "NOT FOUND")
t("SHAPES", [2, "NA", "CL"], "IONIC", "DIFFERENCE: 2.23")
t("SHAPES", [2, "H", "CL"], "POLAR COVALENT")
t("SHAPES", [2, "C", "H"], "NONPOLAR COVALENT")
t("SHAPES", [2, "NE", "F"], "ERROR")
t("SHAPES", [2, "QQ", "F"], "NOT FOUND")

# ---------- IONIC ----------
t("IONIC", [1, "2", "17"], "METAL SUBSCRIPT:    1", "NONMETAL SUBSCRIPT: 2")
t("IONIC", [1, "13", "16"], "METAL SUBSCRIPT:    2", "NONMETAL SUBSCRIPT: 3", "e- TRANSFERRED: 6")
t("IONIC", [1, "1", "15"], "METAL SUBSCRIPT:    3", "NONMETAL SUBSCRIPT: 1")
t("IONIC", [1, "14", "16"], "ERROR")
t("IONIC", [1, "2", "18"], "ERROR")
t("IONIC", [2, "3", "2"], "METAL SUBSCRIPT:    2", "NONMETAL SUBSCRIPT: 3")
t("IONIC", [2, "2", "2"], "METAL SUBSCRIPT:    1", "NONMETAL SUBSCRIPT: 1")
t("IONIC", [2, "4", "2"], "METAL SUBSCRIPT:    1", "NONMETAL SUBSCRIPT: 2")
t("IONIC", [2, "0", "2"], "ERROR")
t("IONIC", [2, "1.5", "2"], "ERROR")

# ---------- FORMULA ----------
t("FORMULA", [1, "NA", "O"], "=Na2O")
t("FORMULA", [1, "NA", "CL"], "=NaCl")
t("FORMULA", [1, "FE", "3", "O"], "=Fe2O3")
t("FORMULA", [1, "NH4", "SO4"], "=(NH4)2SO4")
t("FORMULA", [1, "CA", "NO3"], "=Ca(NO3)2")
t("FORMULA", [1, "AL", "SO4"], "=Al2(SO4)3")
t("FORMULA", [1, "HG", "1", "CL"], "=Hg2Cl2")
t("FORMULA", [1, "PB", "4", "O"], "=PbO2")
t("FORMULA", [1, "MG", "N"], "=Mg3N2")
t("FORMULA", [1, "FE", "0"], "ERROR")
t("FORMULA", [1, "FE", "2.5"], "ERROR")
t("FORMULA", [1, "NA", "XX"], "UNKNOWN ANION")
t("FORMULA", [1, "QQ"], "UNKNOWN CATION")
t("FORMULA", [2, "CL"], "=HCl")
t("FORMULA", [2, "SO4"], "=H2SO4")
t("FORMULA", [2, "PO4"], "=H3PO4")
t("FORMULA", [3, "C", "1", "O", "2"], "=CO2")
t("FORMULA", [3, "N", "2", "O", "5"], "=N2O5")
t("FORMULA", [3, "C", "0"], "ERROR")
t("FORMULA", [3, "C", "1", "O", "11"], "ERROR")

# ---------- NAMER ----------
def nm(a, x, b="0", y=None):
    return [a, x, b] + ([y] if y is not None else [])


t("NAMER", nm("PB", "1", "O", "2"), "=LEAD(IV) OXIDE")
t("NAMER", nm("FE", "2", "O", "3"), "=IRON(III) OXIDE")
t("NAMER", nm("NA", "1", "CL", "1"), "=SODIUM CHLORIDE")
t("NAMER", nm("CO", "1", "NO3", "2"), "=COBALT(II) NITRATE")
t("NAMER", nm("C", "1", "O", "2"), "=CARBON DIOXIDE")
t("NAMER", nm("N", "2", "O", "4"), "=DINITROGEN TETROXIDE")
t("NAMER", nm("C", "1", "O", "1"), "=CARBON MONOXIDE")
t("NAMER", nm("H", "1", "CL", "1"), "=HYDROCHLORIC ACID")
t("NAMER", nm("H", "2", "SO4", "1"), "=SULFURIC ACID")
t("NAMER", nm("NH4", "1", "CL", "1"), "=AMMONIUM CHLORIDE")
t("NAMER", nm("N", "1", "H", "3"), "=AMMONIA")
t("NAMER", nm("FE", "1"), "=IRON")
t("NAMER", nm("FE", "1", "O", "0"), "ERROR")
t("NAMER", nm("C", "1", "O", "11"), "ERROR")
t("NAMER", nm("C", "0", "O", "2"), "ERROR")
t("NAMER", nm("FE", "2.5", "O", "3"), "ERROR")

# ---------- BALANCE ----------
t("BALANCE", ["2", "2", "1", "2", "0", "0", "2", "2", "1"],
  "REACTANT 1: 2", "REACTANT 2: 1", "PRODUCT 1: 2")
t("BALANCE", ["3", "2", "2", "1", "4", "0", "0", "0", "2", "1", "0", "2", "0", "2", "1"],
  "REACTANT 1: 1", "REACTANT 2: 2", "PRODUCT 1: 1", "PRODUCT 2: 2")
t("BALANCE", ["2", "2", "1", "1", "0", "0", "2", "2", "3"], "REACTANT 1: 4", "REACTANT 2: 3", "PRODUCT 1: 2")
t("BALANCE", ["2", "1", "1", "1", "0", "0", "1"], "CANNOT BALANCE")
t("BALANCE", ["0", "1", "1"], "ERROR")
t("BALANCE", ["2", "1", "0"], "ERROR")

# ---------- MOLES ----------
t("MOLES", [1, "CA", "1", "N", "2", "O", "6", "0"], "=164.1", "Ca: 24.42%")
t("MOLES", [1, "H", "2", "O", "1", "0"], "=18.016")
t("MOLES", [1, "H", "0", "2", "0"], "ERROR", "=2.016")
t("MOLES", [2, 1, "36.03", "18.015"], "=2")
t("MOLES", [2, 2, "2", "18.015"], "=36.03")
t("MOLES", [2, 3, "2"], "=1.2044ᴇ24")
t("MOLES", [2, 4, "1.2044ᴇ24"], "=2")
t("MOLES", [2, 5, "18.015", "18.015"], "=1", "=6.022ᴇ23")
t("MOLES", [2, 6, "6.022ᴇ23", "18.015"], "=1", "=18.015")
t("MOLES", [2, 7, "2"], "=44.8")
t("MOLES", [2, 8, "44.8"], "=2")
t("MOLES", [2, 1, "10", "0"], "ERROR")
t("MOLES", [2, 1, "⁻10", "18"], "ERROR")
t("MOLES", [3, "C", "40", "H", "6.7", "O", "53.3", "0"], "=CH2O")
t("MOLES", [3, "FE", "69.94", "O", "30.06", "0"], "=Fe2O3")
t("MOLES", [3, "C", "0", "12.01", "H", "2.016", "0"], "ERROR", "=CH2")
t("MOLES", [4, "30.026", "180.156"], "=6")
t("MOLES", [4, "0", "180"], "ERROR")
t("MOLES", [4, "180", "30"], "ERROR")

# ---------- SCINOT ----------
t("SCINOT", [1, "52300000"], "5.23 x10^7")
t("SCINOT", [1, "0.00045"], "4.5 x10^⁻4")
t("SCINOT", [1, "⁻6.022ᴇ23"], "⁻6.022 x10^23")
t("SCINOT", [2, "1.45", "⁻6"], "=0.00000145")
t("SCINOT", [2, "5.23", "7"], "=52300000")
t("SCINOT", [2, "5", "120"], "ERROR")
t("SCINOT", [2, "5", "2.5"], "ERROR")

# ---------- UC ----------
def tu(keys, *want):
    t("UC", keys + [3], *want)


tu([1, "9", "2", "1"], "=1.609344")
tu([1, "2", "1", "1"], "=1000")
tu([2, "1", "2", "100"], "=212")
tu([2, "3", "1", "0"], "=⁻273.15")
tu([2, "1", "3", "⁻300", "1", "3", "0"], "ERROR", "=273.15")
tu([5, "6", "1", "1"], "=.45359237")
tu([4, "7", "1", "1"], "=3.785411784")
tu([8, 1, "3", "2", "1"], "=101.325")
tu([8, 2, "3", "1", "1"], "=4.184")
tu([6, "7", "5", "1"], "=1440")
tu([1, "0", "2", "2", "1", "1"], "=1000")

# ---------- CHEMCALC launcher ----------
t("CHEMCALC", [1, 1, "10", "2", 9], "=5")
t("CHEMCALC", [8, 3, 1, "NI", 9], "ATOMIC MASS: 58.69")
t("CHEMCALC", [9], "")
t("CHEMCALC", [8, 6, 4, 2, "2.70", "5.37", 7, 9], "=14.5 GRAMS")


# ---------- CAVE (caveman tutor) ----------
def cv(keys, *want):
    t("CAVE", keys + [7], *want)


cv([4, 2, "2.70", "5.37"], "MULTIPLY 2.70", "BY 5.37", "=14.499", "=14.5 GRAMS")
cv([4, 1, "10.0", "2.00"], "=5.00 g/mL")
cv([4, 1, "54", "20.0"], "=2.7 g/mL")
cv([4, 3, "54.0", "2.70"], "=20.0 mL")
cv([4, 1, "1,000", "4"], "=300 g/mL")
cv([4, 1, "10", "0"], "ERROR")
cv([4, 2, "-2"], "ERROR")
cv([4, 3, "abc"], "ERROR")
cv([4, 4])
cv([5, "5.00E14"], "=3.31x10^⁻19 J")
cv([5, "5.0ᴇ14"], "=3.3x10^⁻19 J")
cv([5, "6.00E14"], "=3.98x10^⁻19 J")
cv([5, "6.000E14"], "=3.976x10^⁻19 J")
cv([5, "0"], "ERROR")
cv([5, "1E-80"], "ERROR")
cv([6, "5.00E14"], "=6.00x10^⁻7 m")
cv([6, "6.0E14"], "=5.0x10^⁻7 m")
cv([6, "1.00E8"], "=3.00x10^0 m")
cv([6, "-5"], "ERROR")
cv([6, "1E-95"], "ERROR")
cv([3, "6", "14", "0"], "PROTONS = 6", "== 14 - 6 = 8", "== 6 - (0) = 6", "NO CHARGE: e- = P")
cv([3, "0", "CL", "35", "⁻1"], "PROTONS = 17", "== 35 - 17 = 18", "== 17 - (⁻1) = 18", "- ION: GAINED 1 e-")
cv([3, "0", "FE", "0", "3"], "ROUNDED = 56", "== 26 - (3) = 23", "+ ION: LOST 3 e-", "== 26 + 30 = 56")
cv([3, "8", "5", "0"], "ERROR")
cv([3, "3", "7", "4"], "ERROR")
cv([3, "6", "12.5", "0"], "ERROR")
cv([3, "0", "QQ"], "ERROR")
cv([3, "200"], "ERROR")
for g, w in [("1", "+1"), ("2", "+2"), ("13", "+3"), ("15", "-3"), ("16", "-2"), ("17", "-1"), ("18", "= 0")]:
    cv([2, g], "GROUP " + g + " " + ("= " + w if not w.startswith("=") else w))
cv([2, "0", "MG"], "IS GROUP 2", "GROUP 2 = +2")
cv([2, "0", "S"], "GROUP 16 = -2")
cv([2, "8"], "TRANSITION METAL.")
cv([2, "19"], "ERROR")
cv([2, "0", "QQ"], "ERROR")
cv([1, 1], "LEFT = REACTANTS", "RIGHT = PRODUCTS")
cv([1, 3], "=(g) = GAS", "=(aq) = MIXED IN WATER")
cv([1, 4, "CL"], "YES. ALONE WRITE CL2")
cv([1, 4, "NA"], "NO. NA NOT IN PAIRS")
cv([1, 5], "MASS IN = MASS OUT")
cv([1, 2, "2", "3"], "== 2 x 3 = 6")
cv([1, 2, "0", "3"], "ERROR")
cv([1, 6, "2", "2", "1", "2", "0", "0", "2", "2", "1", 7],
  "REACTANT 1: 2", "REACTANT 2: 1", "PRODUCT 1: 2", "EL 1: LEFT 4 RIGHT 4", "EL 2: LEFT 2 RIGHT 2")
cv([1, 6, "2", "2", "1", "1", "0", "0", "2", "2", "3", 7], "REACTANT 1: 4", "EL 2: LEFT 6 RIGHT 6")
cv([1, 6, "2", "1", "1", "1", "0", "0", "1", 7], "CANNOT BALANCE")
cv([1, 6, "0", "1", "1", 7], "ERROR")


def _dummy(): pass


def check(prog, keys, want):
    keys = [str(k) for k in keys]
    try:
        srcs = ALONE if prog == "CHEMCALC" else {prog: SRC[prog]}
        r = run(prog, keys, srcs)
    except TIError as e:
        return f"CRASH {e}", None
    except NeedInput as e:
        return f"ASKED FOR MORE INPUT at {e}", None
    lines = [x for x in r.screen if x != "--CLR--"]
    errs = []
    for w in want:
        if w == "":
            continue
        if w == "ERROR":
            if not any(l.startswith("ERROR") for l in lines):
                errs.append("no ERROR message")
        elif w.startswith("="):
            if w[1:] not in lines:
                errs.append(f"want line {w[1:]!r}")
        elif not any(w in l for l in lines):
            errs.append(f"want {w!r}")
    if "ERROR" not in want and any(l.startswith("ERROR") for l in lines):
        errs.append("unexpected ERROR")
    for l in lines:
        if len(l) > 26 and not l.startswith(("1s", "[", "0.", "⁻0.")) and "<" not in l and not l[0].isdigit():
            errs.append(f"line wider than screen: {l!r}")
    if errs:
        return "; ".join(errs) + "  | screen: " + " / ".join(lines[-12:]), r
    return None, r


if __name__ == "__main__":
    only = sys.argv[1:]
    bad = 0
    per = {}
    for prog, keys, want in T:
        if only and prog not in only:
            continue
        res, _ = check(prog, keys, want)
        per.setdefault(prog, [0, 0])
        per[prog][0] += 1
        if res:
            bad += 1
            per[prog][1] += 1
            print(f"FAIL {prog} {keys}: {res}")
    print()
    for p, (n, b) in sorted(per.items()):
        print(f"{p:9} {n - b:3}/{n} passed")
    print(f"TOTAL {sum(v[0] for v in per.values()) - bad}/{sum(v[0] for v in per.values())} passed")

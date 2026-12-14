"""Builds the .8xp files in build/ from src/*.txt and notes.txt."""
import pathlib, textwrap, re
from tivars.types import TIProgram

ROOT = pathlib.Path(__file__).parent
TWO_BYTE = {0x5C, 0x5D, 0x5E, 0x60, 0x61, 0x62, 0x63, 0x7E, 0xAA, 0xBB, 0xEF}
SYM = ["H","He","Li","Be","B","C","N","O","F","Ne","Na","Mg","Al","Si","P","S","Cl","Ar","K","Ca","Sc","Ti","V","Cr","Mn","Fe","Co","Ni","Cu","Zn","Ga","Ge","As","Se","Br","Kr","Rb","Sr","Y","Zr","Nb","Mo","Tc","Ru","Rh","Pd","Ag","Cd","In","Sn","Sb","Te","I","Xe","Cs","Ba","La","Ce","Pr","Nd","Pm","Sm","Eu","Gd","Tb","Dy","Ho","Er","Tm","Yb","Lu","Hf","Ta","W","Re","Os","Ir","Pt","Au","Hg","Tl","Pb","Bi","Po","At","Rn","Fr","Ra","Ac","Th","Pa","U","Np","Pu","Am","Cm","Bk","Cf","Es","Fm","Md","No","Lr","Rf","Db","Sg","Bh","Hs","Mt","Ds","Rg","Cn","Nh","Fl","Mc","Lv","Ts","Og"]
assert len(SYM) == 118
SYMSTR = "".join(s.ljust(2) for s in SYM)
NAMES = "HYDROGEN HELIUM LITHIUM BERYLLIUM BORON CARBON NITROGEN OXYGEN FLUORINE NEON SODIUM MAGNESIUM ALUMINUM SILICON PHOSPHORUS SULFUR CHLORINE ARGON POTASSIUM CALCIUM SCANDIUM TITANIUM VANADIUM CHROMIUM MANGANESE IRON COBALT NICKEL COPPER ZINC GALLIUM GERMANIUM ARSENIC SELENIUM BROMINE KRYPTON RUBIDIUM STRONTIUM YTTRIUM ZIRCONIUM NIOBIUM MOLYBDENUM TECHNETIUM RUTHENIUM RHODIUM PALLADIUM SILVER CADMIUM INDIUM TIN ANTIMONY TELLURIUM IODINE XENON CESIUM BARIUM LANTHANUM CERIUM PRASEODYMIUM NEODYMIUM PROMETHIUM SAMARIUM EUROPIUM GADOLINIUM TERBIUM DYSPROSIUM HOLMIUM ERBIUM THULIUM YTTERBIUM LUTETIUM HAFNIUM TANTALUM TUNGSTEN RHENIUM OSMIUM IRIDIUM PLATINUM GOLD MERCURY THALLIUM LEAD BISMUTH POLONIUM ASTATINE RADON FRANCIUM RADIUM ACTINIUM THORIUM PROTACTINIUM URANIUM NEPTUNIUM PLUTONIUM AMERICIUM CURIUM BERKELIUM CALIFORNIUM EINSTEINIUM FERMIUM MENDELEVIUM NOBELIUM LAWRENCIUM RUTHERFORDIUM DUBNIUM SEABORGIUM BOHRIUM HASSIUM MEITNERIUM DARMSTADTIUM ROENTGENIUM COPERNICIUM NIHONIUM FLEROVIUM MOSCOVIUM LIVERMORIUM TENNESSINE OGANESSON".split()
assert len(NAMES) == 118 and max(map(len, NAMES)) <= 13
def _group(z):
    if z == 1: return 1
    if z == 2: return 18
    for start, end in ((2,10),(10,18)):
        if start < z <= end:
            k = z - start
            return k if k <= 2 else k + 10
    for start in (18, 36):
        if start < z <= start + 18: return z - start
    for start in (54, 86):
        if start < z <= start + 32:
            k = z - start
            if k <= 3: return k            # Cs/Ba/La, Fr/Ra/Ac
            if k <= 17: return 0           # lanthanides / actinides (f-block)
            return k - 14
GROUPS = [_group(z) for z in range(1, 119)]
assert GROUPS[25] == 8 and GROUPS[24] == 7 and GROUPS[79] == 12 and GROUPS[55] == 2 and GROUPS[56] == 3 and GROUPS[57] == 0 and GROUPS[71] == 4 and GROUPS[85] == 18 and GROUPS[117] == 18 and GROUPS[16] == 17
# Pauling electronegativity; noble gases get stand-in values (He 4.5, Ne 4.4, Ar 3.5) used only for
# ionization-energy ordering; 0 = unknown.
EN = [2.20,4.5,0.98,1.57,2.04,2.55,3.04,3.44,3.98,4.4,0.93,1.31,1.61,1.90,2.19,2.58,3.16,3.5,0.82,1.00,1.36,1.54,1.63,1.66,1.55,1.83,1.88,1.91,1.90,1.65,1.81,2.01,2.18,2.55,2.96,3.00,0.82,0.95,1.22,1.33,1.6,2.16,1.9,2.2,2.28,2.20,1.93,1.69,1.78,1.96,2.05,2.1,2.66,2.8,0.79,0.89,1.10,1.12,1.13,1.14,1.13,1.17,1.2,1.2,1.1,1.22,1.23,1.24,1.25,1.1,1.27,1.3,1.5,2.36,1.9,2.2,2.20,2.28,2.54,2.00,1.62,1.87,2.02,2.0,2.2,2.7,0.7,0.9,1.1,1.3,1.5,1.38,1.36,1.28,1.13,1.28,1.3,1.3,1.3,1.3,1.3,1.3,1.3] + [0]*15
assert len(EN) == 118
# standard atomic masses (g/mol); radioactive elements use the most stable isotope's mass number
MASS = [1.008,4.003,6.94,9.012,10.81,12.01,14.01,16.00,19.00,20.18,22.99,24.31,26.98,28.09,30.97,32.06,35.45,39.95,39.10,40.08,44.96,47.87,50.94,52.00,54.94,55.85,58.93,58.69,63.55,65.38,69.72,72.63,74.92,78.97,79.90,83.80,85.47,87.62,88.91,91.22,92.91,95.95,98,101.07,102.91,106.42,107.87,112.41,114.82,118.71,121.76,127.60,126.90,131.29,132.91,137.33,138.91,140.12,140.91,144.24,145,150.36,151.96,157.25,158.93,162.50,164.93,167.26,168.93,173.05,174.97,178.49,180.95,183.84,186.21,190.23,192.22,195.08,196.97,200.59,204.38,207.2,208.98,209,210,222,223,226,227,232.04,231.04,238.03,237,244,243,247,247,251,252,257,258,259,262,267,268,269,270,277,278,281,282,285,286,289,290,293,294,294]
assert len(MASS) == 118 and MASS[5] == 12.01 and MASS[25] == 55.85 and MASS[78] == 196.97
# key typed, how it is written, ion name, acid name (* = special name, not "... ACID"), charge
ANIONS = [l.split("|") for l in """F|F|FLUORIDE|HYDROFLUORIC|1
CL|Cl|CHLORIDE|HYDROCHLORIC|1
BR|Br|BROMIDE|HYDROBROMIC|1
I|I|IODIDE|HYDROIODIC|1
O|O|OXIDE|*WATER|2
S|S|SULFIDE|HYDROSULFURIC|2
SE|Se|SELENIDE|HYDROSELENIC|2
TE|Te|TELLURIDE|HYDROTELLURIC|2
N|N|NITRIDE|*AMMONIA|3
P|P|PHOSPHIDE|*PHOSPHINE|3
AS|As|ARSENIDE|*ARSINE|3
C|C|CARBIDE|*METHANE|4
SI|Si|SILICIDE|*SILANE|4
B|B|BORIDE|*BORANE|3
H|H|HYDRIDE|*HYDROGEN GAS|1
AT|At|ASTATIDE|HYDROASTATIC|1
SB|Sb|ANTIMONIDE|*STIBINE|3
GE|Ge|GERMANIDE|*GERMANE|4
O2|O2|PEROXIDE|*HYDROGEN PEROXIDE|2
N3|N3|AZIDE|HYDRAZOIC|1
OH|OH|HYDROXIDE|*WATER|1
NO3|NO3|NITRATE|NITRIC|1
NO2|NO2|NITRITE|NITROUS|1
CO3|CO3|CARBONATE|CARBONIC|2
HCO3|HCO3|HYDROGEN CARBONATE|CARBONIC|1
SO4|SO4|SULFATE|SULFURIC|2
HSO4|HSO4|HYDROGEN SULFATE|SULFURIC|1
SO3|SO3|SULFITE|SULFUROUS|2
HSO3|HSO3|HYDROGEN SULFITE|SULFUROUS|1
S2O3|S2O3|THIOSULFATE|THIOSULFURIC|2
PO4|PO4|PHOSPHATE|PHOSPHORIC|3
HPO4|HPO4|HYDROGEN PHOSPHATE|PHOSPHORIC|2
H2PO4|H2PO4|DIHYDROGEN PHOSPHATE|PHOSPHORIC|1
PO3|PO3|PHOSPHITE|PHOSPHOROUS|3
ASO4|AsO4|ARSENATE|ARSENIC|3
CN|CN|CYANIDE|HYDROCYANIC|1
SCN|SCN|THIOCYANATE|THIOCYANIC|1
OCN|OCN|CYANATE|CYANIC|1
CLO|ClO|HYPOCHLORITE|HYPOCHLOROUS|1
CLO2|ClO2|CHLORITE|CHLOROUS|1
CLO3|ClO3|CHLORATE|CHLORIC|1
CLO4|ClO4|PERCHLORATE|PERCHLORIC|1
BRO|BrO|HYPOBROMITE|HYPOBROMOUS|1
BRO2|BrO2|BROMITE|BROMOUS|1
BRO3|BrO3|BROMATE|BROMIC|1
BRO4|BrO4|PERBROMATE|PERBROMIC|1
IO|IO|HYPOIODITE|HYPOIODOUS|1
IO2|IO2|IODITE|IODOUS|1
IO3|IO3|IODATE|IODIC|1
IO4|IO4|PERIODATE|PERIODIC|1
C2H3O2|C2H3O2|ACETATE|ACETIC|1
CH3COO|CH3COO|ACETATE|ACETIC|1
C2O4|C2O4|OXALATE|OXALIC|2
MNO4|MnO4|PERMANGANATE|PERMANGANIC|1
CRO4|CrO4|CHROMATE|CHROMIC|2
CR2O7|Cr2O7|DICHROMATE|DICHROMIC|2
SIO3|SiO3|SILICATE|SILICIC|2
BO3|BO3|BORATE|BORIC|3""".splitlines()]
assert all(len(k) <= 6 and len(d) <= 6 and len(n) <= 20 and len(a) <= 18 for k, d, n, a, c in ANIONS)
FILL = {
    "{SYMU}": SYMSTR.upper(), "{SYM}": SYMSTR,
    "{NAMES}": "".join(n.ljust(13) for n in NAMES),
    "{AKEYS}": "".join(a[0].ljust(6) for a in ANIONS),
    "{ADISP}": "".join(a[1].ljust(6) for a in ANIONS),
    "{ANAMES}": "".join(a[2].ljust(20) for a in ANIONS),
    "{AACIDS}": "".join(a[3].ljust(18) for a in ANIONS),
    "{ACHG}": "{" + ",".join(a[4] for a in ANIONS) + "}",
    "{NMONO}": str(next(i for i, a in enumerate(ANIONS) if a[0] == "O2")),
    "{GROUPS}": "{" + ",".join(map(str, GROUPS)) + "}",
    "{MASS}": "{" + ",".join(map(str, MASS)) + "}",
    "{EN}": "{" + ",".join(map(str, EN)) + "}",
}

def notes_program():
    lines = ["Lbl M", None]
    menu, chapters = [], []
    for block in (ROOT / "notes.txt").read_text().split("## ")[1:]:
        title, body = block.split("\n", 1)
        chapters.append((title.strip(), body))
    assert len(chapters) <= 8
    for i, (title, body) in enumerate(chapters):
        lbl = f"C{i}"
        menu.append(f'"{title[:20]}",{lbl}')
        lines.append(f"Lbl {lbl}")
        screens = []
        for page in (p.strip() for p in body.split("---")):
            wrapped = []
            for para in page.splitlines():
                wrapped += textwrap.wrap(para, 26)
            screens += [wrapped[k:k + 9] for k in range(0, len(wrapped), 9)]
        for n, scr in enumerate(screens, 1):
            out = [f"{title.split()[0]} PAGE {n}/{len(screens)}"] + scr
            lines.append("ClrHome")
            lines.append("Disp " + ",".join(f'"{l}"' for l in out))
            lines.append("Pause ")
        lines.append("Goto M")
    lines[1] = 'Menu("CHEM NOTES",' + ",".join(menu) + ',"QUIT",Q)'
    lines += ["Lbl Q", "ClrHome"]
    return "\n".join(lines)

HELPERS = {"ZNUM", "ZSF", "ZFMT", "ZSYM", "ZFIND", "ZTRIM", "ZANION", "ZIN"}


def inline_helpers(sources):
    """Copy helper programs into every program that calls them, so each
    program file works on its own. A helper's Return becomes a Goto to a
    label placed right after the copied code."""
    import itertools
    names = iter("θ" + c for c in "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    def expand(name, code, inline_progs):
        out = []
        for line in code.split("\n"):
            callee = line[4:] if line.startswith("prgm") else None
            if callee in inline_progs:
                body = expand(callee, sources[callee].rstrip("\n"), inline_progs)
                if "Return" in body.split("\n"):
                    lbl = next(names)
                    body = "\n".join(f"Goto {lbl}" if l == "Return" else l for l in body.split("\n"))
                    body += f"\nLbl {lbl}"
                out.append(body)
            else:
                out.append(line)
        return "\n".join(out)
    result = {}
    for name, code in sources.items():
        names = iter("θ" + c for c in "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        inline_progs = HELPERS | ({"BALANCE"} if name == "CAVE" else set())
        result[name] = code if name in HELPERS else expand(name, code, inline_progs)
        assert name in HELPERS or not any(l in inline_progs for l in re.findall(r"prgm(\w+)", result[name])), name
    return result


out = ROOT / "build"
out.mkdir(exist_ok=True)
sources = {p.stem: p.read_text() for p in sorted((ROOT / "src").glob("*.txt"))}
sources["CHEMNOTE"] = notes_program()
sources = inline_helpers(sources)
for name, code in ((n, c) for n, c in sources.items() if n not in HELPERS):
    for k, v in FILL.items():
        code = code.replace(k, v)
    code = code.rstrip("\n")
    for s in re.findall(r'Disp ((?:"[^"]*",?)+)$', code, re.M):
        for part in re.findall(r'"([^"]*)"', s):
            assert len(part) <= 26, (name, part)
    # every character inside a string must be exactly one calculator token, or the
    # fixed-width lookup tables would read the wrong letters
    for lit in re.findall(r'"([^"\n]*)"', code):
        if len(lit) > 1:
            t = TIProgram(name="CHK")
            t.load_string('"' + lit)
            data = bytes(t.data)
            ntok, i = 0, 0
            while i < len(data):
                i += 2 if data[i] in TWO_BYTE else 1
                ntok += 1
            assert ntok - 1 == len(lit), (name, lit[:40], ntok - 1, len(lit))
    p = TIProgram(name=name)
    p.load_string(code)
    assert p.string() == code, name
    p.save(str(out / f"{name}.8xp"))
    print(f"{name:9} {len(p.data):5} bytes")

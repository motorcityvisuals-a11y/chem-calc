"""Builds the .8xp files in build/ from src/*.txt and notes.txt."""
import pathlib, textwrap, re
from tivars.types import TIProgram

ROOT = pathlib.Path(__file__).parent
SYM = ["H","He","Li","Be","B","C","N","O","F","Ne","Na","Mg","Al","Si","P","S","Cl","Ar","K","Ca","Sc","Ti","V","Cr","Mn","Fe","Co","Ni","Cu","Zn","Ga","Ge","As","Se","Br","Kr","Rb","Sr","Y","Zr","Nb","Mo","Tc","Ru","Rh","Pd","Ag","Cd","In","Sn","Sb","Te","I","Xe","Cs","Ba","La","Ce","Pr","Nd","Pm","Sm","Eu","Gd","Tb","Dy","Ho","Er","Tm","Yb","Lu","Hf","Ta","W","Re","Os","Ir","Pt","Au","Hg","Tl","Pb","Bi","Po","At","Rn","Fr","Ra","Ac","Th","Pa","U","Np","Pu","Am","Cm","Bk","Cf","Es","Fm","Md","No","Lr","Rf","Db","Sg","Bh","Hs","Mt","Ds","Rg","Cn","Nh","Fl","Mc","Lv","Ts","Og"]
assert len(SYM) == 118
SYMSTR = "".join(s.ljust(2) for s in SYM)
NAMES = "HYDROGEN HELIUM LITHIUM BERYLLIUM BORON CARBON NITROGEN OXYGEN FLUORINE NEON SODIUM MAGNESIUM ALUMINUM SILICON PHOSPHORUS SULFUR CHLORINE ARGON POTASSIUM CALCIUM SCANDIUM TITANIUM VANADIUM CHROMIUM MANGANESE IRON COBALT NICKEL COPPER ZINC GALLIUM GERMANIUM ARSENIC SELENIUM BROMINE KRYPTON RUBIDIUM STRONTIUM YTTRIUM ZIRCONIUM NIOBIUM MOLYBDENUM TECHNETIUM RUTHENIUM RHODIUM PALLADIUM SILVER CADMIUM INDIUM TIN ANTIMONY TELLURIUM IODINE XENON CESIUM BARIUM LANTHANUM CERIUM PRASEODYMIUM NEODYMIUM PROMETHIUM SAMARIUM EUROPIUM GADOLINIUM TERBIUM DYSPROSIUM HOLMIUM ERBIUM THULIUM YTTERBIUM LUTETIUM HAFNIUM TANTALUM TUNGSTEN RHENIUM OSMIUM IRIDIUM PLATINUM GOLD MERCURY THALLIUM LEAD BISMUTH POLONIUM ASTATINE RADON".split()
assert len(NAMES) == 86 and max(map(len, NAMES)) <= 12
# key, ion name, acid name (* = special compound name, not "... ACID"), charge
ANIONS = [l.split() for l in """F FLUORIDE HYDROFLUORIC 1
CL CHLORIDE HYDROCHLORIC 1
BR BROMIDE HYDROBROMIC 1
I IODIDE HYDROIODIC 1
O OXIDE *WATER 2
S SULFIDE HYDROSULFURIC 2
SE SELENIDE HYDROSELENIC 2
N NITRIDE *AMMONIA 3
P PHOSPHIDE *PHOSPHINE 3
C CARBIDE *METHANE 4
H HYDRIDE *HYDROGEN 1
OH HYDROXIDE *WATER 1
NO3 NITRATE NITRIC 1
NO2 NITRITE NITROUS 1
CO3 CARBONATE CARBONIC 2
HCO3 BICARBONATE CARBONIC 1
SO4 SULFATE SULFURIC 2
SO3 SULFITE SULFUROUS 2
PO4 PHOSPHATE PHOSPHORIC 3
CN CYANIDE HYDROCYANIC 1
CLO HYPOCHLORITE HYPOCHLOROUS 1
CLO2 CHLORITE CHLOROUS 1
CLO3 CHLORATE CHLORIC 1
CLO4 PERCHLORATE PERCHLORIC 1
C2H3O2 ACETATE ACETIC 1
MNO4 PERMANGANATE PERMANGANIC 1
CRO4 CHROMATE CHROMIC 2
CR2O7 DICHROMATE DICHROMIC 2
SCN THIOCYANATE THIOCYANIC 1""".splitlines()]
assert all(len(k) <= 6 and len(n) <= 12 and len(a) <= 13 for k, n, a, c in ANIONS)
FILL = {
    "{SYMU}": SYMSTR.upper(), "{SYM}": SYMSTR,
    "{NAMES}": "".join(n.ljust(12) for n in NAMES),
    "{AKEYS}": "".join(a[0].ljust(6) for a in ANIONS),
    "{ANAMES}": "".join(a[1].ljust(12) for a in ANIONS),
    "{AACIDS}": "".join(a[2].ljust(13) for a in ANIONS),
    "{ACHG}": "{" + ",".join(a[3] for a in ANIONS) + "}",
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

out = ROOT / "build"
out.mkdir(exist_ok=True)
sources = {p.stem: p.read_text() for p in sorted((ROOT / "src").glob("*.txt"))}
sources["CHEMNOTE"] = notes_program()
for name, code in sources.items():
    for k, v in FILL.items():
        code = code.replace(k, v)
    code = code.rstrip("\n")
    for s in re.findall(r'Disp ((?:"[^"]*",?)+)$', code, re.M):
        for part in re.findall(r'"([^"]*)"', s):
            assert len(part) <= 26, (name, part)
    p = TIProgram(name=name)
    p.load_string(code)
    assert p.string() == code, name
    p.save(str(out / f"{name}.8xp"))
    print(f"{name:9} {len(p.data):5} bytes")

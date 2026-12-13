"""Builds the .8xp files in build/ from src/*.txt and notes.txt."""
import pathlib, textwrap, re
from tivars.types import TIProgram

ROOT = pathlib.Path(__file__).parent
SYM = ["H","He","Li","Be","B","C","N","O","F","Ne","Na","Mg","Al","Si","P","S","Cl","Ar","K","Ca","Sc","Ti","V","Cr","Mn","Fe","Co","Ni","Cu","Zn","Ga","Ge","As","Se","Br","Kr","Rb","Sr","Y","Zr","Nb","Mo","Tc","Ru","Rh","Pd","Ag","Cd","In","Sn","Sb","Te","I","Xe","Cs","Ba","La","Ce","Pr","Nd","Pm","Sm","Eu","Gd","Tb","Dy","Ho","Er","Tm","Yb","Lu","Hf","Ta","W","Re","Os","Ir","Pt","Au","Hg","Tl","Pb","Bi","Po","At","Rn","Fr","Ra","Ac","Th","Pa","U","Np","Pu","Am","Cm","Bk","Cf","Es","Fm","Md","No","Lr","Rf","Db","Sg","Bh","Hs","Mt","Ds","Rg","Cn","Nh","Fl","Mc","Lv","Ts","Og"]
assert len(SYM) == 118
SYMSTR = "".join(s.ljust(2) for s in SYM)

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
    code = code.replace("{SYMU}", SYMSTR.upper()).replace("{SYM}", SYMSTR).rstrip("\n")
    for s in re.findall(r'Disp ((?:"[^"]*",?)+)$', code, re.M):
        for part in re.findall(r'"([^"]*)"', s):
            assert len(part) <= 26, (name, part)
    p = TIProgram(name=name)
    p.load_string(code)
    assert p.string() == code, name
    p.save(str(out / f"{name}.8xp"))
    print(f"{name:9} {len(p.data):5} bytes")

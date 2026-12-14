"""Static checks for every program: syntax, labels, sub-programs, block balance."""
import re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from tibasic import load_sources, to_py, split_top, split_args, TIError

src, _ = load_sources()
problems = []
for name, code in sorted(src.items()):
    lines = code.split("\n")
    labels = [l[4:] for l in lines if l.startswith("Lbl ")]
    for lab in set(labels):
        if labels.count(lab) > 1: problems.append(f"{name}: label {lab} defined twice")
        if len(lab) > 2: problems.append(f"{name}: label {lab} longer than 2")
    depth = 0
    for n, l in enumerate(lines, 1):
        l = l.rstrip()
        where = f"{name}:{n}"
        targets = re.findall(r'"[^"]*",(\w+)', l) if l.startswith("Menu(") else ([l[5:]] if l.startswith("Goto ") else [])
        for t in targets:
            if t not in labels: problems.append(f"{where}: jump to missing label {t}")
        if l.startswith("Menu("):
            n_opt = len(re.findall(r'"[^"]*",\w+', l))
            if n_opt > 9: problems.append(f"{where}: Menu has {n_opt} options (max 9)")
        for p in re.findall(r"prgm(\w+)", l):
            if p not in src: problems.append(f"{where}: calls missing program {p}")
        if l == "Then" or l.startswith("For(") or l.startswith("While "): depth += 1
        if l == "End": depth -= 1
        if depth < 0: problems.append(f"{where}: End without block"); depth = 0
        # expression syntax
        exprs = []
        if l.startswith("If "): exprs = [l[3:]]
        elif l.startswith("While "): exprs = [l[6:]]
        elif l.startswith(("Disp ",)): exprs = split_args(l[5:])
        elif l.startswith("Output("): exprs = split_args(l[7:-1])
        elif "→" in l and not l.startswith(("Menu(",)): exprs = [split_top(l, ["→"])[0]]
        for e in exprs:
            try:
                py = to_py(e.strip())
                compile(py.replace(" and ", " and ").replace(" or ", " or "), "x", "eval")
            except (TIError, SyntaxError) as err:
                problems.append(f"{where}: {err} :: {l[:60]}")
        if l.startswith("Disp "):
            for part in re.findall(r'"([^"]*)"', l):
                if len(part) > 26: problems.append(f"{where}: Disp text over 26 chars")
    if depth != 0: problems.append(f"{name}: {depth} block(s) never closed")
print("\n".join(problems) or "no static problems")

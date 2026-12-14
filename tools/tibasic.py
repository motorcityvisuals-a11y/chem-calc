"""TI-BASIC interpreter for testing chem-calc programs on a computer.

It follows TI-84 Plus CE rules where they matter for these programs:
- numbers are 14-digit decimals; results at or past 1E100 raise ERR:OVERFLOW
- int( is floor, round( rounds half away from zero
- toString( uses Normal Float mode: up to 10 significant digits,
  scientific form at or past 1E10 or below 1E-3
- sub(, inString(, expr(, list and matrix access raise the calculator's errors
- `and` / `or` evaluate both sides, as on the calculator
- implied multiplication (2N, (A)(B)) works
- prgmNAME runs another program with the same variables; Return comes back
It also records every real variable that is read before the program set it
(on a real calculator that silently uses a leftover value).
"""
import re
import os
from decimal import Decimal as D, getcontext, ROUND_HALF_UP, ROUND_FLOOR, InvalidOperation
from fractions import Fraction

getcontext().prec = 14
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


class TIError(Exception):
    pass


class Done(Exception):
    pass


class NeedInput(Exception):
    pass


def num(x):
    if isinstance(x, bool):
        return D(int(x))
    if isinstance(x, D):
        return x
    if isinstance(x, int):
        return D(x)
    raise TIError("ERR:DATA TYPE")


def chk(x):
    if isinstance(x, D):
        if x.is_nan():
            raise TIError("ERR:DOMAIN")
        if x != 0 and abs(x) >= D("1E100"):
            raise TIError("ERR:OVERFLOW")
        return +x
    return x


class TL(list):
    """TI list: element-wise math, 1-based access."""

    def _op(self, o, f):
        if isinstance(o, TL):
            if len(o) != len(self):
                raise TIError("ERR:DIM MISMATCH")
            return TL(chk(num(f(a, b))) for a, b in zip(self, o))
        return TL(chk(num(f(a, o))) for a in self)

    def _rop(self, o, f):
        return TL(chk(num(f(o, a))) for a in self)

    __add__ = lambda s, o: s._op(o, lambda a, b: a + b)
    __radd__ = lambda s, o: s._rop(o, lambda a, b: a + b)
    __sub__ = lambda s, o: s._op(o, lambda a, b: a - b)
    __rsub__ = lambda s, o: s._rop(o, lambda a, b: a - b)
    __mul__ = lambda s, o: s._op(o, lambda a, b: a * b)
    __rmul__ = lambda s, o: s._rop(o, lambda a, b: a * b)
    __truediv__ = lambda s, o: s._op(o, lambda a, b: dv(a, b))
    __rtruediv__ = lambda s, o: s._rop(o, lambda a, b: dv(a, b))
    __pow__ = lambda s, o: s._op(o, lambda a, b: a ** b)
    __eq__ = lambda s, o: s._op(o, lambda a, b: a == b)
    __ne__ = lambda s, o: s._op(o, lambda a, b: a != b)
    __lt__ = lambda s, o: s._op(o, lambda a, b: a < b)
    __le__ = lambda s, o: s._op(o, lambda a, b: a <= b)
    __gt__ = lambda s, o: s._op(o, lambda a, b: a > b)
    __ge__ = lambda s, o: s._op(o, lambda a, b: a >= b)
    __neg__ = lambda s: TL(-a for a in s)
    __hash__ = None

    def __call__(self, i):
        i = int(num(i))
        if i < 1 or i > len(self):
            raise TIError("ERR:INVALID DIM")
        return self[i - 1]


class TM:
    def __init__(self, rows):
        self.rows = [[num(x) for x in r] for r in rows]

    def __call__(self, i, j):
        i, j = int(num(i)), int(num(j))
        if not (1 <= i <= len(self.rows)) or not (1 <= j <= len(self.rows[0])):
            raise TIError("ERR:INVALID DIM")
        return self.rows[i - 1][j - 1]


def dv(a, b):
    a, b = num(a), num(b)
    if b == 0:
        raise TIError("ERR:DIVIDE BY 0")
    return a / b


def f_sub(s, a, n):
    if not isinstance(s, str):
        raise TIError("ERR:DATA TYPE")
    a, n = int(num(a)), int(num(n))
    if a < 1 or n < 1:
        raise TIError("ERR:DOMAIN")
    if a + n - 1 > len(s):
        raise TIError("ERR:INVALID DIM")
    return s[a - 1:a - 1 + n]


def f_length(s):
    if not isinstance(s, str):
        raise TIError("ERR:DATA TYPE")
    return D(len(s))


def f_instring(s, t, start=D(1)):
    if not isinstance(s, str) or not isinstance(t, str):
        raise TIError("ERR:DATA TYPE")
    return D(s.find(t, int(start) - 1) + 1)


def each(f):
    def g(x, *a):
        if isinstance(x, TL):
            return TL(f(v, *a) for v in x)
        return f(x, *a)
    return g


f_int = each(lambda x: num(x).to_integral_value(rounding=ROUND_FLOOR))
f_round = each(lambda x, n=D(9): num(x).quantize(D(1).scaleb(-int(num(n))), rounding=ROUND_HALF_UP)
               if num(x).adjusted() + int(num(n)) < 30 else num(x))
f_fpart = each(lambda x: num(x) - num(x).to_integral_value(rounding="ROUND_DOWN"))
f_ipart = each(lambda x: num(x).to_integral_value(rounding="ROUND_DOWN"))
f_abs = each(lambda x: abs(num(x)))


def f_log(x):
    if isinstance(x, TL):
        return TL(f_log(v) for v in x)
    x = num(x)
    if x <= 0:
        raise TIError("ERR:DOMAIN")
    return x.log10()


def f_ln(x):
    x = num(x)
    if x <= 0:
        raise TIError("ERR:DOMAIN")
    return x.ln()


def f_sqrt(x):
    x = num(x)
    if x < 0:
        raise TIError("ERR:NONREAL ANS")
    return x.sqrt()


def f_max(a, b=None):
    if b is None:
        if not isinstance(a, TL) or not a:
            raise TIError("ERR:DATA TYPE")
        return max(a)
    if isinstance(a, TL) or isinstance(b, TL):
        raise TIError("UNSUPPORTED max of list")
    return max(num(a), num(b))


def f_min(a, b=None):
    if b is None:
        if not isinstance(a, TL) or not a:
            raise TIError("ERR:DATA TYPE")
        return min(a)
    if isinstance(a, TL) or isinstance(b, TL):
        raise TIError("UNSUPPORTED min of list")
    return min(num(a), num(b))


def f_sum(l):
    if not isinstance(l, TL):
        raise TIError("ERR:DATA TYPE")
    if not l:
        raise TIError("ERR:INVALID DIM")
    return sum(l, D(0))


def f_mean(l):
    return f_sum(l) / len(l)


def f_dim(x):
    if isinstance(x, TL):
        return D(len(x))
    if isinstance(x, TM):
        return TL([D(len(x.rows)), D(len(x.rows[0]))])
    raise TIError("ERR:DATA TYPE")


def f_augment(a, b):
    if not isinstance(a, TL) or not isinstance(b, TL):
        raise TIError("ERR:DATA TYPE")
    if not a or not b:
        raise TIError("ERR:INVALID DIM")
    return TL(list(a) + list(b))


def f_gcd(a, b):
    a, b = num(a), num(b)
    if a != a.to_integral_value() or b != b.to_integral_value() or a < 0 or b < 0:
        raise TIError("ERR:DOMAIN")
    import math
    return D(math.gcd(int(a), int(b)))


def f_rref(m):
    rows = [[Fraction(str(x)) for x in r] for r in m.rows]
    nr, nc = len(rows), len(rows[0])
    if nr > nc:
        raise TIError("ERR:INVALID DIM")
    lead = 0
    for r in range(nr):
        if lead >= nc:
            break
        i = r
        while rows[i][lead] == 0:
            i += 1
            if i == nr:
                i = r
                lead += 1
                if lead == nc:
                    break
        if lead == nc:
            break
        rows[i], rows[r] = rows[r], rows[i]
        lv = rows[r][lead]
        rows[r] = [x / lv for x in rows[r]]
        for i in range(nr):
            if i != r:
                f = rows[i][lead]
                rows[i] = [a - f * b for a, b in zip(rows[i], rows[r])]
        lead += 1
    return TM([[D(x.numerator) / D(x.denominator) for x in r] for r in rows])


def tostring(x):
    if isinstance(x, TL):
        return "{" + ",".join(tostring(v) for v in x) + "}"
    x = num(x)
    if x == 0:
        return "0"
    neg = x < 0
    a = abs(x)
    r = a.quantize(D(1).scaleb(a.adjusted() - 9), rounding=ROUND_HALF_UP)
    e = r.adjusted()
    if e >= 10 or e < -3:
        m = r.scaleb(-e).normalize()
        s = format(m, "f") + "ᴇ" + (("⁻" + str(-e)) if e < 0 else str(e))
    else:
        s = format(r.normalize(), "f")
        if "." in s:
            s = s.rstrip("0").rstrip(".")
        if s.startswith("0."):
            s = s[1:]  # the calculator shows .5, not 0.5
    return ("⁻" if neg else "") + s


FUNCS = [("toString(", "tostring("), ("inString(", "f_instring("), ("length(", "f_length("),
         ("augment(", "f_augment("), ("sub(", "f_sub("), ("expr(", "V.f_expr("), ("int(", "f_int("),
         ("iPart(", "f_ipart("), ("round(", "f_round("), ("log(", "f_log("), ("ln(", "f_ln("),
         ("√(", "f_sqrt("), ("abs(", "f_abs("), ("min(", "f_min("), ("max(", "f_max("),
         ("fPart(", "f_fpart("), ("not(", "f_not("), ("sum(", "f_sum("), ("mean(", "f_mean("),
         ("dim(", "f_dim("), ("gcd(", "f_gcd("), ("rref(", "f_rref(")]


def f_not(x):
    if isinstance(x, TL):
        return TL(D(int(v == 0)) for v in x)
    return D(int(num(x) == 0))


def to_py(expr):
    out = []
    i = 0
    prev_val = False  # last emitted piece ends a value (for implied multiplication)

    def emit(piece, starts_val, ends_val):
        nonlocal prev_val
        if starts_val and prev_val:
            out.append("*")
        out.append(piece)
        prev_val = ends_val

    while i < len(expr):
        c = expr[i]
        if c == '"':
            j = expr.find('"', i + 1)
            j = len(expr) if j < 0 else j
            emit(repr(expr[i + 1:j]), True, True)
            i = j + 1
            continue
        m = re.match(r"(\d+\.?\d*|\.\d+)(ᴇ⁻?\d+)?", expr[i:])
        if m:
            t = m.group(0).replace("ᴇ⁻", "E-").replace("ᴇ", "E")
            emit(f'D("{t}")', True, True)
            i += len(m.group(0))
            continue
        if c == "ᴇ":
            m = re.match(r"ᴇ⁻?\d+", expr[i:])
            if not m:
                raise TIError("ERR:SYNTAX")
            emit('D("1' + m.group(0).replace("ᴇ⁻", "E-").replace("ᴇ", "E") + '")', True, True)
            i += len(m.group(0))
            continue
        if expr.startswith(" and ", i) or expr.startswith(" or ", i):
            w = " and " if expr.startswith(" and ", i) else " or "
            emit(w, False, False)
            i += len(w)
            continue
        for tok, py in FUNCS:
            if expr.startswith(tok, i):
                emit(py, True, False)
                i += len(tok)
                break
        else:
            m = re.match(r"Str\d|L[₁₂₃₄₅₆]|\[[A-J]\]", expr[i:])
            if m:
                name = m.group(0)
                emit(f"V.get('{name}')", True, True)
                i += len(name)
                if expr.startswith("(", i):  # list/matrix element access
                    out.append("(")
                    prev_val = False
                    i += 1
                continue
            if c.isalpha() and c.isupper() or c in "θλ":
                emit(f"V.get('{c}')", True, True)
            elif c == "(":
                emit("(", True, False)
            elif c == ")":
                emit(")", False, True)
            elif c == "{":
                emit("TL([", True, False)
            elif c == "}":
                emit("])", False, True)
            elif c == "²":
                emit("**2", False, True)
            elif c == "⁻":
                emit("-", False, False)
            elif c == "=":
                emit("==", False, False)
            elif c in "≠≤≥":
                emit({"≠": "!=", "≤": "<=", "≥": ">="}[c], False, False)
            elif c == "^":
                emit("**", False, False)
            elif c == "/":
                emit("/", False, False)
            elif c in "+-*,<> ":
                emit(c, False, False)
            else:
                raise TIError(f"ERR:SYNTAX char {c!r} in {expr}")
            i += 1
    return "".join(out)


def split_top(s, seps):
    out, depth, q, cur, i = [], 0, False, "", 0
    while i < len(s):
        c = s[i]
        if c == '"':
            q = not q
        elif not q and c in "({[":
            depth += 1
        elif not q and c in ")}]":
            depth -= 1
        hit = None
        if not q and depth == 0:
            for sep in seps:
                if s.startswith(sep, i):
                    hit = sep
                    break
        if hit:
            out.append(cur)
            cur = ""
            i += len(hit)
            continue
        cur += c
        i += 1
    out.append(cur)
    return out


def split_args(s):
    return split_top(s, [","])


def load_sources():
    """Program sources with the build's lookup tables filled in."""
    code = open(os.path.join(ROOT, "build.py")).read()
    code = code.split('out = ROOT / "build"')[0]
    code = "\n".join(l for l in code.split("\n") if "tivars" not in l)
    g = {"__file__": os.path.join(ROOT, "build.py"), "__name__": "buildfill"}
    exec(code, g)
    fill = g["FILL"]
    src = {}
    for fn in os.listdir(os.path.join(ROOT, "src")):
        if fn.endswith(".txt"):
            t = open(os.path.join(ROOT, "src", fn)).read()
            for k, v in fill.items():
                t = t.replace(k, v)
            src[fn[:-4]] = t
    src = g["inline_helpers"](src)
    return src, g


class TI:
    def __init__(self, sources, inputs):
        self.sources = sources
        self.inputs = list(inputs)
        self.V = {}
        self.set_vars = set()
        self.unset_reads = []
        self.screen = []
        self.steps = 0
        self.cur = ""

    def get(self, k):
        if k.startswith("Str"):
            if k not in self.V:
                raise TIError("ERR:UNDEFINED " + k)
            return self.V[k]
        if re.fullmatch(r"L[₁₂₃₄₅₆]", k):
            if k not in self.V:
                self.V[k] = TL()
            return self.V[k]
        if k.startswith("["):
            if k not in self.V:
                raise TIError("ERR:UNDEFINED " + k)
            return self.V[k]
        if k not in self.set_vars:
            self.unset_reads.append((self.cur, k))
        return self.V.get(k, D(0))

    def f_expr(self, s):
        if not isinstance(s, str):
            raise TIError("ERR:DATA TYPE")
        if s == "":
            raise TIError("ERR:SYNTAX")
        return self.ev(s)

    def ev(self, e):
        e = e.strip()
        for op in (" or ", " and "):
            parts = split_top(e, [op])
            if len(parts) > 1:
                vals = [self.ev(p) for p in parts]
                b = [num(v) != 0 for v in vals]
                return D(int(any(b) if op == " or " else all(b)))
        py = to_py(e)
        g = dict(D=D, TL=TL, tostring=tostring, f_instring=f_instring, f_length=f_length, f_sub=f_sub,
                 f_int=f_int, f_ipart=f_ipart, f_round=f_round, f_log=f_log, f_ln=f_ln, f_sqrt=f_sqrt,
                 f_abs=f_abs, f_min=f_min, f_max=f_max, f_fpart=f_fpart, f_not=f_not, f_sum=f_sum,
                 f_mean=f_mean, f_dim=f_dim, f_augment=f_augment, f_gcd=f_gcd, f_rref=f_rref, V=self)
        try:
            r = eval(py, g)
        except TIError:
            raise
        except ZeroDivisionError:
            raise TIError("ERR:DIVIDE BY 0")
        except InvalidOperation:
            raise TIError("ERR:DOMAIN")
        except SyntaxError:
            raise TIError("ERR:SYNTAX in " + e)
        except TypeError as t:
            raise TIError(f"ERR:DATA TYPE ({t}) in {e}")
        except OverflowError:
            raise TIError("ERR:OVERFLOW")
        if isinstance(r, bool):
            r = D(int(r))
        if isinstance(r, int):
            r = D(r)
        if isinstance(r, list) and not isinstance(r, TL):
            r = TL(r)
        return chk(r)

    def assign(self, target, v):
        target = target.strip()
        m = re.fullmatch(r"(L[₁₂₃₄₅₆])\((.+)\)", target)
        if m:
            lst = self.get(m.group(1))
            i = int(num(self.ev(m.group(2))))
            if i == len(lst) + 1:
                lst.append(num(v))
            elif 1 <= i <= len(lst):
                lst[i - 1] = num(v)
            else:
                raise TIError("ERR:INVALID DIM")
            return
        m = re.fullmatch(r"(\[[A-J]\])\((.+),(.+)\)", target)
        if m:
            mat = self.get(m.group(1))
            i, j = int(num(self.ev(m.group(2)))), int(num(self.ev(m.group(3))))
            if not (1 <= i <= len(mat.rows) and 1 <= j <= len(mat.rows[0])):
                raise TIError("ERR:INVALID DIM")
            mat.rows[i - 1][j - 1] = num(v)
            return
        m = re.fullmatch(r"dim\((.+)\)", target)
        if m:
            name = m.group(1)
            if re.fullmatch(r"L[₁₂₃₄₅₆]", name):
                n = int(num(v))
                if n < 1 or n > 999:
                    raise TIError("ERR:INVALID DIM")
                lst = self.get(name)
                del lst[n:]
                lst.extend([D(0)] * (n - len(lst)))
            else:
                if not isinstance(v, TL) or len(v) != 2:
                    raise TIError("ERR:DATA TYPE")
                r, c = int(v[0]), int(v[1])
                if r < 1 or c < 1 or r > 99 or c > 99:
                    raise TIError("ERR:INVALID DIM")
                old = self.V.get(name)
                rows = [[(old.rows[i][j] if old and i < len(old.rows) and j < len(old.rows[0]) else D(0))
                         for j in range(c)] for i in range(r)]
                self.V[name] = TM(rows)
            return
        if target.startswith("Str"):
            if not isinstance(v, str):
                raise TIError("ERR:DATA TYPE")
        elif re.fullmatch(r"L[₁₂₃₄₅₆]", target):
            if not isinstance(v, TL):
                raise TIError("ERR:DATA TYPE")
            v = TL(v)
        elif target.startswith("["):
            if not isinstance(v, TM):
                raise TIError("ERR:DATA TYPE")
        else:
            if isinstance(v, (str, TL, TM)):
                raise TIError("ERR:DATA TYPE")
        self.V[target] = v
        self.set_vars.add(target)

    def call(self, name):
        if name not in self.sources:
            raise TIError("ERR:UNDEFINED prgm" + name)
        lines = self.sources[name].split("\n")
        saved = self.cur
        try:
            self.exec_lines(name, lines)
        except Done:
            pass
        self.cur = saved

    def exec_lines(self, name, lines):
        def find(lab):
            for k, l in enumerate(lines):
                if l.rstrip() == "Lbl " + lab:
                    return k
            raise TIError("ERR:LABEL " + lab)

        def skip_block(k, stop_else=True):
            depth = 0
            while k < len(lines):
                l = lines[k].rstrip()
                if l == "Then" or l.startswith("For(") or l.startswith("While ") or l.startswith("Repeat "):
                    depth += 1
                elif l == "End":
                    if depth == 0:
                        return k, "End"
                    depth -= 1
                elif l == "Else" and depth == 0 and stop_else:
                    return k, "Else"
                k += 1
            raise TIError("ERR:SYNTAX missing End")

        i = 0
        stack = []
        while i < len(lines):
            self.steps += 1
            if self.steps > 400000:
                raise TIError("INFINITE LOOP")
            l = lines[i].rstrip()
            self.cur = f"{name}:{i + 1}"
            i += 1
            if l == "" or l.startswith("Lbl ") or l in ("Normal", "Float", "Pause"):
                continue
            if l == "Stop":
                raise Done()
            if l == "ClrHome":
                self.screen.append("--CLR--")
                continue
            if l.startswith("prgm"):
                self.call(l[4:])
                continue
            if l.startswith("Menu("):
                labs = re.findall(r'"[^"]*",(\w+)', l)
                if not self.inputs:
                    raise NeedInput(self.cur)
                k = int(self.inputs.pop(0))
                if not 1 <= k <= len(labs):
                    raise TIError("BAD MENU PICK")
                i = find(labs[k - 1])
                stack.clear()
                continue
            if l.startswith("Goto "):
                i = find(l[5:])
                stack.clear()
                continue
            if l == "Return":
                raise Done()
            if l.startswith("Disp "):
                for part in split_args(l[5:]):
                    v = self.ev(part)
                    self.screen.append(v if isinstance(v, str) else tostring(v))
                continue
            if l.startswith("Output("):
                a = split_args(l[7:-1])
                v = self.ev(a[2])
                self.screen.append(v if isinstance(v, str) else tostring(v))
                continue
            if l.startswith("Pause "):
                if l[6:].strip():
                    v = self.ev(l[6:])
                    self.screen.append(v if isinstance(v, str) else tostring(v))
                continue
            if l.startswith("Input "):
                a = split_args(l[6:])
                var = a[-1].strip()
                if len(a) > 1:
                    p = self.ev(a[0])
                    self.screen.append(p if isinstance(p, str) else tostring(p))
                if not self.inputs:
                    raise NeedInput(self.cur)
                val = self.inputs.pop(0)
                if var.startswith("Str"):
                    self.assign(var, val)
                else:
                    self.assign(var, self.ev(val))
                continue
            if l.startswith("Fill("):
                a = split_args(l[5:-1])
                v = num(self.ev(a[0]))
                obj = self.get(a[1].strip())
                if isinstance(obj, TL):
                    for k in range(len(obj)):
                        obj[k] = v
                else:
                    obj.rows = [[v] * len(r) for r in obj.rows]
                continue
            if l.startswith("SortA("):
                a = [x.strip() for x in split_args(l[6:-1])]
                key = self.get(a[0])
                others = [self.get(x) for x in a[1:]]
                if any(len(o) != len(key) for o in others):
                    raise TIError("ERR:DIM MISMATCH")
                order = sorted(range(len(key)), key=lambda k: key[k])
                for lst in [key] + others:
                    lst[:] = [lst[k] for k in order]
                continue
            if l.startswith("If "):
                c = self.ev(l[3:])
                if isinstance(c, (TL, str)):
                    raise TIError("ERR:DATA TYPE in If")
                nxt = lines[i].rstrip() if i < len(lines) else ""
                if nxt == "Then":
                    if c != 0:
                        stack.append(("if",))
                        i += 1
                    else:
                        j, kind = skip_block(i + 1)
                        if kind == "Else":
                            stack.append(("if",))
                        i = j + 1
                else:
                    if c == 0:
                        i += 1
                continue
            if l == "Else":
                stack.pop()
                j, _ = skip_block(i, stop_else=False)
                i = j + 1
                continue
            if l.startswith("For("):
                body = l[4:-1] if l.endswith(")") else l[4:]
                a = split_args(body)
                var, lo, hi = a[0], self.ev(a[1]), self.ev(a[2])
                step = self.ev(a[3]) if len(a) > 3 else D(1)
                self.assign(var, lo)
                if (step > 0 and lo > hi) or (step < 0 and lo < hi):
                    j, _ = skip_block(i, stop_else=False)
                    i = j + 1
                else:
                    stack.append(("for", i, var, hi, step))
                continue
            if l.startswith("While "):
                if self.ev(l[6:]) != 0:
                    stack.append(("while", i - 1))
                else:
                    j, _ = skip_block(i, stop_else=False)
                    i = j + 1
                continue
            if l == "End":
                if not stack:
                    raise TIError("ERR:SYNTAX stray End")
                top = stack.pop()
                if top[0] == "for":
                    _, start, var, hi, step = top
                    self.V[var] = self.V[var] + step
                    if (step > 0 and self.V[var] <= hi) or (step < 0 and self.V[var] >= hi):
                        stack.append(top)
                        i = start
                elif top[0] == "while":
                    i = top[1]
                continue
            if "→" in l:
                parts = split_top(l, ["→"])
                v = self.ev("→".join(parts[:-1]))
                self.assign(parts[-1], v)
                continue
            if re.match(r"^[A-Za-z]+ ", l):
                raise TIError("UNSUPPORTED: " + l)
            self.ev(l)


def run(name, inputs, sources=None):
    if sources is None:
        sources, _ = load_sources()
    t = TI(sources, inputs)
    try:
        t.call(name)
    except Done:
        pass
    return t

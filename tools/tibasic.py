"""Small TI-BASIC interpreter for testing chem-calc programs on a computer.

It follows TI-84 Plus CE rules where they matter for these programs:
- numbers are 14-digit decimals; results past 1E100 raise ERR:OVERFLOW
- int( is floor, round(x,0) rounds half away from zero
- toString( uses Normal Float mode: up to 10 significant digits,
  scientific form at or past 1E10 or below 1E-3
- sub(, inString( and expr( raise the same errors the calculator raises
- `and` / `or` evaluate both sides, as on the calculator
Only the commands these programs use are supported.
"""
import re
from decimal import Decimal as D, getcontext, ROUND_HALF_UP, ROUND_FLOOR, InvalidOperation

getcontext().prec = 14


class TIError(Exception):
    pass


class Done(Exception):
    pass


def chk(x):
    if isinstance(x, D) and x != 0 and abs(x) >= D("1E100"):
        raise TIError("ERR:OVERFLOW")
    return x


def num(x):
    if isinstance(x, bool):
        return D(int(x))
    if isinstance(x, D):
        return x
    if isinstance(x, int):
        return D(x)
    raise TIError("ERR:DATA TYPE")


def f_sub(s, a, n):
    if not isinstance(s, str):
        raise TIError("ERR:DATA TYPE")
    a, n = int(num(a)), int(num(n))
    if a < 1 or n < 1 or a + n - 1 > len(s):
        raise TIError("ERR:DOMAIN" if n < 1 or a < 1 else "ERR:INVALID DIM")
    return s[a - 1:a - 1 + n]


def f_length(s):
    if not isinstance(s, str):
        raise TIError("ERR:DATA TYPE")
    return D(len(s))


def f_instring(s, t, start=D(1)):
    return D(s.find(t, int(start) - 1) + 1)


def f_int(x):
    return num(x).to_integral_value(rounding=ROUND_FLOOR)


def f_round(x, n=D(9)):
    return num(x).quantize(D(1).scaleb(-int(n)), rounding=ROUND_HALF_UP)


def f_log(x):
    x = num(x)
    if x <= 0:
        raise TIError("ERR:DOMAIN")
    return x.log10()


def f_fpart(x):
    x = num(x)
    return x - x.to_integral_value(rounding="ROUND_DOWN")


def tostring(x):
    x = num(x)
    if x == 0:
        return "0"
    neg = x < 0
    a = abs(x)
    r = D(a).quantize(D(1).scaleb(a.adjusted() - 9), rounding=ROUND_HALF_UP)
    e = r.adjusted()
    if e >= 10 or e < -3:
        m = (r.scaleb(-e)).normalize()
        ms = format(m, "f")
        s = ms + "ᴇ" + (("⁻" + str(-e)) if e < 0 else str(e))
    else:
        s = format(r.normalize(), "f")
        if "." in s:
            s = s.rstrip("0").rstrip(".")
    return ("⁻" if neg else "") + s


def to_py(expr):
    out = []
    i = 0
    while i < len(expr):
        c = expr[i]
        if c == '"':
            j = expr.index('"', i + 1) if '"' in expr[i + 1:] else len(expr)
            out.append(repr(expr[i + 1:j]))
            i = j + 1
            continue
        m = re.match(r"(\d+\.?\d*|\.\d+)(ᴇ⁻?\d+)?", expr[i:])
        if m:
            t = m.group(0).replace("ᴇ⁻", "E-").replace("ᴇ", "E")
            out.append(f'D("{t}")')
            i += len(m.group(0))
            continue
        if expr.startswith("ᴇ", i):
            m = re.match(r"ᴇ⁻?\d+", expr[i:])
            if not m:
                raise TIError("ERR:SYNTAX")
            out.append('D("1' + m.group(0).replace("ᴇ⁻", "E-").replace("ᴇ", "E") + '")')
            i += len(m.group(0))
            continue
        for tok, py in (("toString(", "tostring("), ("inString(", "f_instring("), ("length(", "f_length("),
                        ("sub(", "f_sub("), ("expr(", "f_expr("), ("int(", "f_int("), ("round(", "f_round("),
                        ("log(", "f_log("), ("abs(", "abs("), ("min(", "min("), ("max(", "max("),
                        ("fPart(", "f_fpart("), ("not(", "(not "), (" and ", " and "), (" or ", " or "),
                        ("≠", "!="), ("≤", "<="), ("≥", ">="), ("^", "**"), ("⁻", "-")):
            if expr.startswith(tok, i):
                out.append(py)
                i += len(tok)
                break
        else:
            if c == "=":
                out.append("==")
            elif re.match(r"Str\d", expr[i:]):
                out.append("V['" + expr[i:i + 4] + "']")
                i += 3
            elif c.isalpha() and c.isupper():
                out.append(f"V['{c}']")
            elif c in "+-*/(),<> ":
                out.append(c)
            else:
                raise TIError("ERR:SYNTAX")
            i += 1
    return "".join(out)


class TI:
    def __init__(self, src, inputs):
        self.lines = [l for l in src.split("\n")]
        self.inputs = list(inputs)
        self.V = {}
        self.screen = []
        self.steps = 0

    def ev(self, e):
        for op in (" or ", " and "):
            parts = top_split(e, op)
            if len(parts) > 1:
                vals = [self.ev(p) for p in parts]  # TI evaluates every side
                b = [v != 0 for v in vals]
                return D(int(any(b) if op == " or " else all(b)))
        py = to_py(e)
        g = dict(D=D, tostring=tostring, f_instring=f_instring, f_length=f_length, f_sub=f_sub,
                 f_int=f_int, f_round=f_round, f_log=f_log, f_fpart=f_fpart, f_expr=self.f_expr, V=self)
        try:
            r = eval(py, g)
        except TIError:
            raise
        except KeyError as k:
            raise TIError("ERR:UNDEFINED " + str(k))
        except (InvalidOperation, ZeroDivisionError):
            raise TIError("ERR:DIVIDE BY 0/DOMAIN")
        except SyntaxError:
            raise TIError("ERR:SYNTAX in " + e)
        except TypeError as t:
            raise TIError("ERR:DATA TYPE " + str(t) + " in " + e)
        if isinstance(r, bool):
            r = D(int(r))
        if isinstance(r, int):
            r = D(r)
        if isinstance(r, D):
            r = chk(+r)
        return r

    def __getitem__(self, k):
        if k not in self.V:
            if k.startswith("Str"):
                raise TIError("ERR:UNDEFINED " + k)
            return D(0)
        return self.V[k]

    def f_expr(self, s):
        if s == "":
            raise TIError("ERR:SYNTAX")
        r = self.ev(s)
        return r

    def find(self, lab):
        for i, l in enumerate(self.lines):
            if l == "Lbl " + lab:
                return i
        raise TIError("ERR:LABEL " + lab)

    def skip_block(self, i, stop_else=True):
        """From line i (inside a block), find the matching Else or End."""
        depth = 0
        while i < len(self.lines):
            l = self.lines[i]
            if l == "Then" or l.startswith("For(") or l.startswith("While "):
                depth += 1
            elif l == "End":
                if depth == 0:
                    return i, "End"
                depth -= 1
            elif l == "Else" and depth == 0 and stop_else:
                return i, "Else"
            i += 1
        raise TIError("ERR:SYNTAX missing End")

    def run(self):
        i = 0
        stack = []
        while i < len(self.lines):
            self.steps += 1
            if self.steps > 200000:
                raise TIError("INFINITE LOOP")
            l = self.lines[i].rstrip()
            i += 1
            if l == "" or l.startswith("Lbl ") or l in ("Normal", "Float", "ClrHome", "Pause"):
                if l == "ClrHome":
                    self.screen.append("--CLR--")
                continue
            if l.startswith("Menu("):
                labs = re.findall(r'"[^"]*",(\w+)', l)
                pick = self.inputs.pop(0)
                i = self.find(labs[int(pick) - 1])
                continue
            if l.startswith("Goto "):
                i = self.find(l[5:])
                stack.clear()
                continue
            if l == "Return" or l == "Stop":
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
            if l.startswith("Input "):
                a = split_args(l[6:])
                var = a[1]
                val = self.inputs.pop(0)
                if var.startswith("Str"):
                    self.V[var] = val
                else:
                    self.V[var] = self.ev(val)
                continue
            if l.startswith("If "):
                c = self.ev(l[3:])
                if self.lines[i] == "Then":
                    if c != 0:
                        stack.append(("if", None))
                        i += 1
                    else:
                        j, kind = self.skip_block(i + 1)
                        if kind == "Else":
                            stack.append(("if", None))
                        i = j + 1
                else:
                    if c == 0:
                        i += 1
                continue
            if l == "Else":
                stack.pop()
                j, _ = self.skip_block(i, stop_else=False)
                i = j + 1
                continue
            if l.startswith("For("):
                a = split_args(l[4:-1] if l.endswith(")") else l[4:])
                var, lo, hi = a[0], self.ev(a[1]), self.ev(a[2])
                self.V[var] = lo
                if lo > hi:
                    j, _ = self.skip_block(i, stop_else=False)
                    i = j + 1
                else:
                    stack.append(("for", i, var, a[2]))
                continue
            if l.startswith("While "):
                if self.ev(l[6:]) != 0:
                    stack.append(("while", i - 1))
                else:
                    j, _ = self.skip_block(i, stop_else=False)
                    i = j + 1
                continue
            if l == "End":
                top = stack.pop()
                if top[0] == "for":
                    _, start, var, hi = top
                    self.V[var] = self.V[var] + 1
                    if self.V[var] <= self.ev(hi):
                        stack.append(top)
                        i = start
                elif top[0] == "while":
                    i = top[1]
                continue
            if "→" in l:
                e, var = l.rsplit("→", 1)
                v = self.ev(e)
                if var.startswith("Str") and not isinstance(v, str):
                    raise TIError("ERR:DATA TYPE")
                if not var.startswith("Str") and isinstance(v, str):
                    raise TIError("ERR:DATA TYPE")
                self.V[var] = v
                continue
            raise TIError("UNSUPPORTED: " + l)


def split_args(s):
    out, depth, cur, q = [], 0, "", False
    for c in s:
        if c == '"':
            q = not q
        if not q and c == "(":
            depth += 1
        if not q and c == ")":
            depth -= 1
        if c == "," and depth == 0 and not q:
            out.append(cur)
            cur = ""
        else:
            cur += c
    out.append(cur)
    return out


def run(src, inputs):
    t = TI(src, inputs)
    try:
        t.run()
    except Done:
        pass
    return t.screen


def top_split(s, op):
    out, depth, q, cur, i = [], 0, False, "", 0
    while i < len(s):
        c = s[i]
        if c == '"':
            q = not q
        elif not q and c == "(":
            depth += 1
        elif not q and c == ")":
            depth -= 1
        if not q and depth == 0 and s.startswith(op, i):
            out.append(cur)
            cur = ""
            i += len(op)
            continue
        cur += c
        i += 1
    out.append(cur)
    return out

"""Run SNC's real TI-BASIC code on many inputs and check every answer."""
import random, sys, os
from decimal import Decimal as D, ROUND_HALF_UP, getcontext
sys.path.insert(0, os.path.dirname(__file__))
from tibasic import run, TIError, load_sources
SOURCES, _ = load_sources()
getcontext().prec = 60
SRC = open(os.path.join(os.path.dirname(__file__), "..", "src", "SNC.txt")).read()


def clean(s):
    s = s.replace(",", "").replace(" ", "").replace("-", "⁻").replace("E", "ᴇ")
    if "*10^" in s:
        s = s.replace("*10^", "ᴇ")
    return s


def expected(typed, power=None):
    """Independent answer: returns dict or None for 'should be rejected'."""
    s = clean(typed)
    p = power
    if p is not None:
        p = p.replace(",", "").replace(" ", "").replace("-", "⁻")
        if not p or not all(c in "0123456789⁻" for c in p) or "⁻" in p[1:] or p == "⁻" or len(p) > 3:
            return None
    import re
    m = re.fullmatch(r"(⁻?)(\d*\.?\d*)(?:ᴇ(⁻?\d+))?", s)
    if not m or not re.search(r"\d", m.group(2)) or m.group(2).count(".") > 1:
        return None
    sign, mant, ex = m.groups()
    w = int(ex.replace("⁻", "-")) if ex else 0
    if abs(w) > 99:
        return "POWERRANGE"
    e = w + (int(p.replace("⁻", "-")) if p else 0)
    digits = mant.replace(".", "").lstrip("0") or "0"
    if "." not in mant:
        digits = digits.rstrip("0") or "0"
    n = min(len(digits), 10)
    val = D(mant if mant not in (".",) else "0")
    if val == 0:
        return "ZERO"
    g = val.adjusted()
    r = val.scaleb(-g).quantize(D(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if r >= 10:
        g += 1
        r = (r / 10).quantize(D(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    G = g + e
    if G > 99 or G < -99:
        return "RANGE"
    ds = format(r, "f").replace(".", "")
    neg = "⁻" if sign else ""
    ts = lambda k: ("⁻" + str(-k)) if k < 0 else str(k)
    sci = neg + ds[0] + ("." + ds[1:] if n > 1 else "") + "x10^" + ts(G)
    H = G + 1
    if H <= 0:
        std = "0." + "0" * (-H) + ds
    elif n <= H:
        std = ds + "0" * (H - n) + ("." if n == H and ds[-1] == "0" else "")
    else:
        std = ds[:H] + "." + ds[H:]
    std = neg + std
    E3 = 3 * (G // 3)
    K = G - E3 + 1
    eng = (ds + "0" * (K - n)) if n <= K else ds[:K] + "." + ds[K:]
    eng = neg + eng + "x10^" + ts(E3)
    return dict(sci=sci, std=std, eng=eng, n=n, g=G)


def check(mode, typed, power=None):
    inp = [str(mode), typed] + ([power] if mode == 2 else [])
    exp = expected(typed, power if mode == 2 else None)
    try:
        srcs = dict(SOURCES); srcs['SNC'] = SRC
        scr = [x for x in run('SNC', inp, srcs).screen if x != '--CLR--']
    except TIError as err:
        return f"CRASH {err}"
    except IndexError:
        return "ASKED FOR MORE INPUT"
    text = " | ".join(scr)
    if exp is None:
        return None if "NOT A NUMBER" in text else f"should reject, got {text}"
    if exp == "POWERRANGE":
        return None if "POWER MUST" in text else f"should say power range, got {text}"
    if exp == "RANGE":
        return None if "TOO BIG" in text else f"should say too big, got {text}"
    if exp == "ZERO":
        return None if "ZERO HAS" in text else f"should say zero, got {text}"
    if mode == 2:
        got = scr[scr.index("ANSWER:") + 1]
        return None if got == exp["std"] else f"std want {exp['std']} got {got}"
    i = scr.index("ANSWER:")
    sci, enot, eng = scr[i + 1], scr[i + 2], scr[i + 4]
    std = scr[scr.index("STANDARD FORM:") + 1]
    errs = []
    if sci != exp["sci"]: errs.append(f"sci want {exp['sci']} got {sci}")
    if enot != "E: " + exp["sci"].replace("x10^", "ᴇ"): errs.append(f"E got {enot}")
    if eng != exp["eng"]: errs.append(f"eng want {exp['eng']} got {eng}")
    if std != exp["std"]: errs.append(f"std want {exp['std']} got {std}")
    if scr[i + 8] != "SIG FIGS: " + str(exp["n"]): errs.append(f"sigfigs want {exp['n']} got {scr[i+8]}")
    for line in scr:
        if len(line) > 26 and line not in (std,):
            errs.append(f"line too wide for screen: {line}")
    if len(std) > 25 * 9: errs.append("standard form too long for screen")
    return "; ".join(errs) or None


def cases():
    fixed = ["52,300,000", "52300000", "52,300,000.", "0.00450", "0.0045", "450", "4500", "4500.", "1", "9",
             "10", "100", "100.", "1000", "0.1", "0.10", "0.001", "1.0", "1.00", "9.999", "9.9999", "99.95",
             "0.0009995", "999999999999", "12345678901234", "1234567890", "1.234567890", "0.000000000001",
             "⁻52300000", "-52300000", "-0.00450", "6.022ᴇ23", "6.022E23", "6.626ᴇ⁻34", "6.626E-34",
             "6.022*10^23", "1.6*10^-19", "⁻1.6ᴇ⁻19", "3ᴇ8", "1ᴇ99", "9.99ᴇ99", "9.999ᴇ99", "1ᴇ⁻99", "1ᴇ-100",
             "5ᴇ100", "1,000", "1,000,000,000", "0", "0.0", "0.000", "000", "⁻0", "007", "0.5", ".5", "5.",
             "123.456", "1 000", "299,792,458", "0.08206", "8.314", "22.4", "101325", "273.15", "1.00794",
             "abc", "", "-", "⁻", ".", "1.2.3", "5ᴇ", "5ᴇ⁻", "--5", "5-3", "5⁻3", "5*3", "5*10^", "5ᴇ2ᴇ3",
             "1E5E", "e5", "ᴇ5", "5ᴇ2.5", "+5", "5/2", "(5)", "5x10^3", "5ᴇ99", "9.9999999999ᴇ99",
             "0.00000000000000000001", "100000000000000000000", "45.0ᴇ3", "0.0450ᴇ⁻2", "1234.5678901ᴇ2"]
    for f in fixed:
        yield 1, f, None
    for m, p in [("5.23", "7"), ("5.23", "-4"), ("5.230", "2"), ("1", "0"), ("6.022", "23"), ("6.626", "-34"),
                 ("52.3", "6"), ("0.523", "8"), ("⁻5.23", "3"), ("-5.23", "-3"), ("5.23", "⁻3"), ("5.23", ""),
                 ("5.23", "2.5"), ("5.23", "100"), ("5.23", "99"), ("5.23", "-99"), ("5.23", "-100"), ("9.99", "99"),
                 ("10", "99"), ("0", "5"), ("", "5"), ("5.23", "abc"), ("5.23", "--3"), ("5.23", "3-"),
                 ("5.23ᴇ2", "3"), ("1,000", "3"), ("5.23", "1,0"), ("1", "-99"), ("0.1", "-99")]:
        yield 2, m, p
    rnd = random.Random(84)
    for _ in range(1500):
        k = rnd.randint(1, 14)
        digits = "".join(rnd.choice("0123456789") for _ in range(k))
        style = rnd.randint(0, 6)
        if style == 0: s = digits
        elif style == 1: s = digits[:rnd.randint(0, k)] + "." + digits[len(digits[:0]):][:0] + digits[rnd.randint(0, k):]
        elif style == 2: s = "0." + "0" * rnd.randint(0, 12) + digits
        elif style == 3: s = digits + "0" * rnd.randint(1, 15)
        elif style == 4: s = f"{rnd.randint(1, 9)}.{digits}ᴇ{rnd.choice(['', '⁻'])}{rnd.randint(0, 99)}"
        elif style == 5: s = f"{int(digits or 0):,}"
        else: s = digits + "." + "0" * rnd.randint(0, 4)
        if rnd.random() < 0.3: s = rnd.choice(["⁻", "-"]) + s
        yield 1, s, None
    for _ in range(500):
        m = f"{rnd.randint(1, 9)}.{rnd.randint(0, 10**rnd.randint(0, 9))}"
        if rnd.random() < 0.3: m = "-" + m
        yield 2, m, str(rnd.randint(-99, 99))


if __name__ == "__main__":
    bad = 0
    total = 0
    for mode, typed, power in cases():
        total += 1
        r = check(mode, typed, power)
        if r:
            bad += 1
            if bad <= 40:
                print(f"mode {mode} {typed!r} {power!r}: {r}")
    print(f"{total} tests, {bad} failures")

# Chem Calc

Chemistry midterm programs and notes for the **TI-84 Plus CE**.

All programs are written in TI-BASIC. Every TI-84 Plus CE can run TI-BASIC without a jailbreak. Programs written in C or assembly run faster, but newer calculator OS versions block them unless you install an exploit. These programs are small, so TI-BASIC is fast enough.

## Install (TI Connect CE)

1. Download the files in the [`build`](build) folder. You need all of them, including the helper files that start with Z, which other programs use.
2. Plug the calculator into your computer and open **TI Connect CE**.
3. Open **Calculator Explorer**, then drag every `.8xp` file onto the calculator (or use **Actions → Send to Calculators**).
4. On the calculator, press **PRGM** and you'll see the programs listed.

## Running a program

Press **PRGM**, arrow to a program, press **ENTER** to paste it, then press **ENTER** again to run it.
The easiest way in is **CHEMCALC**: a menu that opens every other program.

- When a menu appears, press the option's number or arrow to it and press **ENTER**.
- For negative numbers use the **(-)** key, not the minus key.
- For ×10ⁿ use **2nd** then **,** (EE). Example: 3.25×10¹⁵ is typed `3.25E15`.
- To type letters, press **ALPHA** and then the letter key. **2nd ALPHA** turns on alpha-lock for typing several letters in a row.
- If a program pauses, press **ENTER** to continue. If you get stuck, press **ON** to stop the program.

## The programs

| Program | Covers | How to use it |
|---|---|---|
| **CHEMCALC** | Everything | Main menu. Page 2 has the rest of the programs and the notes. |
| **DENSITY** | Ch 2 density | Pick what you're solving for (density, mass or volume), then type the other two values. Example: density 2.70, volume 5.37 → mass 14.499 (round to 14.5). |
| **UNITCONV** | Ch 2 conversions | **Metric prefix**: pick the prefix you have, then the prefix you want, then type the value. km → cm on 345.48 gives 34548000. **Factor-label chain**: type the start value, then each conversion factor as TOP and BOTTOM. Type 0 for TOP when you're done. 56 mi/hr → ft/min: start 56, TOP 5280 BOTTOM 1, TOP 1 BOTTOM 60, TOP 0 → 4928 (round to 4,900). |
| **SCINOT** | Ch 2 scientific notation | **Standard → sci**: type 34560000000 → 3.456 x10^10. **Sci → standard**: coefficient 1.45, exponent -6 → 0.00000145. |
| **SIGFIGS** | Ch 2 sig figs | **Count**: type the number exactly as written (keep the trailing zeros). 0.07130 → 4. **Round**: number and how many sig figs. **Multiply/divide** and **add/subtract**: type both numbers exactly as written, pick the operation, and it applies the right rule. 8.73 × 2.6 → 23, and 27.1 + 32.786 → 59.9. |
| **ACCPREC** | Ch 1 accuracy and precision | Type your measurements as a list with braces (**2nd (** and **2nd )**), for example `{2.3,2.34,2.33,2.35}`, then the actual value. It gives % error and % spread, then says accurate, precise, both or neither. It uses a 5% cutoff for each. |
| **ATOM** | Ch 4 protons, neutrons, electrons | **From symbol**: atomic number (or 0, then type the symbol in capitals, like `NE`), mass number, and charge (for example -3 for N³⁻). It gives protons, neutrons, electrons, and cation or anion. **From P, N, E**: it gives the element, mass number and charge. |
| **NUCLEAR** | Ch 4 nuclear decay | **Find product**: parent mass number and atomic number, then the particle. 99/43 Tc with beta → 99/44 Ru. **Find parent**: works backwards. ? → 14/7 N with beta → 14/6 C. **Identify type**: enter both sides and it names the missing particle. 238/92 U → 234/90 Th is alpha. |
| **WAVE** | Ch 5 light | E = hν, ν = E/h, λ = c/ν, ν = c/λ, and E = hc/λ. Frequency 7.6E8 → E = 5.0E-25 J. Frequency 3.25E15 → λ = 9.23E-8 m. |
| **ECONFIG** | Ch 5 electron configuration | **Config from element**: atomic number (or symbol) and ion charge. It shows the full configuration, the noble-gas shortcut, valence electrons, highest energy level, and whether the ion is isoelectronic with a noble gas. O with charge -2 → 1s2 2s2 2p6, isoelectronic with Ne. **Element from config**: core noble gas atomic number (Xe = 54, or 0 for none) and the superscripts as a list, `{2,14,10,1}` → Tl. **Energy level info**: n = 3 → 9 orbitals, 18 electrons max. It doesn't handle the Cr and Cu exceptions. |
| **BALANCE** | Ch 9 balancing equations | Write your elements in an order on paper first (for example C, H, O). Enter how many elements, reactants and products. For each compound, enter how many atoms of element 1, 2, 3… it has (0 if none). C3H8 + O2 → CO2 + H2O: C3H8 = 3,8,0; O2 = 0,0,2; CO2 = 1,0,2; H2O = 0,2,1 → 1, 5, 3, 4. |
| **IONIC** | Ch 7 ionic formulas | **By group numbers**: metal group (1, 2 or 13) and nonmetal group (15, 16 or 17). **By ion charges**: for transition metals, for example Co²⁺. It gives the subscripts and how many electrons transfer. Ga + O → Ga2O3, with 6 electrons transferred. |
| **NAMER** | Ch 8 naming | Turns a formula into its name. Type the formula in two parts, in capitals: the first element or ion and its subscript, then the second element or ion and its subscript. PbO2 is `PB`, 1, then `O`, 2 → LEAD(IV) OXIDE. Co(NO3)2 is `CO`, 1, then `NO3`, 2 → COBALT(II) NITRATE. NH4Cl is `NH4`, 1, then `CL`, 1. HNO2 is `H`, 1, then `NO2`, 1 → NITROUS ACID. For a single element like O2, type `O`, 2, then `0` for the second part. It handles ionic compounds (with Roman numerals for transition metals, Sn and Pb), covalent compounds with prefixes, acids, and common polyatomic ions: NH4, OH, NO3, NO2, CO3, HCO3, SO4, SO3, PO4, CN, ClO to ClO4, C2H3O2, MnO4, CrO4, Cr2O7 and SCN. It covers elements up to radon (86). |
| **CHEMNOTE** | Every topic | Notes from the review sheet, one menu option per chapter. Press **ENTER** to go to the next page. |
| ZSF, ZSYM, ZFIND, ZTRIM | (helpers) | Don't run these yourself. SIGFIGS, ATOM, ECONFIG and NAMER need them. |

## Rebuilding from source

The source for each program is a text file in `src/`. The notes are in `notes.txt`.

```bash
pip install tivars
python build.py
```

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
| **CHEMCALC** | Everything | Main menu with three pages. Use NEXT PAGE and BACK to move between them. |
| **DENSITY** | Ch 2 density | Solves D = M/V for density, mass or volume. It also finds volume by water displacement (end level − start level) and the volume of a box (L × W × H). Density 2.70, volume 5.37 → mass 14.499 (round to 14.5). |
| **UNITCONV** | Ch 2 conversions | **Metric prefix**: pick the prefix you have and the one you want, then type the value. km → cm on 345.48 gives 34548000. For G, M, n or p, pick OTHER PREFIX and type its power (G=9, M=6, n=−9, p=−12). **Factor-label chain** works for any conversion: type the start value, then each factor as TOP and BOTTOM, and type 0 for TOP when you're done. 56 mi/hr → ft/min: start 56, TOP 5280 BOTTOM 1, TOP 1 BOTTOM 60, TOP 0 → 4928 (round to 4,900). **Square/cubic prefix** does conversions like cm³ → m³ or m² → cm². **Temperature** converts between °C, K and °F. |
| **SCINOT** | Ch 2 scientific notation | **Standard → sci**: type 34560000000 → 3.456 x10^10. **Sci → standard**: coefficient 1.45, exponent -6 → 0.00000145. |
| **SNC** | Scientific notation converter | Menu: 1 = TO sci notation (type 52,300,000 → 5.23x10^7), 2 = FROM sci notation (type 5.23, then the power 7 → 52300000). For option 1, commas are OK. Shows scientific, E notation, engineering notation, SI prefix (kilo, mega, milli...), number name (thousand...decillion), order of magnitude, sig figs, then the full standard form with correct zeros. Example: 345600000000 → 3.456x10^11, 345.6x10^9, GIGA, BILLION. Also on CHEMCALC page 3. |
| **UC** | Unit converter | Pick a type (length, temperature, area, volume, mass, time, speed, pressure, energy, power, force), then pick the FROM and TO unit numbers from the list and type the value. Example: LENGTH, FROM 9 (MILE), TO 2 (KILOMETER), 1 → 1.609344. Choose SAME TYPE to keep converting. Also on CHEMCALC page 3. |
| **CAVE** | Caveman tutor (Ch 2, Ch 9, periodic table) | Plain-word steps for: reactions (reactants/products, coefficients vs subscripts, phases, the 7 diatomics, conservation of mass, balance + atom count), ion charges by group or symbol, protons/neutrons/electrons/mass #, density (find D, M or V), E = hv, and wavelength = c / v. Shows the formula, the numbers, the calculator result, the sig-fig rule and the answer with units. Bad input gets a plain explanation. Example: DENSITY, FIND MASS, 2.70, 5.37 → 14.5 GRAMS. Also on CHEMCALC page 2. |
| **SIGFIGS** | Ch 2 sig figs | **Count**: type the number exactly as written (keep the trailing zeros). 0.07130 → 4. **Round**: number and how many sig figs. The answer is written out with the right zeros (23.0, 100., 0.00000145) and in scientific notation. **Multiply/divide** and **add/subtract**: type both numbers exactly as written, pick the operation, and it applies the right rule. 8.73 × 2.6 → 23, and 27.1 + 32.786 → 59.9. |
| **ACCPREC** | Ch 1 accuracy and precision | Type your measurements as a list with braces (**2nd (** and **2nd )**), for example `{2.3,2.34,2.33,2.35}`, then the actual value and a cutoff % (use 5 if your teacher didn't give one). It gives % error and % spread, then says accurate, precise, both or neither. |
| **ATOM** | Ch 4 protons, neutrons, electrons, isotopes | **From symbol**: atomic number (or 0, then type the symbol in capitals, like `NE`), mass number, and charge (for example −3 for N³⁻). It gives protons, neutrons, electrons, and cation or anion. **From P, N, E**: it gives the element, mass number and charge. **Average atomic mass**: type the isotope masses as a list, then their abundances in the same order. Percents and decimals both work. **% abundance**: from the average mass and two isotope masses, it gives the percent of each isotope. |
| **NUCLEAR** | Ch 4 nuclear | **Find product** and **find parent** for alpha, beta, positron, gamma, electron capture, neutron or proton emission. 99/43 Tc with beta → 99/44 Ru. ? → 14/7 N with beta → 14/6 C. **Identify type**: enter both sides and it names the missing particle. 238/92 U → 234/90 Th is alpha. **Half-life**: solves for amount left, starting amount, time passed, half-life, or number of half-lives. |
| **WAVE** | Ch 5 light | Solves all of these: E = hν, ν = E/h, λ = c/ν, ν = c/λ, E = hc/λ and λ = hc/E. Frequency 7.6E8 → E = 5.0E−25 J. Frequency 3.25E15 → λ = 9.23E−8 m. |
| **ECONFIG** | Ch 5 electron configuration | **Config from element**: atomic number (or symbol) and ion charge. Screen 1 shows the full configuration and the noble-gas shortcut. Screen 2 shows valence electrons, highest energy level, an orbital diagram of the last sublevel (↑↓ ↑ ↑), how many unpaired electrons it has, and whether the ion is isoelectronic with a noble gas. It works for all 118 elements, with the real exceptions built in: Cr, Cu, Nb, Mo, Ru, Rh, Pd, Ag, La, Ce, Gd, Pt, Au, Ac, Th, Pa, U, Np, Cm and Lr. For positive ions it removes electrons from the outermost level first, so Fe²⁺ → [Ar] 3d6. **Element from config**: core noble gas atomic number (Xe = 54, or 0 for none) and the superscripts as a list, `{2,14,10,1}` → Tl. **Energy level info**: n = 3 → 9 orbitals, 18 electrons max. |
| **BALANCE** | Ch 9 balancing equations | Write your elements in an order on paper first (for example C, H, O). Enter how many elements, reactants and products. For each compound, enter how many atoms of element 1, 2, 3… it has (0 if none). C3H8 + O2 → CO2 + H2O: C3H8 = 3,8,0; O2 = 0,0,2; CO2 = 1,0,2; H2O = 0,2,1 → 1, 5, 3, 4. For ionic equations, count charge as one more "element" (Fe³⁺ = 3, e⁻ = −1). |
| **IONIC** | Ch 7 ionic formulas | **By group numbers**: metal group (1, 2 or 13) and nonmetal group (15, 16 or 17). **By ion charges**: for transition metals, for example Co²⁺. It gives the subscripts and how many electrons transfer. Ga + O → Ga2O3, with 6 electrons transferred. |
| **PTABLE** | Ch 6 periodic table | **Element info**: type a symbol. It shows the name, atomic number, atomic mass, group and period, whether it's a metal, nonmetal or metalloid, its family (alkali metal, halogen, noble gas, transition metal…), valence electrons and usual ion charge. **Find by group/period**: group 7, period 4 → Mn. **Order by a trend**: type symbols one at a time and 0 to finish, then pick atomic radius, electronegativity, ionization energy or metallic character. F, S, AS, SN by electronegativity → Sn < As < S < F. N, O, P, S by radius → P is largest. Ionization energy follows the up-and-right trend your class uses, so Mg < Al < Si < P. |
| **SHAPES** | Ch 7 VSEPR and bonds | **Molecule shape**: type the central atom, how many atoms are bonded to it, each outer atom, and the ion charge. It gives total valence electrons (for drawing the Lewis structure), lone pairs on the center, shape, bond angle, and polar or nonpolar. SI2: center `S`, 2 outer atoms `I` and `I` → bent, polar. CH4 → tetrahedral, nonpolar. N2: center `N`, 1 outer atom `N` → linear, nonpolar. It works for every shape from linear to octahedral, including NO3⁻, SF6 and XeF4. **Bond type**: type two elements to get the electronegativity difference and whether the bond is nonpolar covalent, polar covalent or ionic. |
| **FORMULA** | Ch 8 name → formula | **Ionic**: type the cation (`NA`, `FE`, `NH4`…). For metals with more than one charge, type the Roman numeral as a number (iron(III) = 3). Then type the anion (`O`, `CL`, `NO3`…). It adds parentheses for you: cobalt(II) nitrate → Co(NO3)2, aluminum sulfate → Al2(SO4)3, mercury(I) sulfide → Hg2S. **Acid**: type the anion. CN → HCN, NO2 → HNO2, SO4 → H2SO4. **Covalent**: each element and its prefix number. Trisulfur heptoxide = `S`, 3, `O`, 7 → S3O7. |
| **NAMER** | Ch 8 naming | Turns a formula into its name. Type the formula in two parts, in capitals: the first element or ion and its subscript, then the second element or ion and its subscript. PbO2 is `PB`, 1, then `O`, 2 → LEAD(IV) OXIDE. Co(NO3)2 is `CO`, 1, then `NO3`, 2 → COBALT(II) NITRATE. NH4Cl is `NH4`, 1, then `CL`, 1. HNO2 is `H`, 1, then `NO2`, 1 → NITROUS ACID. For a single element like O2, type `O`, 2, then `0` for the second part. It handles ionic compounds (with Roman numerals for transition metals, Sn and Pb), covalent compounds with prefixes, acids, and 50+ polyatomic ions: NH4, H3O, OH, NO3, NO2, CO3, HCO3, SO4, HSO4, SO3, HSO3, S2O3, PO4, HPO4, H2PO4, PO3, AsO4, CN, SCN, OCN, the ClO/BrO/IO families, C2H3O2, C2O4, MnO4, CrO4, Cr2O7, SiO3, BO3, O2 (peroxide) and N3. It also names NH3 as ammonia, CH4 as methane and H2O as water. It covers all 118 elements. |
| **MOLES** | Moles and molar mass | **Molar mass + % composition**: type each element and its total number of atoms, then 0 to finish. Ca(NO3)2 = `CA` 1, `N` 2, `O` 6 → 164.1 g/mol, with the % of each element. **Grams/moles/particles**: converts between grams, moles, particles (6.022×10²³) and liters of gas at STP. **Empirical formula**: type each element and its grams or percent. 40.0% C, 6.7% H, 53.3% O → CH2O. **Molecular formula**: from the empirical formula mass and the molar mass, it gives the number to multiply every subscript by. |
| **CHEMNOTE** | Every topic | Notes from the review sheet, one menu option per chapter. Press **ENTER** to go to the next page. |
| ZSF, ZSYM, ZFIND, ZTRIM, ZANION, ZFMT | (helpers) | Don't run these yourself. The other programs need them. |

## Rebuilding from source

The source for each program is a text file in `src/`. The notes are in `notes.txt`.

```bash
pip install tivars
python build.py
```

## Testing on a computer

`tools/tibasic.py` runs the TI-BASIC source with TI-84 number rules (14 digits, toString( in Normal Float mode, sub( and expr( errors). `python3 tools/test_snc.py` runs SNC on about 2,100 inputs and checks every answer. `python3 tools/test_all.py` runs 353 known-answer tests across every program, including bad inputs that must show an ERROR message. `python3 tools/lint.py` checks labels, menus, program calls and screen widths.

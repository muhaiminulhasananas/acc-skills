---
name: hsc-chemistry-numerical
description: "Verify any HSC Chemistry numerical calculation before it is delivered: formula, substitution, units, order of magnitude, and an independent cross-check. Use for every Ksp, pH, Kp/Kc, Faraday, titration, gas-law or mole calculation."
---

# HSC Chemistry — Numerical Verification

## Verification protocol (run before delivering any number)

1. Write the formula with symbols and the unit of the answer.
2. Convert: % → fraction, °C → K (+273), mL → L, g → mol.
3. Substitute with units attached; compute in stages, not in one jump.
4. **Unit check:** the final unit must match the formula's unit (Kp → atm; Kc → mol/L; Ksp → (mol/L)^(total ions); energy → kJ/mol).
5. **Sanity check:** order of magnitude (Ksp values are tiny, ~10⁻¹⁰–10⁻²⁰; pH is 0–14; α is 0–1; mole fractions add to 1; partial pressures add to total pressure).
6. **Cross-check:** recompute by a second route where possible (e.g. Kp from partial pressures vs from the α shortcut formula; pH from [H⁺] vs from Ka).
7. If the recomputation disagrees with the book, recheck arithmetic first, then test whether the book silently assumed a value (e.g. P = 2 atm). Report the discrepancy with the working — never silently change the number.

## Formula table

| Quantity | Formula | Notes |
|---|---|---|
| Solubility product | AB: Ksp = x²; AB₂: Ksp = 4x³; A₂B₃: Ksp = 108x⁵ | x = solubility in mol/L; convert g/L with molar mass first |
| pH | pH = −log[H⁺]; weak acid [H⁺] = √(Ka·C) | 1 pH unit = 10× [H⁺] |
| Buffer | most effective when pH ≈ pKa | Henderson–Hasselbalch: pH = pKa + log([salt]/[acid]) |
| Kp–Kc | Kp = Kc(RT)^Δn; R = 0.0821 | Kp = Kc exactly at T = 1/R = 12.18 K |
| Partial pressure | pᵢ = (nᵢ/n_total) × P_total | Σ pᵢ must equal P_total |
| Dissociation | AB ⇌ A + B: Kp = [α²/(1−α²)] × P | α as a fraction (55% → 0.55) |
| Faraday | W = MIt / nF; F = 96500 C | t in seconds, I in ampere |
| Dilution | M₁V₁ = M₂V₂; ppm = mg/L | check units match on both sides |
| Gas laws | PV = nRT; Graham: r₁/r₂ = √(M₂/M₁); RMS ∝ √(T/M) | lighter gas diffuses faster; RMS higher for lighter gas |
| Moles | n = m/M = V/22.4 (STP) = N/Nₐ | Nₐ = 6.023×10²³ |

## Worked checks (verified)

- **Ag₂CrO₄ Ksp:** M = 332 g/mol; s = 0.00012/332 = 3.61×10⁻⁷ mol/L; Ksp = 4s³ = 1.89×10⁻¹⁹.
- **AB ⇌ A + B, α = 0.55, P = 2 atm, T = 303 K:** p_AB = (0.45/1.55)×2 = 0.58 atm; p_A = p_B = (0.55/1.55)×2 = 0.71 atm; check 0.58+0.71+0.71 = 2.00 ✓; Kp = (0.71×0.71)/0.58 = 0.87 atm; Δn = 1; Kc = 0.87/(0.0821×303) = 0.035 mol/L.
- **pH 2 vs pH 4:** [H⁺] ratio = 10⁻²/10⁻⁴ = 100×.

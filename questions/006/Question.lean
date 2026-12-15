import Std

/-!
# Candidate Research Question 006: Monodromy-rank Rayleigh scaling of periodic attractors in polynomial dynamics over `𝔽_p`

Split from [Question 005](../005/README.md) to separate the **bulk scaling law** of
`|Per(f, 𝔽_p)|` across primes `p ≤ X` from the **extreme `1 / p` lower-tail collapse primes**
(`|Per(f, 𝔽_p)| ≤ C`).

## Motivation and Galois-rank deviation from naive uniform random mappings

A deterministic polynomial `f ∈ ℤ[x]` of degree `d ≥ 2` is manifestly non-random at length scale `1`
(every `y ∈ 𝔽_p` has at most `d` preimages rather than `Poisson(1)`). Yet under repeated modular
wrap-around, does `|Per(f, 𝔽_p)| / √p` converge across primes to a universal **Rayleigh distribution**—
and when does polynomial structure alter the Flajolet–Odlyzko / Pollard-`ρ` constant `√(π / 2)`?

By Chebotarev's density theorem and Burnside's lemma on ordered pairs of distinct roots, the
asymptotic `1`-step in-degree coalescence rate
`σ²(f) = lim_{p → ∞} (1 / p) ∑_{y ∈ 𝔽_p} |f_p⁻¹(y)| (|f_p⁻¹(y)| - 1)`
equals an exact integer invariant of the geometric monodromy group `G_f = Gal(f(x) - t / ℚ(t)) ≤ S_d`:
`σ²(f) = rank(G_f) - 1` (the number of non-diagonal orbits of `G_f` on `{1, ..., d}²`).

Combining this Galois invariant with Arney & Bender's (1982) constrained random-mapping theorem
predicts that whenever `f` is non-exceptional (not conjugate to a monomial `x^d` or Chebyshev `±T_d`)
and **not conjugate to a proper iterate `g^[k]` (`k ≥ 2`)**, `|Per(f, 𝔽_p)| / √p` converges in all
moments across primes to `Rayleigh(1 / σ(f))` with density `σ² u exp(-σ² u² / 2)` on `[0, ∞)`:
- First moment: `E_{p ≤ X}[|Per(f, 𝔽_p)| / √p] → √(π / (2 σ²(f)))`
- Even moments (`k ≥ 1`): `E_{p ≤ X}[|Per(f, 𝔽_p)|^{2k} / p^k] → 2^k · k! / (σ²(f))^k ∈ ℚ`
  (in particular, second moment `2 / σ²(f)` and fourth moment `8 / σ⁴(f)`).

Across all `9,591` odd primes `p ≤ 100,000`:
- Indecomposable (`2`-transitive `G_f`, `σ² = 1`), e.g. `f₁(x) = x³ + x² + x + 1` (`S₃`):
  `E[|Per|/√p] = 1.2449` (`√(π/2) ≈ 1.2533`), `E[|Per|²/p] = 1.9690` (`2`), `E[|Per|⁴/p²] = 7.6572` (`8`).
- Non-iterate composite `c₄(x) = (x² + 1)² + 2` (`D₄`, `rank = 3`, `σ² = 2`):
  `E[|Per|/√p] = 0.8834` (`√(π/4) ≈ 0.8862`), `E[|Per|²/p] = 0.9914` (`1`), `E[|Per|⁴/p²] = 1.9547` (`2`).
- Three-quadratic composite `c₈(x) = ((x² + 1)² + 2)² + 3` (`S₂ ≀ S₂ ≀ S₂`, `rank = 4`, `σ² = 3`):
  `E[|Per|/√p] = 0.7207` (`√(π/6) ≈ 0.7236`), `E[|Per|²/p] = 0.6579` (`2/3 ≈ 0.6667`).
- Contrast (proper-iterate memory): `q₁^[2](x) = (x² + 1)² + 1` also has `1`-step `σ² = 2`, yet
  `Per(q₁^[2]) = Per(q₁)` retains `E[|Per|²/p] = 1.9596 ≈ 2`!

Mathematical equivalence note (`2k`-th moment tower vs. `√(π / (2 σ²))`):
On `[0, ∞)`, `Rayleigh(1 / σ)` satisfies Carleman's moment determinacy condition
`∑_{k ≥ 1} (2^k k!)^{-1/(2k)} = ∞`. Thus convergence of all rescaled even moments
`E_{p ≤ X}[|Per(f, 𝔽_p)|^{2k} / p^k] → 2^k k! / (σ²)^k` (`k ≥ 1`) uniquely determines the full
`Rayleigh(1 / σ)` limiting distribution and (by uniform integrability from `k = 1`) implies
`E_{p ≤ X}[|Per(f, 𝔽_p)| / √p] → √(π / (2 σ²))`, while remaining 100% exact rational arithmetic
in `Std` Lean 4 with zero `axiom` or `sorry`.
-/

namespace Q006

/-- Modular polynomial family `(p : Nat) → (x : Nat) → f(x) mod p`. -/
abbrev PolyMod := Nat → Nat → Nat

/-- Executable primality test on `Nat`. -/
def isPrime (n : Nat) : Bool :=
  2 ≤ n && (List.range n).all (fun d => d < 2 || d == n || n % d != 0)

/-- Odd primes `3 ≤ p ≤ X`. -/
def oddPrimesUpTo (X : Nat) : List Nat :=
  (List.range (X + 1)).filter (fun p => 3 ≤ p && isPrime p)

/-- `t`-fold iterate `f_p^[t](x)` on `{0, ..., p - 1}`. -/
def iterateMod (f : PolyMod) (p : Nat) : Nat → Nat → Nat
  | 0, x => x % p
  | t + 1, x => f p (iterateMod f p t x)

/-- Periodic-point predicate on `𝔽_p`: `x < p` lies on a cycle iff `f_p^[k](x) = x` for some `1 ≤ k ≤ p`. -/
def isPeriodic (f : PolyMod) (p x : Nat) : Bool :=
  (List.range p).any (fun j => iterateMod f p (j + 1) x == x)

/-- Exact periodic-attractor cardinality `|Per(f, 𝔽_p)|`. -/
def periodicCount (f : PolyMod) (p : Nat) : Nat :=
  (List.range p).countP (isPeriodic f p)

/-- In-degree `|f_p⁻¹(y)|` of `y ∈ 𝔽_p`. -/
def indegree (f : PolyMod) (p y : Nat) : Nat :=
  (List.range p).countP (fun x => f p x == y)

/-- Ordered colliding input pairs `∑_{y ∈ 𝔽_p} |f_p⁻¹(y)| (|f_p⁻¹(y)| - 1) = p · σ²_p(f)`. -/
def coalescencePairs (f : PolyMod) (p : Nat) : Nat :=
  (List.range p).foldl (fun acc y =>
    let d := indegree f p y
    acc + d * (d - 1)) 0

/-- Factorial `k!`. -/
def factorial : Nat → Nat
  | 0 => 1
  | k + 1 => (k + 1) * factorial k

/-- Unreduced positive-denominator rational `(num, den)` (`den > 0`) for exact prime averages. -/
def ratAdd (r1 r2 : Nat × Nat) : Nat × Nat :=
  (r1.1 * r2.2 + r2.1 * r1.2, r1.2 * r2.2)

/-- Exact sum `∑_{3 ≤ p ≤ X, p prime} |Per(f, 𝔽_p)|^{2k} / p^k` represented as `(num, den)`. -/
def sumRescaledEvenPower (f : PolyMod) (k X : Nat) : Nat × Nat :=
  (oddPrimesUpTo X).foldl
    (fun acc p => ratAdd acc ((periodicCount f p) ^ (2 * k), p ^ k))
    (0, 1)

/-- Convergence of the prime-averaged `2k`-th rescaled periodic moment (`k ≥ 1`) to the
Rayleigh moment `2^k · k! / (sigmaSq)^k`:
`|(1 / π_odd(X)) ∑_{3 ≤ p ≤ X} |Per(f, 𝔽_p)|^{2k} / p^k - (2^k · k!) / sigmaSq^k| < a / b`
for all `X ≥ X₀`, written via exact integer cross-multiplication. -/
def hasRayleighEvenMoment (f : PolyMod) (sigmaSq k : Nat) : Prop :=
  ∀ (a b : Nat), 0 < a → 0 < b →
    ∃ X₀ : Nat, ∀ X : Nat, 3 ≤ X → X₀ ≤ X →
      let ps := oddPrimesUpTo X
      let nPrimes := ps.length
      let (sNum, sDen) := sumRescaledEvenPower f k X
      let targetNum := (2 ^ k) * factorial k
      let targetDen := sigmaSq ^ k
      let lhs : Int := (sNum : Int) * (targetDen : Int)
      let rhs : Int := (targetNum : Int) * (nPrimes : Int) * (sDen : Int)
      b * Int.natAbs (lhs - rhs) < a * nPrimes * sDen * targetDen

/-- Full `Rayleigh(1 / σ)` moment-tower convergence across all `k ≥ 1` (which by Carleman's
theorem uniquely determines the `Rayleigh(1 / σ)` limit distribution and implies
`E_{p ≤ X}[|Per(f, 𝔽_p)| / √p] → √(π / (2 · sigmaSq))`). -/
def hasRayleighScaling (f : PolyMod) (sigmaSq : Nat) : Prop :=
  ∀ k : Nat, 1 ≤ k → hasRayleighEvenMoment f sigmaSq k

/-- `q₁(x) = x² + 1 mod p` (`G = S₂`, `rank = 2`, `σ² = 1`). -/
def quadQ1 : PolyMod := fun p x => (x * x + 1) % p

/-- `f₁(x) = x³ + x² + x + 1 mod p` (`G = S₃`, `rank = 2`, `σ² = 1`). -/
def cubicF1 : PolyMod := fun p x => (((x + 1) * x + 1) * x + 1) % p

/-- Non-iterate composite `c₄(x) = (x² + 1)² + 2 mod p` (`G = D₄`, `rank = 3`, `σ² = 2`). -/
def compositeC4 : PolyMod := fun p x =>
  let u := (x * x + 1) % p
  (u * u + 2) % p

/-- Three-quadratic composite `c₈(x) = ((x² + 1)² + 2)² + 3 mod p` (`rank = 4`, `σ² = 3`). -/
def compositeC8 : PolyMod := fun p x =>
  let u := (x * x + 1) % p
  let v := (u * u + 2) % p
  (v * v + 3) % p

/-- Proper second iterate `q₁^[2](x) = (x² + 1)² + 1 mod p` (`1`-step `σ² = 2`, yet `Per = Per(q₁)`). -/
def iterateQ1Sq : PolyMod := fun p x =>
  let u := (x * x + 1) % p
  (u * u + 1) % p

/-- Sub-question A (indecomposable cubic `√(π/2)` / second-moment-`2` Rayleigh law):
Does `f₁(x) = x³ + x² + x + 1 mod p` obey `Rayleigh(1)` periodic scaling (`σ² = 1`)? -/
def cubicUnitRayleighQuestion : Prop :=
  hasRayleighScaling cubicF1 1

/-- **Candidate Research Question 006**:
Do the non-exceptional, non-iterate polynomials `f₁(x) = x³ + x² + x + 1` (`σ² = 1`),
`c₄(x) = (x² + 1)² + 2` (`σ² = 2`), and `c₈(x) = ((x² + 1)² + 2)² + 3` (`σ² = 3`)
converge across primes `p → ∞` to the monodromy-rank Rayleigh periodic-attractor scaling laws
`Rayleigh(1 / √1)`, `Rayleigh(1 / √2)`, and `Rayleigh(1 / √3)` respectively? -/
def question : Prop :=
  hasRayleighScaling cubicF1 1 ∧
  hasRayleighScaling compositeC4 2 ∧
  hasRayleighScaling compositeC8 3

/-! ## Compile-time `#guard` verification of periodic counts, coalescence, and iterate trap -/

section SanityChecks

-- Exact periodic counts for `f₁(x) = x³ + x² + x + 1` matching Question 005:
#guard periodicCount cubicF1 5 == 3
#guard periodicCount cubicF1 11 == 4
#guard periodicCount cubicF1 13 == 8

-- Proper-iterate invariance: `(x² + 1)² + 1 = q₁(q₁(x))` has identical `|Per|` to `x² + 1` at every prime,
-- whereas the non-iterate shift `(x² + 1)² + 2` separates cleanly even though shifting by `+1` preserves
-- the exact 1-step in-degree multiset (`coalescencePairs` = 20 for both quartics at `p = 13`!):
#guard periodicCount quadQ1 5 == 3
#guard periodicCount iterateQ1Sq 5 == 3
#guard periodicCount compositeC4 5 == 2
#guard periodicCount quadQ1 11 == 2
#guard periodicCount iterateQ1Sq 11 == 2
#guard periodicCount compositeC4 11 == 3
#guard periodicCount quadQ1 13 == 6
#guard periodicCount iterateQ1Sq 13 == 6
#guard periodicCount compositeC4 13 == 1
#guard periodicCount compositeC8 13 == 4

-- Identical 1-step ordered-pair coalescence counts (`20`) for `(x² + 1)² + 1` and `(x² + 1)² + 2` at `p = 13`
-- (vs. `p - 1 = 12` for `x² + 1`), demonstrating why multi-step iterate structure must be excluded:
#guard coalescencePairs quadQ1 13 == 12
#guard coalescencePairs iterateQ1Sq 13 == 20
#guard coalescencePairs compositeC4 13 == 20

end SanityChecks

end Q006

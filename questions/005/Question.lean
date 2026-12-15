import Std

/-!
# Candidate Research Question 005: Bounded-attractor collapse primes in polynomial dynamics over `𝔽_p`

Motivated by an autonomous `Qwen3-32B` discovery cycle (`Q#8` in the non-Boolean domains batch)
on the sparse non-monomial, non-Chebyshev polynomial
`f(x) = x³ + x² + x + 1 = (x + 1)(x² + 1) ∈ ℤ[x]` reduced modulo primes `p`, together with an
exhaustive functional-graph sweep across all `6,056` odd primes `p ≤ 60,000` and an exact two-stage
C++ verification (`collapse_scan.cpp`) across all `5,761,454` odd primes `p ≤ 100,000,000`.

Empirical & algebraic tension (extending the fixed-target total-collapse framework of Zhuk, 2026
and unicyclic quadratic functional-graph studies of Mans–Sha–Shparlinski–Sutantyo, 2019 to a cubic
with irreducible fixed-point polynomial `Φ₁(x) = f(x) - x = x³ + x² + 1`, `disc(Φ₁) = -31`):
- Across odd primes `p ≤ 60,000`, the mean rescaled periodic-set cardinality
  `|Per(f, 𝔽_p)| / √p ≈ 1.25250` matches Flajolet–Odlyzko's uniform random-mapping constant
  `√(π / 2) ≈ 1.25331` to three decimal places.
- Although `|Per(f, 𝔽_p)| = 1` is algebraically forbidden whenever `(-31 / p) = +1` (`1/2` of all
  primes) or when the unique moving fixed point `x_*(p)` has preimage discriminant
  `(-3 x_*² - 2 x_* - 3 / p) = -1` (another `1/4` of all primes, for `p > 3`), Cayley's `1 / p`
  spanning-tree heuristic combined with Mertens' divergent sum `∑_{p ≤ X} 1/p ~ log log X` predicts
  **infinitely many total-collapse primes** (`|Per(f, 𝔽_p)| = 1`, certified up to `10⁸` at
  `p = 3, 61, 1301, 5910607`, where `𝔽_{5910607}` drains into `x_* = 2367793` at tree depth `5439`).

**Question 005** formalizes both:
1. `infinitelyManyTotalCollapsePrimes : Prop` — Do infinitely many primes `p` collapse the entire
   finite field `𝔽_p` into a **single** periodic point (`|Per(f, 𝔽_p)| = 1`) under iteration of
   `f(x) = x³ + x² + x + 1 mod p`?
2. `question : Prop` (`infinitelyManyBoundedAttractorPrimes`) — Does there exist a uniform bound
   `C ≥ 1` such that `|Per(f, 𝔽_p)| ≤ C` holds for infinitely many primes `p` (as predicted by the
   divergent Mertens–random-mapping sum `∑_p C / p = ∞`), or does `|Per(f, 𝔽_p)| → ∞` as `p → ∞`?

No `axiom`, `sorry`, or unverified proof claim is introduced.
-/

namespace Q005

/-- Duplicate-free element count of a list using `eqFn`. -/
def distinctCount {α : Type} (eqFn : α → α → Bool) (xs : List α) : Nat :=
  (xs.foldl (fun acc x => if acc.any (fun y => eqFn x y) then acc else x :: acc) []).length

/-- Executable primality test on `Nat`. -/
def isPrime (n : Nat) : Bool :=
  2 ≤ n && (List.range n).all (fun d => d < 2 || d == n || n % d != 0)

/-- Primality predicate `p ≥ 2` prime. -/
def IsPrime (p : Nat) : Prop :=
  isPrime p = true

/-- Evaluation of `f(x) = x³ + x² + x + 1 = (x + 1)(x² + 1) mod p` on `{0, ..., p - 1}`. -/
def stepMod (p x : Nat) : Nat :=
  ((x + 1) * (x * x + 1)) % p

/-- `t`-fold iterate `f^{[t]}(x) mod p`. -/
def iterateMod (p : Nat) : Nat → Nat → Nat
  | 0, x => x % p
  | t + 1, x => stepMod p (iterateMod p t x)

/-- Exact periodic-point predicate on `𝔽_p`: `x < p` lies on a directed cycle of `f mod p`
iff `f^{[k]}(x) = x` for some `1 ≤ k ≤ p`. -/
def isPeriodic (p x : Nat) : Bool :=
  (List.range p).any (fun j => iterateMod p (j + 1) x == x)

/-- Cardinality `|Per(f, 𝔽_p)|` of the set of periodic points of `f(x) = x³ + x² + x + 1 mod p`.
(Equivalently, since every preperiodic tail in a `p`-element functional graph has length `< p`,
`|Per(f, 𝔽_p)|` equals the surviving image size `|Im(f^{[p]})|`). -/
def periodicCount (p : Nat) : Nat :=
  (List.range p).countP (isPeriodic p)

/-- Size of the `p`-th iterate image `|Im(f^{[p]})|` on `𝔽_p` (used to cross-verify `periodicCount`). -/
def asymptoticImageSize (p : Nat) : Nat :=
  distinctCount (· == ·) ((List.range p).map (iterateMod p p))

/-- Stronger single-attractor special case (`C = 1`): infinitely many primes `p` for which all `p`
elements of `𝔽_p` eventually collapse into a single fixed point (`|Per(f, 𝔽_p)| = 1`). -/
def infinitelyManyTotalCollapsePrimes : Prop :=
  ∀ N : Nat, ∃ p : Nat, N ≤ p ∧ IsPrime p ∧ periodicCount p = 1

/-- **Candidate Research Question 005**:
Does there exist a fixed bound `C ≥ 1` such that `|Per(f, 𝔽_p)| ≤ C` holds for infinitely many
primes `p` under `f(x) = x³ + x² + x + 1 mod p` (matching the divergent Mertens–random-mapping
prediction `∑_{p ≤ X} Pr(|Per| ≤ C) ~ C log log X → ∞`), or does `|Per(f, 𝔽_p)| → ∞` unconditionally? -/
def question : Prop :=
  ∃ C : Nat, 1 ≤ C ∧
    ∀ N : Nat, ∃ p : Nat, N ≤ p ∧ IsPrime p ∧ periodicCount p ≤ C

/-! ## Compile-time `#guard` verification against exact prime sweep data -/

section SanityChecks

-- Agreement between cycle-membership count and `p`-th iterate attractor image size:
#guard periodicCount 5 == 3
#guard asymptoticImageSize 5 == 3
#guard periodicCount 11 == 4
#guard asymptoticImageSize 11 == 4
#guard periodicCount 13 == 8
#guard asymptoticImageSize 13 == 8

-- Verified total-collapse primes `p = 3` and `p = 61` (`|Per(f, 𝔽_61)| = 1`, single fixed point!):
#guard isPrime 61 == true
#guard periodicCount 3 == 1
#guard periodicCount 61 == 1
#guard asymptoticImageSize 61 == 1

end SanityChecks

end Q005

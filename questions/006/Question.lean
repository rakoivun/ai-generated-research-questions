import Std

/-!
# Candidate Research Question 006: Degree-independent Rayleigh universality and rational periodic-attractor invariants across `ℤ[x]`

Split and generalized from [Question 005](../005/README.md) to formulate a **universal bulk scaling
question over all non-exceptional integer polynomials `f ∈ ℤ[x]`** (`deg f ≥ 2`), rather than
restricting to individual degree-`2` or degree-`3` examples.

## Two universal questions over `∀ f ∈ ℤ[x]`

Let `f(x) = ∑_{i=0}^d c_i x^i ∈ ℤ[x]` have degree `d ≥ 2`, and for each prime `p` let
`Per(f, 𝔽_p) = {x ∈ 𝔽_p : ∃ k ≥ 1, f_p^[k](x) = x}` be its periodic attractor modulo `p`.
Exclude the two classical zero-entropy / linear-growth families (`IsNonExceptional f`):
- **Schur permutation families** (bijective modulo infinitely many primes, where `|Per(f, 𝔽_p)| = p`), and
- **Dynamical power / Chebyshev–Dickson conjugates** (`f(x) = C · D_d(x + s, b) - s` over `ℚ` with
  `b = 0` or `C² b^{d-1} = 1`, whose dynamics lift to `z ↦ z^d` on multiplicative tori).

1. **Universal degree-independent law (`universalDegreeIndependentLaw : Prop`):**
   For **every** non-exceptional integer polynomial `f ∈ ℤ[x]` that is **indecomposable** over `ℚ[x]`
   (`f ≠ h ∘ g` with `deg g, deg h ≥ 2`) and has **trivial affine symmetry** (`Aut_{𝔽_p}(f) = {id}`
   for all sufficiently large primes `p`), does `|Per(f, 𝔽_p)| / √p` obey the **exact same** standard
   `Rayleigh(1)` moment law—**independent of the degree `d` and coefficients of `f`**:
   `lim_{X → ∞} (1 / π_odd(X)) ∑_{3 ≤ p ≤ X} |Per(f, 𝔽_p)|^{2k} / p^k = 2^k · k!` (`∀ k ≥ 1`)
   (implying `E_{p ≤ X}[|Per(f, 𝔽_p)|² / p] → 2` and `E_{p ≤ X}[|Per(f, 𝔽_p)| / √p] → √(π / 2)` by
   Carleman's moment determinacy condition)?

2. **Rational scaling invariant across all polynomials (`rationalAttractorInvariantLaw : Prop`):**
   For **every** non-exceptional integer polynomial `f ∈ ℤ[x]` (allowing arbitrary functional
   compositions, semiconjugacies, and dynamical symmetries), does the prime-averaged second moment
   `lim_{X → ∞} (1 / π_odd(X)) ∑_{3 ≤ p ≤ X} |Per(f, 𝔽_p)|² / p = κ(f)`
   exist and take an **exact positive rational value `κ(f) = u / v ∈ ℚ_{>0}`**?

Empirical spectrum across primes (verified in `experiments.py` / `results.json`):
- Asymmetric indecomposables of degrees `2, 3, 4, 5` (`x² + 1`, `x³ + x² + x + 1`, `x⁴ + x + 1`,
  `x⁵ + x² + 1`): all converge to `κ = 2`.
- Non-iterate composition chains (`(x² + 1)² + 2`, `((x² + 1)² + 2)² + 3`): `κ = 1`, `κ = 2/3`.
- Symmetric indecomposables (`x³ + 2x` with `ℤ/2ℤ` odd symmetry; `x⁴ + 2x` with `ℤ/3ℤ` symmetry on
  `p ≡ 1 mod 3`): `κ = 4`.
- Semiconjugate composite (`x⁶ + 2x²`, semiconjugate via `x²` to `w(w + 2)²`): `κ = 3/4`.
- Proper iterate (`(x² + 1)² + 1 = q(q(x))`): `κ = 2`.

No `axiom`, `sorry`, or proof claim is introduced.
-/

namespace Q006

/-! ## Integer and exact rational polynomial algebra (`ℤ[x]` and `ℚ[x]`) -/

/-- Integer polynomial `∑_{i=0}^k c_i x^i ∈ ℤ[x]` given by ascending coefficients `[c_0, c_1, ...]`. -/
abbrev IntPoly := List Int

/-- Exact rational scalar `num / den` (`den > 0`). -/
structure QScalar where
  num : Int
  den : Nat
  deriving Repr

def qZero : QScalar := ⟨0, 1⟩
def qOne : QScalar := ⟨1, 1⟩

def qEq (a b : QScalar) : Bool :=
  a.num * (b.den : Int) == b.num * (a.den : Int)

def qIsZero (a : QScalar) : Bool :=
  a.num == 0

def qNeg (a : QScalar) : QScalar :=
  ⟨-a.num, a.den⟩

def qAdd (a b : QScalar) : QScalar :=
  ⟨a.num * (b.den : Int) + b.num * (a.den : Int), a.den * b.den⟩

def qSub (a b : QScalar) : QScalar :=
  qAdd a (qNeg b)

def qMul (a b : QScalar) : QScalar :=
  ⟨a.num * b.num, a.den * b.den⟩

def qPow (a : QScalar) : Nat → QScalar
  | 0 => qOne
  | k + 1 => qMul a (qPow a k)

/-- Rational polynomial `∑_{i=0}^k a_i x^i ∈ ℚ[x]` in ascending coefficient order. -/
abbrev QPoly := List QScalar

def intPolyToQ (f : IntPoly) : QPoly :=
  f.map (fun c => ⟨c, 1⟩)

/-- Strip trailing zero coefficients to obtain canonical representation. -/
def trimQPoly : QPoly → QPoly
  | [] => []
  | c :: cs =>
    let rest := trimQPoly cs
    if rest.isEmpty && qIsZero c then [] else c :: rest

/-- Algebraic degree of a polynomial (`0` for constant/zero polynomials). -/
def degreeQ (f : QPoly) : Nat :=
  match trimQPoly f with
  | [] => 0
  | _ :: cs => cs.length

def degreeInt (f : IntPoly) : Nat :=
  degreeQ (intPolyToQ f)

def qPolyEq (f g : QPoly) : Bool :=
  let tf := trimQPoly f
  let tg := trimQPoly g
  tf.length == tg.length && (tf.zip tg).all (fun (a, b) => qEq a b)

def qPolyAdd : QPoly → QPoly → QPoly
  | [], g => g
  | f, [] => f
  | a :: fs, b :: gs => qAdd a b :: qPolyAdd fs gs

def qPolyScale (s : QScalar) (f : QPoly) : QPoly :=
  f.map (qMul s)

def qPolySub (f g : QPoly) : QPoly :=
  qPolyAdd f (g.map qNeg)

def qPolyMul : QPoly → QPoly → QPoly
  | [], _ => []
  | a :: fs, g => qPolyAdd (qPolyScale a g) (qZero :: qPolyMul fs g)

/-- Polynomial composition `(h ∘ g)(x) = h(g(x))` over `ℚ[x]`. -/
def qPolyComp : QPoly → QPoly → QPoly
  | [], _ => []
  | c :: hs, g => qPolyAdd [c] (qPolyMul g (qPolyComp hs g))

/-- Monic Dickson polynomial `D_d(x, b) ∈ ℚ[x]` (`D_0 = 2`, `D_1 = x`, `D_{n+2} = x D_{n+1} - b D_n`).
Covers both monomials (`D_d(x, 0) = x^d`) and Chebyshev maps (`D_d(x, 1)`). -/
def dicksonQ (b : QScalar) : Nat → QPoly
  | 0 => [⟨2, 1⟩]
  | 1 => [qZero, qOne]
  | n + 2 =>
    let prev1 := dicksonQ b (n + 1)
    let prev0 := dicksonQ b n
    qPolySub (qZero :: prev1) (qPolyScale b prev0)

/-! ## Modular dynamics, coalescence, and affine automorphisms over `𝔽_p` -/

/-- Executable primality test on `Nat`. -/
def isPrime (n : Nat) : Bool :=
  2 ≤ n && (List.range n).all (fun d => d < 2 || d == n || n % d != 0)

def IsPrime (p : Nat) : Prop :=
  isPrime p = true

/-- Odd primes `3 ≤ p ≤ X`. -/
def oddPrimesUpTo (X : Nat) : List Nat :=
  (List.range (X + 1)).filter (fun p => 3 ≤ p && isPrime p)

/-- Evaluate `f ∈ ℤ[x]` at `x` modulo `p > 0`, returning a canonical residue in `{0, ..., p - 1}`. -/
def evalIntPolyMod (f : IntPoly) (p x : Nat) : Nat :=
  if p == 0 then 0 else
    let ip : Int := (p : Int)
    let ix : Int := (x : Int)
    let val : Int := f.foldr (fun coeff acc => (acc * ix + coeff) % ip) 0
    Int.toNat ((val % ip + ip) % ip)

/-- `t`-fold iterate `f_p^[t](x)` on `{0, ..., p - 1}`. -/
def iterateMod (f : IntPoly) (p : Nat) : Nat → Nat → Nat
  | 0, x => x % p
  | t + 1, x => evalIntPolyMod f p (iterateMod f p t x)

/-- Periodic-point predicate on `𝔽_p`: `x < p` lies on a cycle iff `f_p^[k](x) = x` for some `1 ≤ k ≤ p`. -/
def isPeriodic (f : IntPoly) (p x : Nat) : Bool :=
  (List.range p).any (fun j => iterateMod f p (j + 1) x == x)

/-- Exact periodic-attractor cardinality `|Per(f, 𝔽_p)|`. -/
def periodicCount (f : IntPoly) (p : Nat) : Nat :=
  (List.range p).countP (isPeriodic f p)

/-- In-degree `|f_p⁻¹(y)|` of `y ∈ 𝔽_p`. -/
def indegree (f : IntPoly) (p y : Nat) : Nat :=
  (List.range p).countP (fun x => evalIntPolyMod f p x == y)

/-- Ordered colliding input pairs `∑_{y ∈ 𝔽_p} |f_p⁻¹(y)| (|f_p⁻¹(y)| - 1) = p · σ²_p(f)`. -/
def coalescencePairs (f : IntPoly) (p : Nat) : Nat :=
  (List.range p).foldl (fun acc y =>
    let d := indegree f p y
    acc + d * (d - 1)) 0

/-- Count `|Aut_{𝔽_p}(f)|` of invertible affine symmetries `L(x) = a x + b mod p` (`1 ≤ a < p`, `0 ≤ b < p`)
commuting with `f_p`: `L(f_p(x)) = f_p(L(x))` for all `x ∈ 𝔽_p`. -/
def automorphismCount (f : IntPoly) (p : Nat) : Nat :=
  let xs := List.range p
  ((List.range (p - 1)).map (· + 1)).foldl (fun acc a =>
    acc + (xs.countP (fun b =>
      xs.all (fun x =>
        let fx := evalIntPolyMod f p x
        let lfx := (a * fx + b) % p
        let lx := (a * x + b) % p
        lfx == evalIntPolyMod f p lx)))) 0

/-! ## Structural predicates on `f ∈ ℤ[x]` -/

/-- `f ∈ ℤ[x]` is conjugate to a dynamical monomial or Chebyshev–Dickson map
`f(x) = C · D_d(x + s, b) - s` with `b = 0` (monomial) or `C² b^{d-1} = 1` (Chebyshev–Dickson).
(Because `f ∈ ℚ[x]`, any `ℂ`-linear conjugacy `L⁻¹ ∘ (±D_d(·, a)) ∘ L` automatically forces the
leading factor `C`, center shift `s`, and Dickson parameter `b` to lie in `ℚ`). -/
def IsDynamicalDicksonConjugate (f : IntPoly) : Prop :=
  let d := degreeInt f
  2 ≤ d ∧
  ∃ (C s b : QScalar),
    0 < C.den ∧ 0 < s.den ∧ 0 < b.den ∧ ¬(qIsZero C = true) ∧
    (qIsZero b = true ∨ qEq (qMul (qPow C 2) (qPow b (d - 1))) qOne = true) ∧
    let shifted := qPolyComp (dicksonQ b d) [s, qOne]
    let model := qPolySub (qPolyScale C shifted) [s]
    qPolyEq (intPolyToQ f) model = true

/-- `f ∈ ℤ[x]` is non-exceptional: `deg f ≥ 2`, not a dynamical monomial/Chebyshev–Dickson conjugate,
and not a Schur permutation polynomial (i.e., `f mod p` is non-bijective for all large primes `p`). -/
def IsNonExceptional (f : IntPoly) : Prop :=
  2 ≤ degreeInt f ∧
  ¬IsDynamicalDicksonConjugate f ∧
  ∃ P₀ : Nat, ∀ p : Nat, P₀ ≤ p → IsPrime p → 0 < coalescencePairs f p

/-- `f ∈ ℤ[x]` is functionally indecomposable over `ℚ[x]` (no decomposition `f = h ∘ g` with `deg g, deg h ≥ 2`). -/
def IsIndecomposableQ (f : IntPoly) : Prop :=
  2 ≤ degreeInt f ∧
  ¬∃ (g h : QPoly),
    (g.all (fun c => 0 < c.den) = true) ∧
    (h.all (fun c => 0 < c.den) = true) ∧
    2 ≤ degreeQ g ∧ 2 ≤ degreeQ h ∧
    qPolyEq (intPolyToQ f) (qPolyComp h g) = true

/-- `f ∈ ℤ[x]` has trivial affine dynamical symmetry (`|Aut_{𝔽_p}(f)| = 1` for all large primes `p`,
which by Chebotarev's theorem also rules out non-trivial `ℚ̄`-linear symmetries). -/
def HasTrivialSymmetry (f : IntPoly) : Prop :=
  ∃ P₀ : Nat, ∀ p : Nat, P₀ ≤ p → IsPrime p → automorphismCount f p = 1

/-! ## Exact prime-averaged Rayleigh moment limits -/

def factorial : Nat → Nat
  | 0 => 1
  | k + 1 => (k + 1) * factorial k

def ratAdd (r1 r2 : Nat × Nat) : Nat × Nat :=
  (r1.1 * r2.2 + r2.1 * r1.2, r1.2 * r2.2)

/-- Exact sum `∑_{3 ≤ p ≤ X, p prime} |Per(f, 𝔽_p)|^{2k} / p^k` as an unreduced fraction `(num, den)`. -/
def sumRescaledEvenPower (f : IntPoly) (k X : Nat) : Nat × Nat :=
  (oddPrimesUpTo X).foldl
    (fun acc p => ratAdd acc ((periodicCount f p) ^ (2 * k), p ^ k))
    (0, 1)

/-- Convergence of `(1 / π_odd(X)) ∑_{3 ≤ p ≤ X} |Per(f, 𝔽_p)|^{2k} / p^k` to the rational value `u / v`. -/
def PrimeAvgMomentConvergesTo (f : IntPoly) (k u v : Nat) : Prop :=
  ∀ (a b : Nat), 0 < a → 0 < b →
    ∃ X₀ : Nat, ∀ X : Nat, 3 ≤ X → X₀ ≤ X →
      let nPrimes := (oddPrimesUpTo X).length
      let (sNum, sDen) := sumRescaledEvenPower f k X
      let lhs : Int := (sNum : Int) * (v : Int)
      let rhs : Int := (u : Int) * (nPrimes : Int) * (sDen : Int)
      b * Int.natAbs (lhs - rhs) < a * nPrimes * sDen * v

/-- **Universal Question 006A (Degree-independent `Rayleigh(1)` universality across `ℤ[x]`):**
Does **every** non-exceptional, indecomposable, symmetry-free polynomial `f ∈ ℤ[x]` obey the
standard `Rayleigh(1)` periodic-attractor moment tower `2^k · k!` (`κ(f) = 2`, mean `√(π / 2)`),
independently of its degree `d ≥ 2` and coefficients? -/
def universalDegreeIndependentLaw : Prop :=
  ∀ f : IntPoly,
    IsNonExceptional f → IsIndecomposableQ f → HasTrivialSymmetry f →
      ∀ k : Nat, 1 ≤ k → PrimeAvgMomentConvergesTo f k ((2 ^ k) * factorial k) 1

/-- **Universal Question 006B (Rational periodic-attractor scaling invariant across `ℤ[x]`):**
For **every** non-exceptional integer polynomial `f ∈ ℤ[x]` (allowing arbitrary composition chains,
semiconjugacies, and dynamical symmetries), does the prime-averaged rescaled second moment
`lim_{X → ∞} (1 / π_odd(X)) ∑_{3 ≤ p ≤ X} |Per(f, 𝔽_p)|² / p`
exist and equal a positive rational number `κ(f) = u / v ∈ ℚ_{>0}`? -/
def rationalAttractorInvariantLaw : Prop :=
  ∀ f : IntPoly,
    IsNonExceptional f →
      ∃ (u v : Nat), 0 < u ∧ 0 < v ∧ PrimeAvgMomentConvergesTo f 1 u v

/-- **Candidate Research Question 006**:
Combined degree-independent Rayleigh universality and rational periodic-attractor invariant question
over all non-exceptional integer polynomials `f ∈ ℤ[x]`. -/
def question : Prop :=
  universalDegreeIndependentLaw ∧ rationalAttractorInvariantLaw

/-! ## Compile-time `#guard` checks on concrete representatives in `ℤ[x]` -/

section SanityChecks

/-- `q₁(x) = x² + 1` (`κ = 2`). -/
def polyQ1 : IntPoly := [1, 0, 1]
/-- `f₁(x) = x³ + x² + x + 1` (`κ = 2`). -/
def polyF1 : IntPoly := [1, 1, 1, 1]
/-- `c₄(x) = (x² + 1)² + 2 = x⁴ + 2x² + 3` (`2`-chain, `κ = 1`). -/
def polyC4 : IntPoly := [3, 0, 2, 0, 1]
/-- `q₁^[2](x) = (x² + 1)² + 1 = x⁴ + 2x² + 2` (proper iterate, `κ = 2`). -/
def polyIter4 : IntPoly := [2, 0, 2, 0, 1]
/-- `s₃(x) = x³ + 2x` (`ℤ/2ℤ`-symmetric odd cubic, `|Aut| = 2`, `κ = 4`). -/
def polyOddCubic : IntPoly := [0, 2, 0, 1]
/-- `s₄(x) = x⁴ + 2x` (`ℤ/3ℤ`-symmetric quartic: `|Aut| = 3` on `p ≡ 1 mod 3`, `1` on `p ≡ 2 mod 3`, `κ = 4`). -/
def polyZ3Quartic : IntPoly := [0, 2, 0, 0, 1]

-- Degree & polynomial composition sanity checks:
#guard degreeInt polyF1 == 3
#guard degreeInt polyC4 == 4
#guard qPolyEq (intPolyToQ polyIter4) (qPolyComp (intPolyToQ polyQ1) (intPolyToQ polyQ1)) == true
#guard qPolyEq (intPolyToQ polyC4) (qPolyComp [⟨2, 1⟩, qZero, qOne] (intPolyToQ polyQ1)) == true

-- Periodic counts matching `experiments.py` / `results.json`:
#guard periodicCount polyF1 5 == 3
#guard periodicCount polyF1 11 == 4
#guard periodicCount polyF1 13 == 8
#guard periodicCount polyQ1 13 == 6
#guard periodicCount polyIter4 13 == 6
#guard periodicCount polyC4 13 == 1

-- Affine dynamical symmetry counts `|Aut_{𝔽_p}(f)|`:
#guard automorphismCount polyF1 7 == 1
#guard automorphismCount polyOddCubic 7 == 2
#guard automorphismCount polyZ3Quartic 7 == 3   -- `7 ≡ 1 (mod 3)`: `x ↦ ω x` symmetries active!
#guard automorphismCount polyZ3Quartic 11 == 1  -- `11 ≡ 2 (mod 3)`: trivial symmetry!

end SanityChecks

end Q006

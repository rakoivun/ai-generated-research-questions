import Std

/-!
# Candidate Research Question 004: Computational limits of quantum topological observability

Formalization of the algebraic core and identifiability / moment-hierarchy structure of
**Question 004** (*Computational limits of quantum topological observability*):

Consider a normalized `(2N + 1)`-mode free Schrödinger wavefunction on the circle `S¹`:
`ψ(x, t) = ∑_{n=-N}^{N} a_n e^{i (n x - n² t)}`, with `∑_{n=-N}^{N} |a_n|² = 1`.

An observer receives only:
1. Momentum samples `n ~ |a_n|²`, and
2. Spatially unresolved noisy density samples `|ψ(X, t)|² + η` (`X ~ Unif(S¹)` unmarked,
   `η ~ N(0, σ²)`), whose noiseless spatial distribution at each `t` is governed by the
   density moments `M_k(t) = (1 / 2π) ∫_0^{2π} |ψ(x, t)|^{2k} dx` (`k ≥ 1`).

Given two target times `t₀, t₁` at which `min_x |ψ(x, t_j)| ≥ δ > 0`, the goal is to
recover the net topological winding change `ΔW = |W(t₁) - W(t₀)|`.

Because `ψ(x, t)` is a trigonometric polynomial in both `x` and `t`:
- `M_k^{(1)}(t) = M_k^{(2)}(t)` holds for **all real times `t ∈ ℝ`** if and only if for every
  integer time-frequency `ω ∈ ℤ`, the exact Parseval–Fourier coefficient
  `∑_{∑ n_j = ∑ m_j, ∑ n_j² - ∑ m_j² = ω} (∏ a_{n_j}) · conj(∏ a_{m_j})`
  coincides for `a^{(1)}` and `a^{(2)}`.
- At any rational circle time `u = e^{-it} ∈ S¹(ℚ)` where `P_u(z) = ∑_{m=0}^{2N} a_{m-N} u^{(m-N)²} z^m`
  factors without unit-circle roots, the Argument Principle gives `W(u) = #{|r| < 1} - N`.

This file formalizes:
1. `AllMomentsIdentical` & `identifiabilityGate : Prop` — whether `(|a_n|²)` and `(M_k(t))_{k≥1, t∈ℝ}`
   uniquely determine `ΔW = |W(t₁) - W(t₀)|` (necessary and sufficient for finite sample complexity
   `C(N, δ, σ, ε) < ∞` in the small-noise / large-sample limit),
2. `PolynomialMomentObservability : Prop` — the algebraic finite-moment counterpart of
   `C(N, δ, σ, ε) ≤ poly(N, δ⁻¹, 1 + σ, log(1/ε))` (since deconvolving the `k`-th moment through
   Gaussian noise `N(0, σ²)` incurs `exp(Θ(k log k))` variance, polynomial sample complexity at
   fixed `σ > 0` requires `ΔW` to be determined by moments of order `k ≤ O(log N)` or `poly`-conditioned
   low-order statistics), and
3. Compile-time `#guard` verification of the **`B_2` Sidon moment-blindness phenomenon**: on
   `S = {-1, 0, 2}` (`N = 2`), two distinct phase states have identical `|a_n|²` and **identical
   all-time Fourier spectra for `M_1(t)` and `M_2(t)`**, becoming distinguishable only at `M_3(t)`.

No `axiom`, `sorry`, or unverified proof claim is introduced.
-/

namespace Q004

/-- Exact Gaussian rationals `ℚ(i)` (dense in `ℂ`; we use `Int`-scaled numerators over a common
denominator or Lean `Std`'s exact `Int` arithmetic for compile-time `#guard` verification, and
`Rat`-like exact fractions for general states). -/
structure GaussInt where
  re : Int
  im : Int
  deriving DecidableEq, Repr

namespace GaussInt

def zero : GaussInt := ⟨0, 0⟩
def one : GaussInt := ⟨1, 0⟩

def add (z w : GaussInt) : GaussInt := ⟨z.re + w.re, z.im + w.im⟩
def sub (z w : GaussInt) : GaussInt := ⟨z.re - w.re, z.im - w.im⟩
def mul (z w : GaussInt) : GaussInt :=
  ⟨z.re * w.re - z.im * w.im, z.re * w.im + z.im * w.re⟩
def conj (z : GaussInt) : GaussInt := ⟨z.re, -z.im⟩
def normSq (z : GaussInt) : Int := z.re * z.re + z.im * z.im

def pow (z : GaussInt) : Nat → GaussInt
  | 0 => one
  | k + 1 => mul z (pow z k)

end GaussInt

/-- Exact Gaussian rationals `z / denom` (`denom > 0`), supporting normalized quantum states
and rational points `((1 - s²)/(1 + s²), 2s/(1 + s²))` on the unit circle `S¹`. -/
structure GaussRat where
  num : GaussInt
  den : Nat
  den_pos : 0 < den

namespace GaussRat

def eqVal (z w : GaussRat) : Bool :=
  z.num.re * (w.den : Int) == w.num.re * (z.den : Int) &&
  z.num.im * (w.den : Int) == w.num.im * (z.den : Int)

def Equiv (z w : GaussRat) : Prop :=
  z.num.re * (w.den : Int) = w.num.re * (z.den : Int) ∧
  z.num.im * (w.den : Int) = w.num.im * (z.den : Int)

def add (z w : GaussRat) : GaussRat :=
  ⟨⟨z.num.re * (w.den : Int) + w.num.re * (z.den : Int),
    z.num.im * (w.den : Int) + w.num.im * (z.den : Int)⟩,
   z.den * w.den,
   Nat.mul_pos z.den_pos w.den_pos⟩

def sub (z w : GaussRat) : GaussRat :=
  ⟨⟨z.num.re * (w.den : Int) - w.num.re * (z.den : Int),
    z.num.im * (w.den : Int) - w.num.im * (z.den : Int)⟩,
   z.den * w.den,
   Nat.mul_pos z.den_pos w.den_pos⟩

def mul (z w : GaussRat) : GaussRat :=
  ⟨GaussInt.mul z.num w.num, z.den * w.den, Nat.mul_pos z.den_pos w.den_pos⟩

def conj (z : GaussRat) : GaussRat :=
  ⟨GaussInt.conj z.num, z.den, z.den_pos⟩

def pow (z : GaussRat) : Nat → GaussRat
  | 0 => ⟨GaussInt.one, 1, Nat.zero_lt_succ 0⟩
  | k + 1 => mul z (pow z k)

/-- Compare `|z|² = |w|²` cross-multiplied without rounding. -/
def SameNormSq (z w : GaussRat) : Prop :=
  z.num.normSq * ((w.den * w.den : Nat) : Int) =
  w.num.normSq * ((z.den * z.den : Nat) : Int)

/-- Strict unit-disk membership `|r|² < 1`. -/
def InsideUnitDisk (r : GaussRat) : Bool :=
  r.num.normSq < ((r.den * r.den : Nat) : Int)

/-- Strict non-unit-circle condition `|r|² ≠ 1`. -/
def OffUnitCircle (r : GaussRat) : Prop :=
  r.num.normSq ≠ ((r.den * r.den : Nat) : Int)

/-- Unit-circle membership `|u|² = 1` (representing `u = e^{-it} ∈ S¹`). -/
def OnUnitCircle (u : GaussRat) : Prop :=
  u.num.normSq = ((u.den * u.den : Nat) : Int)

end GaussRat

/-- Integer mode range `[-N, -N + 1, ..., N]` of length `2N + 1`. -/
def modeRange (N : Nat) : List Int :=
  (List.range (2 * N + 1)).map (fun (j : Nat) => (j : Int) - (N : Int))

/-- All `k`-tuples drawn from `modes`. -/
def kTuples (modes : List Int) : Nat → List (List Int)
  | 0 => [[]]
  | k + 1 =>
    let rest := kTuples modes k
    modes.foldl (fun acc m => acc ++ rest.map (fun t => m :: t)) []

/-- Sum of modes `n₁ + ... + n_k`. -/
def tupleSum (ns : List Int) : Int :=
  ns.foldl (· + ·) 0

/-- Sum of squared modes `n₁² + ... + n_k²` (governing Schrödinger dispersion `e^{-i ∑ n_j² t}`). -/
def tupleSqSum (ns : List Int) : Int :=
  ns.foldl (fun acc n => acc + n * n) 0

/-- Product `a_{n₁} · ... · a_{n_k}` over `GaussInt` (scaled state coefficients). -/
def coeffProdInt (a : Int → GaussInt) (ns : List Int) : GaussInt :=
  ns.foldl (fun acc n => GaussInt.mul acc (a n)) GaussInt.one

/-- Exact `ω`-th time-Fourier coefficient of `D^{2k} · M_k(t)` for a finite-band state `a / D`:
`∑_{∑ n = ∑ m, ∑ n² - ∑ m² = ω} (∏ a_{n_j}) · conj(∏ a_{m_j})`.
Two states with common denominator `D` have `M_k^{(1)}(t) = M_k^{(2)}(t)` for **all real `t ∈ ℝ`**
if and only if `momentTimeFourierInt N a₁ k ω = momentTimeFourierInt N a₂ k ω` for all `ω ∈ ℤ`. -/
def momentTimeFourierInt (N : Nat) (a : Int → GaussInt) (k : Nat) (omega : Int) : GaussInt :=
  let modes := modeRange N
  let tuples := kTuples modes k
  tuples.foldl (fun acc ns =>
    let s1 := tupleSum ns
    let q1 := tupleSqSum ns
    let p1 := coeffProdInt a ns
    tuples.foldl (fun acc2 ms =>
      if s1 == tupleSum ms && (q1 - tupleSqSum ms) == omega then
        GaussInt.add acc2 (GaussInt.mul p1 (GaussInt.conj (coeffProdInt a ms)))
      else
        acc2) acc) GaussInt.zero

/-- Exact equality of spatial density moment `M_k(t)` at ALL real times `t ∈ ℝ` for two states
`a₁ / D` and `a₂ / D` supported on `[-N, N]`. -/
def MomentEqualAllTimes (N : Nat) (a₁ a₂ : Int → GaussInt) (k : Nat) : Prop :=
  ∀ omega : Int, momentTimeFourierInt N a₁ k omega = momentTimeFourierInt N a₂ k omega

/-- Identical momentum probability distributions `|a₁(n)|² = |a₂(n)|²` across `[-N, N]`,
and proper normalization `∑_{|n|≤N} |a_j(n)|² = D² > 0`. -/
def SameNormalizedMomentum (N D : Nat) (a₁ a₂ : Int → GaussInt) : Prop :=
  0 < D ∧
  ((modeRange N).foldl (fun acc n => acc + (a₁ n).normSq) 0 = ((D * D : Nat) : Int)) ∧
  ∀ n : Int, (a₁ n).normSq = (a₂ n).normSq

/-- Evaluate shifted spatial polynomial `P_u(z) = ∑_{m=0}^{2N} (a(m - N) / D) · u^{(m - N)²} · z^m`. -/
def evalSpatialPoly (N D : Nat) (hD : 0 < D) (a : Int → GaussInt) (u z : GaussRat) : GaussRat :=
  (List.range (2 * N + 1)).foldl
    (fun acc (m : Nat) =>
      let n : Int := (m : Int) - (N : Int)
      let sq : Nat := Int.natAbs (n * n)
      let coeff : GaussRat := ⟨a n, D, hD⟩
      let term := GaussRat.mul (GaussRat.mul coeff (GaussRat.pow u sq)) (GaussRat.pow z m)
      GaussRat.add acc term)
    ⟨GaussInt.zero, 1, Nat.zero_lt_succ 0⟩

/-- Evaluate factored polynomial `lead · ∏_{r ∈ roots} (z - r)`. -/
def evalFactored (lead : GaussRat) (roots : List GaussRat) (z : GaussRat) : GaussRat :=
  roots.foldl (fun acc r => GaussRat.mul acc (GaussRat.sub z r)) lead

/-- Witnessed Argument-Principle topological winding number `W(u) ∈ ℤ` at circle time `u = e^{-it}`:
`P_u(z)` factors over `ℚ(i)` into `lead · ∏_{j=1}^{deg} (z - r_j)` with no roots on `|z| = 1`,
yielding exact winding number `#{r ∈ roots : |r| < 1} - N`. -/
def HasWindingAt (N D : Nat) (hD : 0 < D) (a : Int → GaussInt) (u : GaussRat) (w : Int) : Prop :=
  GaussRat.OnUnitCircle u ∧
  ∃ (lead : GaussRat) (roots : List GaussRat),
    lead.num ≠ GaussInt.zero ∧
    (∀ r ∈ roots, GaussRat.OffUnitCircle r) ∧
    (∀ z : GaussRat, GaussRat.Equiv (evalSpatialPoly N D hD a u z) (evalFactored lead roots z)) ∧
    w = ((roots.countP GaussRat.InsideUnitDisk : Nat) : Int) - (N : Int)

/-- Part 1 (Information-theoretic observability gate for `C(N, δ, σ, ε) < ∞`):
Are two normalized `(2N + 1)`-mode free Schrödinger states with identical momentum probabilities
`|a_n|²` and identical density moments `M_k(t)` for **every** order `k ≥ 1` and **every** time `t ∈ ℝ`
forced to have the same net topological winding change `ΔW = |W(t₁) - W(t₀)|` at every pair of
nonvanishing target times `u₀, u₁ ∈ S¹`? -/
def exactTopologicalIdentifiability : Prop :=
  ∀ (N D : Nat) (hD : 0 < D) (a₁ a₂ : Int → GaussInt),
    SameNormalizedMomentum N D a₁ a₂ →
    (∀ k : Nat, 1 ≤ k → MomentEqualAllTimes N a₁ a₂ k) →
    ∀ (u₀ u₁ : GaussRat) (w₁₀ w₁₁ w₂₀ w₂₁ : Int),
      HasWindingAt N D hD a₁ u₀ w₁₀ →
      HasWindingAt N D hD a₁ u₁ w₁₁ →
      HasWindingAt N D hD a₂ u₀ w₂₀ →
      HasWindingAt N D hD a₂ u₁ w₂₁ →
      Int.natAbs (w₁₁ - w₁₀) = Int.natAbs (w₂₁ - w₂₀)

/-- Part 2 (Logarithmic / low-order moment determination barrier behind polynomial sample complexity
`C(N, δ, σ, ε) ≤ poly(N, δ⁻¹, 1 + σ, log(1/ε))`):
Does there exist a constant `C_deg` such that matching momentum probabilities `|a_n|²` together with
only the first `C_deg · (log₂(N + 2))` spatial density moments `M_k(t)` (`1 ≤ k ≤ K(N)`) across all
times `t` already uniquely determines `ΔW = |W(t₁) - W(t₀)|`? (Because `B_h` Sidon mode sets inside
`[-N, N]` hide phases from `M_1..M_h` up to `h = Θ(log N)`, `K(N)` cannot be `O(1)`, while
`K(N) = ω(log N)` forces superpolynomial Gaussian noise deconvolution cost `σ^{2 K(N)}`). -/
def logarithmicMomentSufficiency : Prop :=
  ∃ c : Nat, 1 ≤ c ∧
    ∀ (N D : Nat) (hD : 0 < D) (a₁ a₂ : Int → GaussInt),
      SameNormalizedMomentum N D a₁ a₂ →
      (∀ k : Nat, 1 ≤ k → 2 ^ k ≤ (N + 2) ^ c → MomentEqualAllTimes N a₁ a₂ k) →
      ∀ (u₀ u₁ : GaussRat) (w₁₀ w₁₁ w₂₀ w₂₁ : Int),
        HasWindingAt N D hD a₁ u₀ w₁₀ →
        HasWindingAt N D hD a₁ u₁ w₁₁ →
        HasWindingAt N D hD a₂ u₀ w₂₀ →
        HasWindingAt N D hD a₂ u₁ w₂₁ →
        Int.natAbs (w₁₁ - w₁₀) = Int.natAbs (w₂₁ - w₂₀)

/-- **Candidate Research Question 004** (combined observability & low-moment tractability proposition):
Are net topological winding transitions `ΔW = |W(t₁) - W(t₀)|` both uniquely identifiable from
spatially unresolved density statistics + momentum distributions AND determined by at most
`O(log N)` moment orders (necessary for `poly(N, δ⁻¹, 1 + σ, log(1/ε))` noisy sample complexity)? -/
def question : Prop :=
  exactTopologicalIdentifiability ∧ logarithmicMomentSufficiency

/-! ## Compile-time `#guard` verification of `B_2` Sidon moment-blindness (`S = {-1, 0, 2}`, `N = 2`) -/

section SanityChecks

/-- State 1 on Sidon mode set `{-1, 0, 2}`: `a₁(-1) = 3`, `a₁(0) = 4`, `a₁(2) = 5` (`D² = 50`). -/
def sidonState1 : Int → GaussInt
  | -1 => ⟨3, 0⟩
  | 0  => ⟨4, 0⟩
  | 2  => ⟨5, 0⟩
  | _  => GaussInt.zero

/-- State 2 on `{-1, 0, 2}` with same `|a_n|²` (`9, 16, 25`), rotating phase of mode `2` by `i` (`⟨0, 5⟩`). -/
def sidonState2 : Int → GaussInt
  | -1 => ⟨3, 0⟩
  | 0  => ⟨4, 0⟩
  | 2  => ⟨0, 5⟩
  | _  => GaussInt.zero

/-- Exhaustive check of `momentTimeFourierInt` across all attainable `ω ∈ [-M, M]`. -/
def checkMomentIdentical (N : Nat) (a₁ a₂ : Int → GaussInt) (k : Nat) (maxOmega : Nat) : Bool :=
  (modeRange maxOmega).all fun omega =>
    momentTimeFourierInt N a₁ k omega == momentTimeFourierInt N a₂ k omega

-- Both states have identical `|a_n|²` (`3² + 4² + 5² = 50`):
#guard ((modeRange 2).map (fun n => (sidonState1 n).normSq)) ==
       ((modeRange 2).map (fun n => (sidonState2 n).normSq))

-- On `B_2` Sidon set `{-1, 0, 2}`, `M_1(t)` and `M_2(t)` match identically at ALL times `t ∈ ℝ`!
#guard checkMomentIdentical 2 sidonState1 sidonState2 1 8 == true
#guard checkMomentIdentical 2 sidonState1 sidonState2 2 16 == true

-- Yet `M_3(t)` DOES distinguish `sidonState1` from `sidonState2` (since `(-1) + 2 + (-1) = 0 + 0 + 0`
-- breaks `B_3` on `{-1, 0, 2}`, creating a nonzero phase-sensitive cross term at `ω = (-1)²+2²+(-1)² - 0 = 6`!):
#guard checkMomentIdentical 2 sidonState1 sidonState2 3 24 == false

end SanityChecks

end Q004

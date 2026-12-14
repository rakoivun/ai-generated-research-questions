import Std

/-!
# Candidate Research Question 002: A scaling limit for the image decay of a cyclic Boolean map

Formalization of Question 002 (`S_n(⌊τ / ε_n⌋) → 1 / (1 + τ)` as even `n → ∞` for the iterated
cyclic map `F_n(x)_i = x_i ⊕ (x_{i+1} ∧ x_{i+2})`), adapted from the specification package
to compile standalone in Lean 4.12 (`Std`) without external axioms or `sorry`.

Mathematical equivalence note (`ℚ` vs `ℝ`):
Because `t ↦ S_n(t) = |Im(F_n^t)| / 2^n` is monotone non-increasing in `t`, `x ↦ ⌊x⌋` is
monotone non-decreasing, and `τ ↦ 1 / (1 + τ)` is continuous on `[0, ∞)`, pointwise
convergence `S_n(⌊τ / ε_n⌋) → 1 / (1 + τ)` for all rational `τ = p / q ≥ 0` is logically
equivalent (`↔`) to pointwise convergence for all real `τ ≥ 0`. Expressing `τ = p / q` and
`ε = a / b` via exact cross-multiplied integer inequalities makes every finite helper fully
computable and compiler-verifiable via `#guard` against `recheck_4_to_28.csv`.
-/

namespace Q002

/-- Elements of `GF(2)^n`, represented as `n`-bit Boolean vectors. -/
abbrev Vec (n : Nat) := Fin n → Bool

/-- Ordered list `[0, 1, ..., n - 1]` of all indices in `Fin n`. -/
def finRange : (n : Nat) → List (Fin n)
  | 0 => []
  | n + 1 => ⟨0, Nat.zero_lt_succ n⟩ :: (finRange n).map Fin.succ

/-- Boolean vector equality over `Fin n`. -/
def vecEq {n : Nat} (x y : Vec n) : Bool :=
  (finRange n).all (fun i => x i == y i)

/-- Exhaustive duplicate-free enumeration of all `2^n` vectors in `Vec n`. -/
def allVecs : (n : Nat) → List (Vec n)
  | 0 => [fun i => Fin.elim0 i]
  | n + 1 =>
    let tails := allVecs n
    (tails.map (fun t => Fin.cases false (fun i => t i))) ++
    (tails.map (fun t => Fin.cases true (fun i => t i)))

/-- Cyclic coordinate shift `(i + d) mod n`. -/
def advance {n : Nat} (i : Fin n) (d : Nat) : Fin n :=
  ⟨(i.val + d) % n, Nat.mod_lt _ (Nat.zero_lt_of_lt i.isLt)⟩

/-- One synchronous update step: `(F_n(x))_i = x_i ⊕ (x_{i+1} ∧ x_{i+2})`. -/
def step (n : Nat) (x : Vec n) : Vec n :=
  fun i => xor (x i) (x (advance i 1) && x (advance i 2))

/-- `t`-fold iterate `F_n^t` of `step n`. -/
def iterateStep (n : Nat) : Nat → Vec n → Vec n
  | 0, x => x
  | t + 1, x => step n (iterateStep n t x)

/-- Exact cardinality `|Im(F_n^t)|` of the image after `t` updates. -/
def imageSize (n t : Nat) : Nat :=
  let f := iterateStep n t
  (allVecs n).countP (fun y => (allVecs n).any (fun x => vecEq (f x) y))

/-- Number of states missing after one update: `M_n = 2^n - |Im(F_n)| = 2^n · ε_n`. -/
def initialMissing (n : Nat) : Nat :=
  2 ^ n - imageSize n 1

/-- Rescaled discrete time `⌊τ / ε_n⌋` for rational `τ = p / q` (`q > 0`), using
`ε_n = initialMissing n / 2^n`, so `⌊(p / q) / (M_n / 2^n)⌋ = (p * 2^n) / (q * M_n)`. -/
def scaledTime (n p q : Nat) : Nat :=
  (p * (2 ^ n)) / (q * initialMissing n)

/-- Even natural numbers (`n = 2 * m`). -/
def Even (n : Nat) : Prop :=
  ∃ m : Nat, n = 2 * m

/-- Positivity of initial loss `ε_n > 0` (i.e. `0 < 2^n - |Im(F_n)|`) for all even `n ≥ 4`. -/
def lossPositive : Prop :=
  ∀ n : Nat, Even n → 4 ≤ n → 0 < initialMissing n

/-- Pointwise convergence `S_n(⌊τ / ε_n⌋) → 1 / (1 + τ)` as even `n → ∞`:
For every rational `τ = p / q ≥ 0` (`q > 0`) and tolerance `ε = a / b > 0` (`a, b > 0`),
there exists `N` such that for all even `n ≥ max(4, N)`,
`| imageSize n t / 2^n - q / (q + p) | < a / b`,
written cleanly over `Int` via exact cross-multiplication
`b * | imageSize n t * (q + p) - 2^n * q | < a * 2^n * (q + p)`. -/
def pointwiseScaling : Prop :=
  ∀ (p q : Nat), 0 < q →
    ∀ (a b : Nat), 0 < a → 0 < b →
      ∃ N : Nat, ∀ n : Nat, Even n → 4 ≤ n → N ≤ n →
        let t := scaledTime n p q
        let lhs : Int := (imageSize n t : Int) * ((q + p : Nat) : Int)
        let rhs : Int := ((2 ^ n : Nat) : Int) * (q : Int)
        (b : Nat) * Int.natAbs (lhs - rhs) < a * (2 ^ n) * (q + p)

/-- **Candidate Research Question 002**: Does `ε_n > 0` hold at every even width `n ≥ 4`,
and does the rescaled image survival fraction `S_n(⌊τ / ε_n⌋)` converge pointwise to `1 / (1 + τ)`? -/
def question : Prop :=
  lossPositive ∧ pointwiseScaling

/-! ## Compile-time `#guard` verification against `recheck_4_to_28.csv` -/

section SanityChecks

-- From `recheck_4_to_28.csv` (`START,4,16,5,0.3125` and `END,4,1,11,...`):
#guard initialMissing 4 == 5
#guard imageSize 4 1 == 11
#guard imageSize 4 2 == 11

-- From `recheck_4_to_28.csv` (`START,6,64,12,0.1875`, `CURVE,6,0.5,2,46`, `HALF,6,5,28`, `END,6,8,18`):
#guard initialMissing 6 == 12
#guard scaledTime 6 1 2 == 2
#guard imageSize 6 2 == 46
#guard scaledTime 6 1 1 == 5
#guard imageSize 6 5 == 28
#guard imageSize 6 8 == 18

end SanityChecks

end Q002

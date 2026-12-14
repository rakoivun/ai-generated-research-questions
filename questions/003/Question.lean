import Std

/-!
# Candidate Research Question 003: Sub-exponential image-deficit barrier in affine-free bounded-collision Boolean maps

Motivated by an autonomous `Qwen3-32B` discovery run (`Q#2`: mixed-degree cyclic map
`F_n(x)_i = x_i ⊕ (x_{i+1} ∧ x_{i+2}) ⊕ (x_{i+1} ∧ x_{i+2} ∧ x_{i+3})`) and follow-up
exhaustive sweeps across all `65,536` 4-consecutive-bit cellular automata and the
generalized `χ^{(k)}` hierarchy (`k = 2..5`).

Key motivating observations:
1. Relaxing Question 001's quadratic restriction (`degree ≤ 2`) to cubic (`degree = 3`,
   support `r = 4`) unlocks `fiberSize ≤ 2` + `NoAffineComponent`:
   - Far-negated `χ^{(3)}_far(x)_i = x_i ⊕ (x_{i+1} ∧ x_{i+2} ∧ ¬x_{i+3})` is bijective
     whenever `3 ∤ n`, and for `n = 3m` (`m ≥ 2`) has `3 · 2^{m-1}` missing outputs,
     `NoAffineComponent`, and `maxFiberSize = 4` (`k + 1` in general).
   - Adjacent-negated `χ^{(3)}_adj(x)_i = x_i ⊕ (¬x_{i+1} ∧ x_{i+2} ∧ x_{i+3})` has the
     same `3 · 2^{m-1}` missing outputs and `NoAffineComponent`, **while dropping
     `maxFiberSize` down to `2`** (and `maxFiberSize = 2` persists for all `k ≥ 3`!).
2. Yet at every fixed locality `r = k + 1`, the absolute number of missing outputs along
   non-bijective dimensions still grows exponentially as `Θ(2^{n / (r - 1)})`, and none of
   the `65,536` 4-bit consecutive rules achieves sub-exponential non-zero missing counts.

**Question 003** asks whether *any* fixed support bound `r` and collision cap `c` permit
non-bijective, shift-equivariant, affine-free Boolean maps whose absolute missing-output
count `2^n - |Im(F_n)|` grows sub-exponentially (`(2^n - imageSize F)^m ≤ 2^n` for every
exponent `m` along arbitrarily large `n`).

No `axiom`, `sorry`, or unverified proof claim is introduced.
-/

namespace Q003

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

/-- Standard inner product `a · b` over `GF(2)^n`. -/
def dot {n : Nat} (a b : Vec n) : Bool :=
  (finRange n).foldl (fun acc i => xor acc (a i && b i)) false

/-- Cyclic shift of `x : Vec n` by `s` positions. -/
def cyclicShift (s : Nat) {n : Nat} (x : Vec n) : Vec n :=
  fun i => x ⟨(i.val + s) % n, Nat.mod_lt _ (Nat.zero_lt_of_lt i.isLt)⟩

/-- `F` commutes with all cyclic rotations on `GF(2)^n`. -/
def ShiftEquivariant {n : Nat} (F : Vec n → Vec n) : Prop :=
  ∀ (s : Nat) (x : Vec n), F (cyclicShift s x) = cyclicShift s (F x)

/-- Every output coordinate of `F` depends on at most `r` input coordinates (of arbitrary
Boolean algebraic degree `≤ r`; the selected coordinate offsets `idx` may depend on `n`). -/
def BoundedSupport (r : Nat) {n : Nat} (F : Vec n → Vec n) : Prop :=
  ∀ i : Fin n,
    ∃ (m : Nat), m ≤ r ∧
      ∃ (idx : Fin m → Fin n) (localRule : Vec m → Bool),
        ∀ x : Vec n, F x i = localRule (fun a => x (idx a))

/-- Standard bijectivity predicate (`Injective ∧ Surjective`). -/
def Bijective {α β : Type} (f : α → β) : Prop :=
  (∀ x₁ x₂, f x₁ = f x₂ → x₁ = x₂) ∧ (∀ y, ∃ x, f x = y)

/-- Number of preimages of `y` under `F`. -/
def fiberSize {n : Nat} (F : Vec n → Vec n) (y : Vec n) : Nat :=
  (allVecs n).countP (fun x => vecEq (F x) y)

/-- Number of reachable outputs under `F`. -/
def imageSize {n : Nat} (F : Vec n → Vec n) : Nat :=
  (allVecs n).countP (fun y => 0 < fiberSize F y)

/-- Affine Boolean functions `x ↦ (b · x) ⊕ c` over `GF(2)^n` (constants included). -/
def IsAffine {n : Nat} (g : Vec n → Bool) : Prop :=
  ∃ (b : Vec n) (c : Bool), ∀ x : Vec n, g x = xor (dot b x) c

/-- No nonzero output combination `x ↦ a · F(x)` is affine in `x`. -/
def NoAffineComponent {n : Nat} (F : Vec n → Vec n) : Prop :=
  ∀ a : Vec n, (∃ i : Fin n, a i = true) → ¬ IsAffine (fun x => dot a (F x))

/-- **Candidate Research Question 003**:
Do there exist fixed bounds `r` (coordinate support) and `c` (maximum preimage multiplicity)
such that for every exponent parameter `m ≥ 1` and dimension threshold `N`, some dimension
`n ≥ N` (`n ≥ 4`) admits a shift-equivariant, `r`-local, non-bijective, affine-free map
`F : GF(2)^n → GF(2)^n` with `fiberSize F y ≤ c` everywhere and sub-exponential unreachable
output count `(2^n - imageSize F)^m ≤ 2^n` (i.e. `log₂(2^n - |Im F|) / n ≤ 1 / m`)? -/
def question : Prop :=
  ∃ (r c : Nat), ∀ (m N : Nat), 0 < m →
    ∃ n : Nat, 4 ≤ n ∧ N ≤ n ∧
      ∃ F : Vec n → Vec n,
        ShiftEquivariant F ∧
        BoundedSupport r F ∧
        ¬ Bijective F ∧
        (∀ y : Vec n, fiberSize F y ≤ c) ∧
        NoAffineComponent F ∧
        (2 ^ n - imageSize F) ^ m ≤ 2 ^ n

/-! ## Executable sanity checks on `n = 4` and `n = 6` motivating cubic maps -/

section SanityChecks

/-- `Qwen3-32B` discovery map `χ^{(3)}_far(x)_i = x_i ⊕ (x_{i+1} ∧ x_{i+2}) ⊕ (x_{i+1} ∧ x_{i+2} ∧ x_{i+3})`
(`= x_i ⊕ (x_{i+1} ∧ x_{i+2} ∧ ¬x_{i+3})`). -/
def chi3Far {n : Nat} (x : Vec n) : Vec n :=
  fun i =>
    let q := cyclicShift 1 x i && cyclicShift 2 x i
    let c := cyclicShift 3 x i && q
    xor (xor (x i) q) c

/-- Adjacent-negated cubic twin `χ^{(3)}_adj(x)_i = x_i ⊕ (¬x_{i+1} ∧ x_{i+2} ∧ x_{i+3})`. -/
def chi3Adj {n : Nat} (x : Vec n) : Vec n :=
  fun i =>
    xor (x i) ((!cyclicShift 1 x i) && cyclicShift 2 x i && cyclicShift 3 x i)

/-- Maximum preimage multiplicity at small `n`. -/
def maxFiberSize {n : Nat} (F : Vec n → Vec n) : Nat :=
  (allVecs n).foldl (fun acc y => Nat.max acc (fiberSize F y)) 0

/-- Executable affine-component check at small `n`. -/
def checkNoAffineComponent {n : Nat} (F : Vec n → Vec n) : Bool :=
  let vecs := allVecs n
  vecs.all fun a =>
    let aIsZero := (finRange n).all (fun i => a i == false)
    if aIsZero then
      true
    else
      !(vecs.any fun b =>
        [false, true].any fun c =>
          vecs.all fun x => dot a (F x) == xor (dot b x) c)

-- At even width `n = 4` (`3 ∤ 4`), both cubic maps are full bijections (`missing = 0`, `maxFiber = 1`):
#guard imageSize (@chi3Far 4) == 16
#guard maxFiberSize (@chi3Far 4) == 1
#guard imageSize (@chi3Adj 4) == 16
#guard maxFiberSize (@chi3Adj 4) == 1

-- At even width `n = 6` (`3 ∣ 6`), both have `6` missing outputs and `NoAffineComponent = true`,
-- but `chi3Far` has `maxFiber = 4` whereas `chi3Adj` drops `maxFiber` to `2`!
#guard (2 ^ 6 - imageSize (@chi3Far 6)) == 6
#guard maxFiberSize (@chi3Far 6) == 4
#guard checkNoAffineComponent (@chi3Far 6) == true

#guard (2 ^ 6 - imageSize (@chi3Adj 6)) == 6
#guard maxFiberSize (@chi3Adj 6) == 2
#guard checkNoAffineComponent (@chi3Adj 6) == true

end SanityChecks

end Q003

import Std

/-!
# Candidate Research Question 001: Near-bijectivity without affine components

Formalization of Candidate Research Question 001 from the *Autonomous Mathematical
Question Discovery* specification (Sections 7–8).

> Can a sparse, rotation-equivariant, nonlinear Boolean transformation be
> asymptotically almost bijective (with maximum preimage multiplicity ≤ 2) without
> preserving any nonzero affine output component?

Following the project's formalization rules:
- The open candidate is represented purely as `def question : Prop`.
- No `axiom`, `sorry`, or unverified proof claim is introduced.
- Compile-time `#guard` checks verify the finite definitions against both motivating
  families at `n = 4`:
  1. `F_{4,3}(x)_i = x_i ⊕ (x_{i+1} ∧ x_{i+3})` satisfies `fiberSize ≤ 2` and missing
     count `2`, **but violates `NoAffineComponent`** (`y_0 ⊕ y_2 = x_0 ⊕ x_2`).
  2. `χ_4(x)_i = x_i ⊕ (¬x_{i+1} ∧ x_{i+2})` satisfies `NoAffineComponent` and missing
     count `4`, **but violates `fiberSize ≤ 2`** (`0000`, `0101`, `1010` all map to `0000`).
-/

namespace Q001

/-- Elements of `GF(2)^n`, represented as `n`-bit Boolean vectors under `xor` and `&&`. -/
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

/-- Standard parity / inner product `a · b` over `GF(2)^n`. -/
def dot {n : Nat} (a b : Vec n) : Bool :=
  (finRange n).foldl (fun acc i => xor acc (a i && b i)) false

/-- Cyclic shift of `x : Vec n` by `s` positions: `(cyclicShift s x)_i = x_{(i + s) mod n}`. -/
def cyclicShift (s : Nat) {n : Nat} (x : Vec n) : Vec n :=
  fun i => x ⟨(i.val + s) % n, Nat.mod_lt _ (Nat.zero_lt_of_lt i.isLt)⟩

/-- `F` commutes with all cyclic rotations on `GF(2)^n`. -/
def ShiftEquivariant {n : Nat} (F : Vec n → Vec n) : Prop :=
  ∀ (s : Nat) (x : Vec n), F (cyclicShift s x) = cyclicShift s (F x)

/-- Evaluate a quadratic Boolean polynomial (algebraic degree ≤ 2 over `GF(2)`) on `m` inputs:
`c0 ⊕ ⨁_a (lin a ∧ u_a) ⊕ ⨁_{a,b} (quad a b ∧ u_a ∧ u_b)`. -/
def evalQuadratic {m : Nat}
    (c0 : Bool) (lin : Fin m → Bool) (quad : Fin m → Fin m → Bool) (u : Vec m) : Bool :=
  let linPart := (finRange m).foldl (fun acc a => xor acc (lin a && u a)) c0
  (finRange m).foldl
    (fun acc a =>
      (finRange m).foldl
        (fun acc2 b => xor acc2 (quad a b && u a && u b))
        acc)
    linPart

/-- Every output coordinate of `F` has algebraic degree at most 2 over `GF(2)` and depends
on at most `r` input coordinates (the selected coordinate offsets `idx` may depend on `n`). -/
def LocalQuadratic (r : Nat) {n : Nat} (F : Vec n → Vec n) : Prop :=
  ∀ i : Fin n,
    ∃ (m : Nat), m ≤ r ∧
      ∃ (idx : Fin m → Fin n)
        (c0 : Bool)
        (lin : Fin m → Bool)
        (quad : Fin m → Fin m → Bool),
        ∀ x : Vec n, F x i = evalQuadratic c0 lin quad (fun a => x (idx a))

/-- Standard bijectivity predicate (`Injective ∧ Surjective`). -/
def Bijective {α β : Type} (f : α → β) : Prop :=
  (∀ x₁ x₂, f x₁ = f x₂ → x₁ = x₂) ∧ (∀ y, ∃ x, f x = y)

/-- Number of preimages of `y` under `F` (`|{x ∈ GF(2)^n : F(x) = y}|`). -/
def fiberSize {n : Nat} (F : Vec n → Vec n) (y : Vec n) : Nat :=
  (allVecs n).countP (fun x => vecEq (F x) y)

/-- Number of reachable outputs under `F` (`|F(GF(2)^n)|`). -/
def imageSize {n : Nat} (F : Vec n → Vec n) : Nat :=
  (allVecs n).countP (fun y => 0 < fiberSize F y)

/-- A Boolean function `g : Vec n → Bool` is affine over `GF(2)` (constants included). -/
def IsAffine {n : Nat} (g : Vec n → Bool) : Prop :=
  ∃ (b : Vec n) (c : Bool), ∀ x : Vec n, g x = xor (dot b x) c

/-- For every nonzero output mask `a`, the component `x ↦ a · F(x)` is not affine in `x`. -/
def NoAffineComponent {n : Nat} (F : Vec n → Vec n) : Prop :=
  ∀ a : Vec n, (∃ i : Fin n, a i = true) → ¬ IsAffine (fun x => dot a (F x))

/-- Even natural numbers (`n = 2 * m`). -/
def Even (n : Nat) : Prop :=
  ∃ m : Nat, n = 2 * m

/-- **Candidate Research Question 001** (Section 8 of the specification).
Does there exist a fixed locality bound `r` such that along arbitrarily large even
dimensions `n ≥ 4`, there are shift-equivariant quadratic Boolean maps `F : GF(2)^n → GF(2)^n`
of support size `≤ r` that are non-bijective, have maximum preimage multiplicity `≤ 2`,
have no nonzero affine output component, and have missing-output fraction `≤ 1 / k`? -/
def question : Prop :=
  ∃ r : Nat, ∀ k N : Nat, 0 < k →
    ∃ n : Nat, Even n ∧ 4 ≤ n ∧ N ≤ n ∧
      ∃ F : Vec n → Vec n,
        ShiftEquivariant F ∧
        LocalQuadratic r F ∧
        ¬ Bijective F ∧
        (∀ y : Vec n, fiberSize F y ≤ 2) ∧
        NoAffineComponent F ∧
        k * (2 ^ n - imageSize F) ≤ 2 ^ n

/-! ## Executable sanity checks on `n = 4` motivating maps -/

section SanityChecks

/-- Case-study map `F_{n,d}(x)_i = x_i ⊕ (x_{i+1} ∧ x_{i+d})` from Section 6. -/
def pairAndMap {n : Nat} (d : Nat) (x : Vec n) : Vec n :=
  fun i => xor (x i) (cyclicShift 1 x i && cyclicShift d x i)

/-- Daemen's `χ_n(x)_i = x_i ⊕ (¬x_{i+1} ∧ x_{i+2})`. -/
def chiMap {n : Nat} (x : Vec n) : Vec n :=
  fun i => xor (x i) ((!cyclicShift 1 x i) && cyclicShift 2 x i)

/-- Executable test for whether `F` has no nonzero affine output component at small `n`. -/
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

/-- Maximum preimage multiplicity `max_y fiberSize F y` at small `n`. -/
def maxFiberSize {n : Nat} (F : Vec n → Vec n) : Nat :=
  (allVecs n).foldl (fun acc y => Nat.max acc (fiberSize F y)) 0

-- `allVecs 4` enumerates all `2^4 = 16` distinct binary vectors.
#guard (allVecs 4).length == 16

-- Section 6 map `F_{4,3}`: missing = 2, max fiber = 2, BUT fails NoAffineComponent (`y₀⊕y₂ = x₀⊕x₂`).
#guard (2 ^ 4 - imageSize (@pairAndMap 4 3)) == 2
#guard maxFiberSize (@pairAndMap 4 3) == 2
#guard checkNoAffineComponent (@pairAndMap 4 3) == false

-- Screening map `χ_4`: missing = 4, passes NoAffineComponent, BUT fails `fiberSize ≤ 2` (max fiber = 3).
#guard (2 ^ 4 - imageSize (@chiMap 4)) == 4
#guard maxFiberSize (@chiMap 4) == 3
#guard checkNoAffineComponent (@chiMap 4) == true

end SanityChecks

end Q001

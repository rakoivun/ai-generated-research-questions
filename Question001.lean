import Std

namespace Q001

abbrev Bits (n : Nat) := Fin n → Bool
abbrev Rule := Bool → Bool → Bool → Bool

-- The same three-site rule at every position, with cyclic indexing.
def localMap (r : Rule) {n : Nat} (x : Bits n) (i : Fin n) : Bool :=
  let atOffset := fun (k : Nat) =>
    x ⟨(i.val + k) % n, Nat.mod_lt _ (Nat.zero_lt_of_lt i.isLt)⟩
  r (atOffset 0) (atOffset 1) (atOffset 2)

def parity {n : Nat} (a x : Bits n) : Bool :=
  (List.range n).foldl (fun s j => if h : j < n then
    xor s (a ⟨j,h⟩ && x ⟨j,h⟩) else s) false

def NoRelation {n : Nat} (f : Bits n → Bits n) : Prop :=
  ∀ a b : Bits n, ∀ c : Bool,
    (∀ x, (xor (parity a x) (parity b (f x))) = c) →
      (∀ i, a i = false) ∧ (∀ i, b i = false)

def MissingExactly {n : Nat} (f : Bits n → Bits n) (d : Nat) : Prop :=
  ∃ ys : List (Bits n), ys.Nodup ∧ ys.length = d ∧
    ∀ y, y ∈ ys ↔ ¬ ∃ x, f x = y

-- A proposition to investigate. No proof or axiom is supplied.
def Question : Prop :=
  ∃ r : Rule, ∀ k : Nat, 2 ≤ k →
    let f : Bits (2*k) → Bits (2*k) := localMap r
    MissingExactly f (2^k) ∧ NoRelation f

def chi : Rule := fun a b c => xor a ((!b) && c)

end Q001

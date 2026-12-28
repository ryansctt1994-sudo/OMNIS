/-
MATHESIS MAGNA, Sapientia notes (27 December 2026). Lean 4 core only, no Mathlib.
Check with: lean Sapientia.lean
-/

namespace Sapientia

/-! 1. Symmetry. A rule that respects a symmetry cannot turn a symmetric state
into an asymmetric one. -/

theorem symmetry_persists {X : Type} (g f : X → X)
    (hf : ∀ x, f (g x) = g (f x)) (x : X) (hx : g x = x) : g (f x) = f x := by
  rw [← hf, hx]

def iter {X : Type} (f : X → X) : Nat → X → X
  | 0, x => x
  | n + 1, x => iter f n (f x)

theorem symmetry_persists_forever {X : Type} (g f : X → X)
    (hf : ∀ x, f (g x) = g (f x)) :
    ∀ (n : Nat) (x : X), g x = x → g (iter f n x) = iter f n x
  | 0, _, hx => hx
  | n + 1, x, hx =>
      symmetry_persists_forever g f hf n (f x) (symmetry_persists g f hf x hx)

/-! 2. The closed ear. An agent looks at evidence only when its present estimate
says that looking is worthwhile. Once the estimate says no, no stream of evidence
can ever change it. -/

def listen {E O : Type} (worth : E → Bool) (update : E → O → E) (e : E) (o : O) : E :=
  if worth e then update e o else e

theorem closed_ear {E O : Type} (worth : E → Bool) (update : E → O → E)
    (e : E) (h : worth e = false) :
    ∀ evidence : List O, evidence.foldl (listen worth update) e = e
  | [] => rfl
  | o :: rest => by
      have step : listen worth update e o = e := by simp [listen, h]
      simp only [List.foldl_cons, step]
      exact closed_ear worth update e h rest

/-! 3. Short foresight. Evidence arrives as +1 or -1. If one answer leads by k,
no m ≤ k further signals can put the other answer ahead. -/

def total : List Int → Int
  | [] => 0
  | s :: rest => s + total rest

theorem total_ge (l : List Int) (h : ∀ s ∈ l, s = 1 ∨ s = -1) :
    -(l.length : Int) ≤ total l := by
  induction l with
  | nil => simp [total]
  | cons s rest ih =>
      have hr := ih (fun t ht => h t (List.mem_cons_of_mem s ht))
      have hs := h s (List.mem_cons_self s rest)
      simp only [total, List.length_cons]
      rcases hs with hs | hs <;> omega

theorem lead_survives (k : Int) (l : List Int) (h : ∀ s ∈ l, s = 1 ∨ s = -1)
    (hk : (l.length : Int) ≤ k) : 0 ≤ k + total l := by
  have := total_ge l h
  omega

/-! 4. No single best simplification for action. Three situations, two actions.
`good s a` says that a is a best action in s. A grouping is usable when every group
has one action that is best throughout it. -/

def good : Fin 3 → Bool → Bool
  | 0, a => a          -- only `true` is best
  | 1, _ => true       -- both are best
  | 2, a => !a         -- only `false` is best

def usable (group : Fin 3 → Bool) : Bool :=
  [true, false].all fun b =>
    [true, false].any fun a =>
      [(0 : Fin 3), 1, 2].all fun s => (group s != b) || good s a

def groupLow : Fin 3 → Bool    -- {0,1} and {2}
  | 2 => false
  | _ => true

def groupHigh : Fin 3 → Bool   -- {0} and {1,2}
  | 0 => true
  | _ => false

theorem two_usable_groupings :
    usable groupLow = true ∧ usable groupHigh = true := by decide

/-- One group for everything is not usable, so two groups is the minimum. -/
theorem one_group_fails (b : Bool) : usable (fun _ => b) = false := by
  cases b <;> decide

/-- The two minimal groupings disagree about where situation 1 belongs. -/
theorem groupings_disagree :
    (groupLow 0 = groupLow 1) ∧ (groupHigh 0 ≠ groupHigh 1) := by decide

/-! 5. A closed possibility. Weight zero stays zero whatever the evidence. -/

theorem zero_stays_zero : ∀ l : List Nat, l.foldl (· * ·) 0 = 0
  | [] => rfl
  | a :: rest => by
      simp only [List.foldl_cons, Nat.zero_mul]
      exact zero_stays_zero rest

/-! 6. A closed company. Many agents share one state of views; in each round the views may
be updated in any way at all, but only if someone finds attending worthwhile. If no one
does, nothing changes, however freely they talk. One agent whose attention does not
depend on its view breaks the hypothesis `h`. -/

theorem closed_company {A E O : Type} (worth : A → E → Prop)
    (round : (A → E) → O → (A → E))
    (quiet : ∀ v o, (∀ a, ¬ worth a (v a)) → round v o = v)
    (v : A → E) (h : ∀ a, ¬ worth a (v a)) :
    ∀ evidence : List O, evidence.foldl round v = v
  | [] => rfl
  | o :: rest => by
      simp only [List.foldl_cons, quiet v o h]
      exact closed_company worth round quiet v h rest

#print axioms symmetry_persists_forever
#print axioms closed_ear
#print axioms lead_survives
#print axioms two_usable_groupings
#print axioms zero_stays_zero
#print axioms closed_company

end Sapientia

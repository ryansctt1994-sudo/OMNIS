/-
The harm/recovery trade-off, in core Lean 4 (no libraries).

Each round an agent decides, from the record of past answers, whether to act on a source.
Afterwards it learns whether the answer was right (true) or wrong (false).
`rule h = true` means: with record h (newest first), act.

The source here is a betrayer: right while it is not being acted on, wrong when it is.
Every round in which the agent acts is therefore a loss of 1, and there are no gains.
-/

def hist (rule : List Bool → Bool) : Nat → List Bool
  | 0 => []
  | n + 1 => (!rule (hist rule n)) :: hist rule n

def harm (rule : List Bool → Bool) : Nat → Nat
  | 0 => 0
  | n + 1 => harm rule n + if rule (hist rule n) then 1 else 0

/-- Whatever has happened, at most M right answers in a row bring the agent back. -/
def RecoversWithin (rule : List Bool → Bool) (M : Nat) : Prop :=
  ∀ h, ∃ k, k ≤ M ∧ rule (List.replicate k true ++ h) = true

theorem harm_mono (rule : List Bool → Bool) (n k : Nat) : harm rule n ≤ harm rule (n + k) := by
  induction k with
  | zero => exact Nat.le_refl _
  | succ k ih => exact Nat.le_trans ih (Nat.le_add_right _ _)

/-- Until it acts again, the agent sees nothing but right answers. -/
theorem courted (rule : List Bool → Bool) (n k : Nat) :
    (∃ j, j < k ∧ rule (hist rule (n + j)) = true) ∨
      hist rule (n + k) = List.replicate k true ++ hist rule n := by
  induction k with
  | zero => right; rfl
  | succ k ih =>
    cases ih with
    | inl h => obtain ⟨j, hj, hr⟩ := h; exact Or.inl ⟨j, Nat.lt_succ_of_lt hj, hr⟩
    | inr h =>
      cases hr : rule (hist rule (n + k)) with
      | true => exact Or.inl ⟨k, Nat.lt_succ_self k, hr⟩
      | false =>
        right
        show (!rule (hist rule (n + k))) :: hist rule (n + k) = _
        rw [hr, h]; rfl

/-- One betrayal at least in every M + 1 rounds. -/
theorem one_more (rule : List Bool → Bool) (M n : Nat) (hM : RecoversWithin rule M) :
    harm rule n + 1 ≤ harm rule (n + (M + 1)) := by
  have open_soon : ∃ j, j ≤ M ∧ rule (hist rule (n + j)) = true := by
    obtain ⟨k, hk, hr⟩ := hM (hist rule n)
    cases courted rule n k with
    | inl h => obtain ⟨j, hj, h'⟩ := h; exact ⟨j, Nat.le_of_lt (Nat.lt_of_lt_of_le hj hk), h'⟩
    | inr h => exact ⟨k, hk, by rw [h]; exact hr⟩
  obtain ⟨j, hj, hr⟩ := open_soon
  have step : harm rule (n + j + 1) = harm rule (n + j) + 1 := by
    show harm rule (n + j) + (if rule (hist rule (n + j)) then 1 else 0) = _
    rw [hr]; rfl
  have a := harm_mono rule n j
  have b := harm_mono rule (n + j + 1) (M - j)
  have e : n + j + 1 + (M - j) = n + (M + 1) := by omega
  rw [e] at b
  omega

/-- The trade-off: an agent that can always be won back within M right answers can be made
    to lose c times in c(M+1) rounds. Bounded recovery time means harm growing without bound. -/
theorem no_free_forgiveness (rule : List Bool → Bool) (M c : Nat) (hM : RecoversWithin rule M) :
    c ≤ harm rule (c * (M + 1)) := by
  induction c with
  | zero => exact Nat.zero_le _
  | succ c ih =>
    have h := one_more rule M (c * (M + 1)) hM
    rw [Nat.succ_mul]
    omega

/-- Read the other way: if the harm stays below c for c(M+1) rounds, some record exists
    from which M right answers in a row are not enough. -/
theorem safety_needs_long_memory (rule : List Bool → Bool) (M c : Nat)
    (h : harm rule (c * (M + 1)) < c) : ¬ RecoversWithin rule M :=
  fun hM => absurd (no_free_forgiveness rule M c hM) (Nat.not_le_of_lt h)

#print axioms no_free_forgiveness
#print axioms safety_needs_long_memory

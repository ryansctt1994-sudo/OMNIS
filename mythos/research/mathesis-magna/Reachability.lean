/- EPISTEMIC REACHABILITY. Core Lean 4 only. See research/epistemic-reachability/REACHABILITY_NOTES.md -/
namespace Reachability

/-! 1. A closed mind reopens if and only if its own drift leads back.
While the view is outside `Open`, no evidence arrives and the view moves only by `drift`. -/

section Drift
variable {V : Type}

def iter (f : V → V) : Nat → V → V
  | 0, v => v
  | n + 1, v => iter f n (f v)

theorem iter_add (f : V → V) (a b : Nat) (v : V) : iter f (a + b) v = iter f b (iter f a v) := by
  induction a generalizing v with
  | zero => simp [iter]
  | succ a ih => rw [Nat.succ_add]; exact ih (f v)

/-- A learner: evidence is used only when the view is open; otherwise the view drifts. -/
def step {E : Type} (Open : V → Prop) [DecidablePred Open] (drift : V → V) (learn : V → E → V)
    (v : V) (e : E) : V := if Open v then learn v e else drift v

/-- As long as the drift path stays closed, evidence of any kind makes no difference. -/
theorem closed_path {E : Type} (Open : V → Prop) [DecidablePred Open] (drift : V → V)
    (learn : V → E → V) (v : V) (evidence : List E)
    (h : ∀ k, k < evidence.length → ¬ Open (iter drift k v)) :
    evidence.foldl (step Open drift learn) v = iter drift evidence.length v := by
  induction evidence generalizing v with
  | nil => rfl
  | cons e rest ih =>
    have h0 : ¬ Open v := h 0 (Nat.succ_pos _)
    have : step Open drift learn v e = drift v := by simp [step, h0]
    rw [List.foldl_cons, this]
    exact ih (drift v) (fun k hk => h (k + 1) (Nat.succ_lt_succ hk))

/-- If the drift path returns to an earlier view, whatever it has not visited by then it never visits. -/
theorem cycle_bound (f : V → V) (v : V) (a p : Nat) (hp : 0 < p) (hc : iter f (a + p) v = iter f a v)
    (P : V → Prop) (h : ∀ k, k < a + p → ¬ P (iter f k v)) : ∀ n, ¬ P (iter f n v) := by
  intro n
  induction n using Nat.strongRecOn with
  | _ n ih =>
    by_cases hn : n < a + p
    · exact h n hn
    · have e1 : n = (a + p) + (n - (a + p)) := by omega
      have e2 : iter f n v = iter f (a + (n - (a + p))) v := by
        rw [e1, iter_add f (a + p), hc, ← iter_add]
        congr 1; omega
      rw [e2]
      exact ih _ (by omega)

end Drift

/-! 2. Groups. If a set of agents is closed, and none of them hears anyone outside it who
attends, then no member ever changes. So recovery needs a listening path from someone who attends. -/

theorem no_path_no_recovery {A S E : Type} (hears : A → A → Prop) (attends : S → A → Prop)
    (next : S → E → S) (view : S → A → Nat)
    (quiet : ∀ s e a, ¬ attends s a → (∀ b, hears a b → ¬ attends s b) → view (next s e) a = view s a)
    (byView : ∀ s t a, view s a = view t a → (attends s a ↔ attends t a))
    (C : A → Prop) (sealed_ : ∀ a b, C a → hears a b → C b)
    (s : S) (h : ∀ a, C a → ¬ attends s a) (evidence : List E) :
    ∀ a, C a → view (evidence.foldl next s) a = view s a := by
  induction evidence generalizing s with
  | nil => intros; rfl
  | cons e rest ih =>
    have same : ∀ a, C a → view (next s e) a = view s a := fun a ha =>
      quiet s e a (h a ha) (fun b hb => h b (sealed_ a b ha hb))
    have h' : ∀ a, C a → ¬ attends (next s e) a := fun a ha hx =>
      h a ha ((byView _ _ a (same a ha)).mp hx)
    intro a ha
    rw [List.foldl_cons, ih (next s e) h' a ha, same a ha]

/-! 3. Trust again, more slowly. If the k-th reopening costs at least m * 2^k favourable checks,
then n checks allow at most R reopenings with m * 2^R ≤ n + m, whatever the source does. -/

def total (cost : Nat → Nat) : Nat → Nat
  | 0 => 0
  | n + 1 => total cost n + cost n

theorem doubling_total (m : Nat) (cost : Nat → Nat) (h : ∀ k, m * 2 ^ k ≤ cost k) :
    ∀ R, m * 2 ^ R ≤ total cost R + m
  | 0 => by simp [total]
  | R + 1 => by
      have a := doubling_total m cost h R
      have b := h R
      have c : m * 2 ^ (R + 1) = m * 2 ^ R + m * 2 ^ R := by rw [Nat.pow_succ, ← Nat.mul_assoc]; omega
      simp only [total]; omega

theorem few_betrayals (m n R : Nat) (cost : Nat → Nat) (h : ∀ k, m * 2 ^ k ≤ cost k)
    (paid : total cost R ≤ n) : m * 2 ^ R ≤ n + m := by
  have := doubling_total m cost h R; omega

/-! 4. Wise silence. If every single question is worth no more than it costs, no policy of
asking, however clever its timing, has a positive total. -/

theorem silence (gain : Nat → Int) (h : ∀ k, gain k ≤ 0) : ∀ n, ((List.range n).map gain).foldl (· + ·) 0 ≤ 0 := by
  intro n
  induction n with
  | zero => simp
  | succ n ih => rw [List.range_succ, List.map_append, List.foldl_append]; have := h n; simp; omega

#print axioms closed_path
#print axioms cycle_bound
#print axioms no_path_no_recovery
#print axioms few_betrayals
#print axioms silence
end Reachability

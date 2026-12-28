/-
Trust by degrees, with a memory of good service (core Lean 4, no libraries). Amounts are whole units.

A source has a credit w, never above K. A stake is never more than the credit left.
A right answer adds the stake to the credit (up to K) and to the running total; a wrong one takes it from both.
Whatever the stakes and whatever the source does, the total can never fall by more than the credit
the source had. So harm from a stranger is at most the first gift, and harm from an old friend who
turns is at most K. Nothing is assumed about how the stakes are chosen.
-/

structure Purse where
  credit : Int
  total : Int

def settle (K : Int) (a : Purse) (r : Int × Bool) : Purse :=
  if r.2 then ⟨min K (a.credit + r.1), a.total + r.1⟩ else ⟨a.credit - r.1, a.total - r.1⟩

/-- Every stake lies between nothing and the credit left at the time. -/
def Allowed (K : Int) : Purse → List (Int × Bool) → Prop
  | _, [] => True
  | a, r :: rs => 0 ≤ r.1 ∧ r.1 ≤ a.credit ∧ Allowed K (settle K a r) rs

theorem bounded_fall (K : Int) (hK : 0 ≤ K) (rs : List (Int × Bool)) :
    ∀ a : Purse, 0 ≤ a.credit → Allowed K a rs →
      a.total - a.credit ≤ (rs.foldl (settle K) a).total - (rs.foldl (settle K) a).credit ∧
      0 ≤ (rs.foldl (settle K) a).credit := by
  induction rs with
  | nil => intro a h _; exact ⟨Int.le_refl _, h⟩
  | cons r rs ih =>
    intro a h0 ⟨h1, h2, h3⟩
    have key : 0 ≤ (settle K a r).credit ∧
        a.total - a.credit ≤ (settle K a r).total - (settle K a r).credit := by
      unfold settle
      split <;> constructor <;> simp only <;> omega
    have := ih (settle K a r) key.1 h3
    exact ⟨Int.le_trans key.2 this.1, this.2⟩

/-- From any moment on, for ever, the source can cost at most the credit it then has. -/
theorem never_more_than_the_credit (K : Int) (hK : 0 ≤ K) (rs : List (Int × Bool)) (a : Purse)
    (h : 0 ≤ a.credit) (ok : Allowed K a rs) :
    a.total - a.credit ≤ (rs.foldl (settle K) a).total := by
  have := bounded_fall K hK rs a h ok
  omega

#print axioms never_more_than_the_credit

---------------------------- MODULE ChronicleContinuity ----------------------------
(* B23 (approved 2026-12-09): abstract model of chronicle_continuity.checkpoint/verify for one
   protected table, written against checkpoint format omnis-chronicle-continuity-v1.

   Abstraction (an assumption, not a result):
   - a checkpoint (length, chain head) is modelled as the exact row prefix it commits to, i.e.
     the hash chain is assumed collision-free;
   - every written row is distinct (a fresh token), matching the real rows, which carry a
     creation timestamp; re-appending "the same" record after a rollback is a different row.

   lastCk is a ghost: the most recent checkpoint ever made. No action can roll it back. It is
   what an ideal, independently held anchor would contain.

   Expected results (stated before the first TLC run):
   - NoUndetectedRollback holds when C13 is disabled;
   - it is VIOLATED when C13 (coordinated rollback of store and anchor) is enabled;
   - with WeakVerifier (a negative control that ignores missing rows) it is violated even
     without C13, which shows the invariant can fail.
   VerdictMatchesDefinition holds by construction (it restates Verdict) and is included only
   to make that visible: it says nothing about the code. *)
EXTENDS Naturals, Sequences

CONSTANTS MaxLen, MaxEvents, C13Enabled, WeakVerifier

VARIABLES store, anchor, backupStore, backupAnchor, lastCk, next

vars == <<store, anchor, backupStore, backupAnchor, lastCk, next>>

IsPrefix(p, s) == Len(p) <= Len(s) /\ SubSeq(s, 1, Len(p)) = p

Min(a, b) == IF a < b THEN a ELSE b

\* chronicle_continuity.verify, one table: REGRESSED if shorter, FORKED if the checkpointed
\* prefix differs, else PREFIX_CONSISTENT.
StrictVerdict(s, a) ==
    IF Len(s) < Len(a) THEN "REGRESSED"
    ELSE IF SubSeq(s, 1, Len(a)) # a THEN "FORKED"
    ELSE "PREFIX_CONSISTENT"

\* Negative control: compares only the rows both have, so truncation goes unnoticed.
WeakVerdict(s, a) ==
    LET n == Min(Len(s), Len(a)) IN
    IF SubSeq(s, 1, n) # SubSeq(a, 1, n) THEN "FORKED" ELSE "PREFIX_CONSISTENT"

Verdict(s, a) == IF WeakVerifier THEN WeakVerdict(s, a) ELSE StrictVerdict(s, a)

Init ==
    /\ store = <<>> /\ anchor = <<>> /\ backupStore = <<>> /\ backupAnchor = <<>>
    /\ lastCk = <<>> /\ next = 1

Fresh == next <= MaxEvents

Write ==
    /\ Fresh /\ Len(store) < MaxLen
    /\ store' = Append(store, next) /\ next' = next + 1
    /\ UNCHANGED <<anchor, backupStore, backupAnchor, lastCk>>

Checkpoint ==
    /\ anchor' = store /\ lastCk' = store
    /\ UNCHANGED <<store, backupStore, backupAnchor, next>>

Backup ==
    /\ backupStore' = store /\ backupAnchor' = anchor
    /\ UNCHANGED <<store, anchor, lastCk, next>>

\* Restore the store only; the anchor is held where the restorer cannot reach it.
RestoreStore ==
    /\ store' = backupStore
    /\ UNCHANGED <<anchor, backupStore, backupAnchor, lastCk, next>>

\* A privileged writer rewrites one row (a fresh value) or removes the last row.
Tamper(i) ==
    /\ Fresh /\ i \in 1..Len(store)
    /\ store' = [store EXCEPT ![i] = next] /\ next' = next + 1
    /\ UNCHANGED <<anchor, backupStore, backupAnchor, lastCk>>

Truncate ==
    /\ Len(store) > 0
    /\ store' = SubSeq(store, 1, Len(store) - 1)
    /\ UNCHANGED <<anchor, backupStore, backupAnchor, lastCk, next>>

\* C13: the store and the anchor the verifier is given are rolled back together.
CoordinatedRollback ==
    /\ C13Enabled
    /\ store' = backupStore /\ anchor' = backupAnchor
    /\ UNCHANGED <<backupStore, backupAnchor, lastCk, next>>

Next ==
    \/ Write \/ Checkpoint \/ Backup \/ RestoreStore \/ Truncate \/ CoordinatedRollback
    \/ \E i \in 1..MaxLen : Tamper(i)

Spec == Init /\ [][Next]_vars

Rows == UNION {[1..n -> 1..MaxEvents] : n \in 0..MaxLen}

TypeOK ==
    /\ store \in Rows /\ anchor \in Rows /\ backupStore \in Rows /\ backupAnchor \in Rows
    /\ lastCk \in Rows /\ next \in 1..(MaxEvents + 1)

\* The property that matters: an accepted store extends the latest checkpoint ever made.
NoUndetectedRollback ==
    Verdict(store, anchor) = "PREFIX_CONSISTENT" => IsPrefix(lastCk, store)

\* True by construction. Listed to show that checking it proves nothing about the code.
VerdictMatchesDefinition ==
    ~WeakVerifier => (Verdict(store, anchor) = "PREFIX_CONSISTENT" <=> IsPrefix(anchor, store))
=====================================================================================

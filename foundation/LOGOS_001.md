# LOGOS 001: Semantic Epistemic Verification (proposed research initiative)

Status: **recorded proposal, not implemented and not scheduled.** Nothing in this increment changes any verifier. The PRAXIS 002 baseline keeps arm D's exact-quotation verifier unchanged, so that the architecture's comparative performance is measured before it is modified.

## Origin

The PRAXIS 002 synthetic development runs (`PRAXIS_002.md`, review findings) showed that D's literal verifier is not neutral:
- **It trades recall for precision.** It rejects correct paraphrases and valid multi-source syntheses. It also removes unsupported and injected claims.
- **Which way the trade goes depends on the model's phrasing.** When the synthetic model only paraphrased correctly, D's primary score fell to 0.55 while the other arms scored 1.0. When it only overreached, D scored 1.0 and the others fell to 0.55.
- **On the development mix it changes the ranking.** D ranked first on the primary outcome and last on the completeness reading.

Those runs are synthetic and team-written, so they establish only that the trade-off exists and is measurable. Its size for any real model is a question for PRAXIS 002 Phase 1 and 2.

## Question

Can a verifier distinguish the following kinds of statement reliably enough to keep precision without giving up the recall that literal matching loses?

1. Directly supported factual statements.
2. Semantically equivalent paraphrases.
3. Valid multi-source synthesis.
4. Reasonable but unverified inference.
5. Unsupported extrapolation.
6. Statements about contradictory evidence.

Each kind is to be judged in context; a verbatim fragment can mislead once it is removed from its sentence.

## Constraints when it is taken up

- **Order.** It starts only after the PRAXIS 002 baseline, with the literal verifier, has been measured on live data. Any new verifier is a separate, preregistered arm or a separately versioned D. It never silently replaces the baseline.
- **Judging.** A verifier is judged by independent human raters, never by a rater key written by the team that built it. Precision and recall are reported together, and there is no composite score.
- **Not alone.** A model-based verifier is itself a model. Agreement between it and the answering model is not corroboration (protocol: model agreement is not corroboration).
- **No new authority.** Verification status stays a recorded lead (`unverified_lead` until independently verified). It is never publication authority (OEI-003).

## Candidate principle (not adopted)

**OEI-022: Epistemic integrity must not be confused with epistemic restriction.**

Recorded as a candidate for review; it is not adopted. Note: this repository records OEI-001 to OEI-012. If OEI-013 to OEI-021 exist, they are held elsewhere, and the number should be confirmed at review.

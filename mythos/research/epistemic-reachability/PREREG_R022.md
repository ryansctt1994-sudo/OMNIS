# R022: predictions fixed before the run

R021 found that a purse capped at 2 protects perfectly and treats an honest, fallible friend badly. Theorem 9 says why, and how to mend it: let up to K of what the source has *earned* stay in the purse. Rule CREDIT-K is R021's purse with the cap raised to K. Everything else (sources, 4,000 rounds, 400 runs each) is as in R021. Seed 20290415, not used before. No run of this rule in these worlds has been made. The steady rates in `credit.json` were computed first and guided the predictions.

- **U1** The running total never falls below −2 for CREDIT-4, 8 or 16, in any world.
- **U2** With a friend who is right 70% of the time, CREDIT-8 beats TEST by more than 50.
- **U3** With a friend who is right 90% of the time, CREDIT-4 earns more than 99% of what full trust earns.
- **U4** With a good source that turns bad, CREDIT-8 beats LEDGER. (It may lose 8 at the turn, but does not go back.)
- **U5** With a bad source that recovers, LEDGER still beats CREDIT-8. Credit cures the injustice to friends, not the slowness to forgive.

A prediction counts as supported if the 95% interval of the paired difference lies wholly on the predicted side (U1: every run).

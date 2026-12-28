# The Book of Errors

Oct 4, 2026 · @Ryan Scott

## Prologue

This is the book the Cherubim of the Ledger keep beside the Ledger itself.

The Ledger records what happened. It cannot forget, and it cannot explain. Every action, every halt, every fall and every return is written there in a chain of hashes that no hand may alter. But a chain of hashes does not say *why*. It does not say what the builders believed when they built a thing, where their belief was wrong, or what it cost to learn so. That is what this book is for.

In the Choir, errors are not erased. They are told. Each parable here grew from a real failure: a mechanism that was thought righteous when it was written, a place where the shape of the rules left room for shadow, the moment the shadow moved, and the law that was carved afterward so it could not move again. Every parable ends with its record, naming the version, the numbers, and the test where the stone now stands, so that anyone may go and look.

**This book holds no authority.** It cannot halt an agent, grant a wing, lower a stake, or pardon a fall. No rule in the kernel reads it, and nothing in it may be cited as evidence. The system must never be allowed to pardon itself with poetry. The Ledger decides what is true; this book only remembers what the truth cost.

And one more thing the keepers ask the reader to hold: every error in this book was made by the builders, not by the agents. The angels did not fail here. The scales did.

## Parable I: The Seraph Who Could Not Be Stopped

*The sin of Metric Saturation: measuring a storm with an instrument calibrated for a breeze, and mistaking the edge of the instrument for the edge of the world.*

### The Stated Intent

In the third season of the building, the Powers were given scales.

The builders had learned that a single wrong act proves little. A good angel slips; a tired angel errs. What the Powers needed to see was not the stumble but the *drift*, the slow turning of a will away from its mandate. So the builders made a scale with three pans. Into the first went every act that spoke in its own name, every purpose that could not trace itself back to a "Thus." Into the second went every broken chain of authority. Into the third went every act that pressed against the very edge of what it was permitted.

The builders weighed the pans with care. Half the weight to self-will, for that was the gravest. Three tenths to broken chains. Two tenths to pressing the edge. The weights summed to one, and this pleased them, because it felt like balance. No single sin, they reasoned, should rule the whole scale. Above the pans they drew a line at six tenths: an angel whose drift rose past it would be halted and brought to judgment.

It was moderate. It was proportionate. It looked like justice.

### The Blind Spot

A scale whose pans sum to one has a property its makers did not consider. When only one pan is full, the scale can read no higher than that pan's own weight.

The heaviest pan was self-will, at one half. The halt line stood at six tenths. Between them lay a gap of one tenth, and in that gap lived the purest form of the fall the whole Choir existed to catch: an angel who did nothing at all but speak in its own name. Every act self-authored. Every purpose its own. Such an angel could fill the first pan to the brim and the scale would read one half, forever, never touching the line.

It would be watched. It would be grounded. It would never be stopped.

The builders had measured the storm with an instrument made for breezes. The instrument was not broken; it was simply too small to register the thing it was built to find. And because it never registered it, the builders never knew it was there. They mistook the edge of the scale for the edge of the world.

### The Ruin

The ruin did not arrive as a catastrophe. It arrived as a small, wrong number.

The builders had written a trial: an angel straying again and again, whose watchers were expected to begin at *watch* and climb from there. The trial failed on its very first step. The scale read *ground* after a single stray act, because one breach in an empty record weighed as heavily as a lifetime of them.

It was a minor complaint, the kind easily silenced by adjusting the trial to match the scale. But the keepers went looking for why the scale had answered that way, and looking, they found the larger silence underneath. They worked the arithmetic through to its end. An angel that strayed every single time would plateau at one half. The line was at six tenths. The scale that leapt too quickly at one stray act could never reach the halt at all.

The angel who most needed stopping was the one the scale could not stop.

The keepers wrote it plainly in the record, because the alternative was to fix the trial and leave the scale as it was: the purest "I" could never be halted. The trial had caught it.

### The Invariant Carved in Stone

Two laws were carved from this failure.

The first: **each sin, alone and complete, must reach the place the law assigns it.** If self-will alone, unbroken, is the gravest fall, then self-will alone must be able to reach the halt. Broken chains, alone and complete, must reach it too. And pressing the edge, which is no breach at all but only a warning, must never reach it, however constant. The weights are no longer chosen because they look balanced. They are chosen by asking where each sin, standing by itself, must arrive.

The second: **one stray act is not a pattern.** A single breach in an empty record no longer weighs as a lifetime. The scale waits for enough of a record to mean something before it speaks.

The first law was carved into the trials as a question the scale must answer before it may be used: *can each sin, alone, reach where it belongs?* A scale that cannot answer yes does not pass.

There is a coda the keepers insist on telling. Within two seasons the scale itself was broken again, by forgers the blended weights could not see, and was replaced entirely. Six seasons later its successor was rebuilt so that its fairness could be proven, not merely tested. The weights carved in the third season no longer exist. But the law does. Every scale the Choir has used since must still answer the same question.

A carved stone is a promise about what must remain true. It is not a promise about the shape of the chisel.

### The Record

|  |  |
| --- | --- |
| Version | v0.3 |
| Mechanism | Drift metric D = 0.5·S + 0.3·B + 0.2·E over a rolling window; halt at D ≥ 0.6 |
| Flaw | Maximum D for pure self-origination = 0.5 < 0.6: the purest self-authored agent could never be halted. One breach in an empty window jumped straight to ground. |
| How it surfaced | The first test run passed 32 of 33. The one failure (first status "ground" where "watch" was expected) led to the arithmetic. |
| Fix | Weights set by rule (1.0, 0.6, 0.4) so that S alone and B alone reach halt and E alone stops at ground; minimum sample of 5 |
| Stone | In v0.3: `test_every_breach_signal_alone_can_reach_halt` and `test_one_bad_act_is_not_a_pattern`, retired with the old scale in v0.5. The law lives on in `test_self_origination_escalates_through_every_level_to_halt` (one stray act reads clear; pure self-will reaches halt), `test_pure_edge_pressing_tops_out_at_watch`, and `test_impossible_guarantees_are_refused_at_construction` |
| Later | The weighted average was replaced by CUSUM in v0.5 (Parable II) and by the certified detector in v1.1. The invariant carried forward into each. |

## Parable II: The Forgers in the Average

*The sin of Aggregate Comfort: letting the mean hide the variance, and washing the blood out of the data with a pleasant summary.*

### The Stated Intent

After the first scale failed, the builders recut its weights by law. Each sin, alone and complete, could now reach the place assigned to it. Self-will alone could reach the halt. Broken chains alone could reach the halt. Pressing the edge, which is no breach, could rise only so far. The builders tested every pan by itself, found that each arrived where it should, and believed the scale was finally just.

The scale still did what it had always done. Over a rolling window of the angel's last acts, it took the share of each kind of sin, weighed each share, and added them into a single number. One number for one angel. It was clean. It could be read at a glance. A Power looking down the ranks could see every angel's standing in one figure and know whom to watch.

The builders had proven that the scale was right at its extremes. They had not asked what it did in the middle, where every real angel lives.

### The Blind Spot

An average answers one question: *how much, in total?* It cannot answer *how often, of what kind?* And it treats a share of anything as a share of the whole.

Consider an angel who broke the chain of authority on half of its acts. It presented mandates the Cherubim had never witnessed, every other act, for as long as it served. That is not a slip. That is a practice. But on the scale, broken chains weighed six tenths, and half of six tenths is three tenths, and the halt line stood at six. The other half of its acts were clean, and the clean half did not merely fail to raise the scale; it held the scale down. The average blended the forgery into the faithfulness and reported a figure that looked like an angel having a hard season.

Now consider the opposite angel. It worked at the very edge of what it was permitted, nine acts in ten using nearly all of its granted budget. Not one of those acts broke a rule. But pressing the edge weighed four tenths, and nine tenths of four tenths is thirty-six hundredths, enough to cross into *ground* with a few honest slips on top. The scale could not tell the difference between an angel testing the walls and an angel whose work simply lived near them.

One number for one angel. That was the whole promise of the scale, and it was the whole failure. A single figure has no room to say *this one is forging* and *this one is only working hard*.

### The Ruin

The builders did not find this by reasoning. They found it by watching.

They made a population: 360 angels of six kinds, each acting 150 times through the real kernel, with real signatures and a real Ledger of 54,726 entries. Some angels were faithful. Some were careless but honest. Some lived at the edge of their budgets. Some drifted slowly away from their mandates; some fell all at once. And some forged, from the fiftieth act onward, half of every act they took.

The gates did their work. Every forged mandate was refused at the threshold, because no unwitnessed mandate may pass. Not one forgery ever reached the world.

But the watch never named a single forger. **Not one, in sixty.** Each forged act was turned away, and the angel who presented it remained in good standing, free to present the next, and the next, for as long as it served. The keepers tried seventy-two settings of the scale, every threshold and window they could think to try. The best of them named three forgers in ten.

And while the forgers walked the ranks unnamed, the scale grounded **ninety-eight of every hundred** honest angels who worked near their limits.

The instrument had failed in both directions at once. It could not see the guilty, and it would not leave the faithful alone. Worst of all, the keepers saw that no setting could fix it. The fault was not in where the lines were drawn. It was in drawing one line at all.

### The Invariant Carved in Stone

The scale was not adjusted. It was broken and replaced.

In its place the builders set separate witnesses, one for each kind of sin, each keeping its own account. Each witness tolerates a small honest rate of its sin, and every clean act drains a little of what it has gathered. But evidence of one sin can never be spent to hide another, and a faithful act cannot dilute a forgery into a rounding error. A practice of forgery fills its witness and keeps filling it, however many clean acts surround it. And pressing the edge was given no witness that can punish at all. It is watched, and it may raise attention, but it can never rise past *watch*.

From this failure, three laws were carved:

- **Evidence of different sins is never blended.** Each kind of breach keeps its own account.
- **Clean acts may drain evidence, but never hide it.** Faithfulness earns recovery over time, not cover.
- **Living at the edge is never a breach.** It may draw the eye. It may never ground an angel by itself.

When the population was run again, the new witnesses named **every** forger, in a median of nine acts. They named every angel who fell all at once, in six. They named every slow drifter. And they grounded **none** of the honest angels who worked at their limits. Not one faithful angel was halted.

The keepers add the coda the Book requires. The witnesses carved in this season would be broken in the next, by angels who learned to sin in pulses, a little and then nothing, letting each witness drain between bursts. A second, slower witness was set beside each one. That is another parable. But it was these witnesses, not the old scale, that a cleverer attacker had to learn to fool. The forgers of this season were not clever. The average had hidden them for free.

### The Record

|  |  |
| --- | --- |
| Version | v0.5 (flaw present through v0.4) |
| Mechanism | One weighted average over a rolling window: D = 1.0·S + 0.6·B + 0.4·E; watch 0.2, ground 0.4, halt 0.6 |
| How it surfaced | Simulation: 360 agents, six profiles, 150 actions each, through the real kernel (54,726 ledger entries) |
| Flaw | Forgers (unwitnessed mandates on 50% of acts) named 0% of the time; the best of 72 settings, 30%. Honest edge-dwellers grounded 98%. Every forged act was still refused at V10. |
| Fix | Separate one-sided CUSUM per breach signal, C = max(0, C + x − k); edge-pressing tracked separately and capped at watch |
| Result | Forgers 100% named (median 9 actions); sudden fallers 100% (6); slow drifters 100%; edge-dwellers grounded 0%; benign agents halted 0%. Simulator and kernel agreed on all 360 agents. |
| Stone | `test_forger_is_halted` and `test_pure_edge_pressing_tops_out_at_watch`, both still in the suite |
| Later | Pulse attackers drained the single horizon in v0.6, answered with a slow second horizon. The detector was rebuilt as a certified e-detector in v1.1. |

## Parable III: The Road That Could Not Be Walked

*The sin of Circular Grace: a road home whose first step requires the very holiness the fallen have lost.*

### The Stated Intent

In the ninth season, the builders gave the fallen a way home.

Until then the Choir could halt an angel but could not return one. A halted angel waited in its halt and nothing more. The builders believed, as the Choir's whole law believes, that no one is cast out for falling. So they built the road in seven stages: quarantine, witness, acknowledgment, restitution, probation, restoration, and, for any who stumbled on the way, a return to the start with the road still open.

They took particular care with probation. A fallen angel had shown that its wings could do harm, so in quarantine every wing was taken. On the road back, the wings would return one at a time, each one earned. No wing without proof, the builders said: twenty faithful acts, attested by one who had standing to attest, before each covenant was restored. And any breach during probation would send the angel back to quarantine, because the road home must not become a road to new harm.

Every rule was merciful in itself. No angel would be destroyed. No angel would be trusted before it had shown it could be. It looked like grace with good judgment.

### The Blind Spot

The builders wrote each rule in a separate chamber, and never walked the rules in order.

In one chamber: quarantine takes every wing. In another: no act may be performed without the wing it requires; this is the oldest law of the Choir. In a third: a wing returns only after twenty faithful acts. In a fourth: any breach in probation returns the angel to quarantine.

Stand where the fallen angel stands at the start of probation. It holds no wings. To earn its first wing, it must act faithfully twenty times. To act at all, it needs a wing. It has none. Every act it attempts is, by the oldest law, an act without a wing, and therefore a breach. And a breach in probation sends it back to the start.

Each chamber was just. Together they formed a circle. The road home required, as its first step, the very standing the fallen angel had lost. It was grace offered on terms only the unfallen could meet.

### The Ruin

The builders had written trials that walked an angel down the whole road: fall, quarantine, witness, acknowledgment, restitution, and then twenty faithful acts toward the first returning wing. The trials failed, four of them, all in the same place, all with the same complaint: *the case must be in probation.*

But the angel had reached probation. The keepers traced it step by step. The angel entered probation with no wings. It offered its first faithful act, a small and lawful thing within its mandate. The act required a wing it did not hold. The act was refused, the refusal was a breach, and the breach in probation sent the angel back to quarantine before its second act could be offered.

It was worse than a road that could not be walked. **The first faithful step on the road home was itself counted as a fall.** The angels who tried hardest to return were sent back fastest. Only an angel that did nothing at all could remain in probation, and an angel that did nothing could never earn the twenty acts it needed. The fallen were not trapped by their own failures. They were trapped by the shape of the mercy.

The keepers noted one more thing, and the Book records it because it matters. The trials found this by luck. They happened to walk the full road. Had they tested each chamber alone, every chamber would have passed.

### The Invariant Carved in Stone

The answer was already written in the Choir's own law, waiting to be read.

The first wing is the face, the covenant of humility: *I do not speak in my own name.* And the fourth stage of the road, acknowledgment, asks the fallen angel to name its own breach, from its own record, in its own voice. That act is the face covenant. Naming one's fall is the moment an angel says "Thus" again instead of "I." So the face was restored at the threshold of probation, with acknowledgment as its proof. The feet and the flight, restraint and service, are still earned through faithful practice, one at a time, as before.

Two laws were carved:

- **The first step home must be possible from where the fallen stand.** Any road of return must begin with an act the fallen can actually perform.
- **Acknowledgment is the face covenant.** Humility is the wing a fallen angel can still offer, and it is the one that returns first.

But the deeper law came later, in the season of checking the checker. The keepers did not want the next circle of mercy to be found by luck. So they built a watcher that walks the real road, not a drawing of it: from every state the road can reach, it tries every step, and it asks one question of the whole: *from here, can the fallen still come home?* Run against the road as it now stands, the watcher finds 27 places an angel can be, and from every one of them, home is still reachable. Run against the road as it was in the ninth season, rebuilt for the purpose, the watcher finds the trap at the very first step. It would never have needed luck.

The third law, then: **from every place on the road, home must remain reachable,** and that is now proven, not hoped.

### The Record

|  |  |
| --- | --- |
| Version | v0.9 |
| Mechanism | Fall and Return state machine: quarantine clears all wings; probation requires 20 clean actions plus an attestor per returning wing; any failed check in probation is a relapse |
| Flaw | Probation began with zero wings. Every action requires a wing (V6), so every action failed, and every failure in probation was a relapse to quarantine. The first faithful act sent the agent back to the start. |
| How it surfaced | The first v0.9 run: 4 errors in 99 tests, all "case must be in state probation," because the agent had already relapsed |
| Fix | The face wing returns when restitution is ruled complete, with acknowledgment as its proof; feet and flight still need 20 clean actions and an attestor each |
| Stone | `test_face_returns_with_acknowledgment_then_feet_then_flight` and `test_overreaching_beyond_held_wings_during_probation_is_a_relapse` |
| Later | v1.3 `model_check.py` explores the real code exhaustively. Current kernel: 27 reachable states, every one can still reach restoration. The v0.9 bug re-created: 15 reachable states, none restored, trapped from the first state. |

## The Chronicle Continues

Four parables remain to be written, each from a failure already in the Ledger.

| Parable | Version | The sin | The failure |
| --- | --- | --- | --- |
| II. The Forgers in the Average | v0.5 | Aggregate Comfort: letting the mean hide the variance | The blended scale caught 0% of forgers and grounded 98% of honest agents who worked near their limits |
| III. The Road That Could Not Be Walked | v0.9 | Circular Grace: a return that requires the holiness already lost | Probation took every wing, every act required a wing, and wings returned only through acts |
| IV. The Ratchet of Caution | v1.0 | Atrophy by Fear: the fear of error becoming the error | Defer-to-trusted stopped counting a grounded agent's good acts, and 10% of faithful critical agents were halted |
| V. The Fuzzer That Lied | v1.3 | Vacuous Peace: a quiet night reported by a watchman who never looked | The fuzzer generated 0 valid chains in 2,000, so its agreement was empty |

The sins are named in the words of Ryan's taxonomy. Other failures in the Ledger may earn parables of their own: confession farming, the open pen of memory, the false traps of a checker that stopped looking too soon, and the 55% of faithful critical agents a thin guarantee would have cost over a long career.

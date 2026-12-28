# NOESIS expedition 001: Closed ears

*How a reasonable mind goes silent, and what brings it back. Exploratory. CANDIDATE.*

## The question

In R012 an agent that judged its source worthless stopped listening, and so could never learn that the source had improved. Where else does this shape occur? And if one mind cannot reopen itself, can others open it?

## What is already known

The effect has a name. Denrell and March (2001) called it the **hot stove effect**: errors that overrate an option get corrected, because we go back to it, while errors that underrate it do not, because we stay away. It has been used to explain cautious executives and prejudice between groups. Later work (Denrell and Le Mens) argues that even a rational learner can show the bias. Economists have studied related cases in which it is *optimal* to stop learning. I read abstracts and summaries, not the full papers.

So neither the trap nor its cure by continued sampling is new. What I had not seen discussed, and may simply not have found, is the comparison below.

## The test

Groups of five agents faced one changing source. Each might overhear, for free, the signals bought by one other member. We varied how often, and whether one member was a "steady listener", who always samples to the same extent and never learns.

| Chance of overhearing each round | All five are learners: loss | One steady listener: loss of the other four |
|---:|---:|---:|
| 0 | 0.484 | 0.483 |
| 5% | 0.478 | 0.315 |
| 20% | 0.471 | 0.254 |
| 100% | 0.470 | 0.228 |

(80 groups per row; standard errors at most 0.0053. Guessing blindly costs 0.5. The steady listener's own loss is 0.234.)

**Two results.**

1. *Sharing among like minds does almost nothing.* Agents who share everything are silent 92% of the time, against 96% for those who share nothing.
2. *One steady listener rescues the group.* At one round in twenty, more than half of the recoverable loss is recovered.

## Why

Overhearing passes on evidence, and a silent agent has none to pass. Agents with the same rule and the same source fall silent at about the same time, for the same reason. After that the group is closed in just the sense of the theorem `closed_ear`: every member attends only if attending seems worthwhile, and no one's view can change.

The steady listener is not better informed. It is *differently governed*. Its attention does not depend on its opinion.

## Where else to look

These are suggestions, not findings.

- **Avoidance.** Someone bitten by a dog avoids dogs and never learns that most do not bite. The feared thing cannot defend itself, since the fear prevents the meeting.
- **Science.** A field that has concluded that a line of research is barren stops funding it. Rare eccentrics who go on may be doing for the field what the steady listener does, *even if most of them are wrong*.
- **Testimony.** A group whose word is not trusted is not asked, and so has no occasion to show that it may be trusted. Here the injustice is not only in the first judgment. It lies in the silence, which keeps the judgment looking correct.
- **Contemplative rule.** Monastic hours are kept whether or not one feels anything. Defenders say that the feeling is not the point. The model suggests one thing they could mean: *a practice that does not depend on its seeming worthwhile is the only kind that can outlast a wrong conclusion that it is not.*

The last is the connection I did not expect. Faithfulness and learning are usually set in opposition. Here the one turns out to be a condition of the other.

## Against this

- **The steady listener is protected.** In the model its persistence costs little. In life the source may do harm, and persistence may be ruinous.
- **It works because the source sometimes recovers.** Where a source is worthless for good, the steady listener is a fool, and nothing in the model tells it so. Even here it does worse than a repaired learner (R012B: 0.221 against 0.227, in a separate run).
- **The learners are simple.** A learner that knew the source could change would go back to check. That is just what the repair does. The point stands only for minds that do not know this about themselves, which I take to be common.
- **It was exploratory.** One design, one set of seeds, no hypotheses fixed beforehand.

## What next

Vary the *number* of steady listeners and the harm a bad source does. The interesting question is whether there is a best proportion, and whether a community would ever choose it, given that at each moment its steady listeners look like its least reasonable members.

*Script:* `tools/noesis_closed_ears.py`. *Data:* `closed_ears.json`.
*Reference:* J. Denrell and J. G. March, "Adaptation as Information Restriction: The Hot Stove Effect", *Organization Science* 12(5), 2001, 523–538.

---

*Note added 28 December 2026. The text above is unchanged. After it was written I found earlier work that covers part of its ground. Kevin Zollman (2007) showed that a community that communicates less can reach the truth more reliably, because it does not settle too soon, and Rosenstock, Bruner and O'Connor later showed how limited the conditions for this are. Daniel Sgroi (2002) studied how a few "guinea pigs" who must try the unproven option help everyone who follows them. The expedition's persistent listeners are close relatives of both. It should be read as a rediscovery with different emphasis. Later work: `research/epistemic-reachability/`.*

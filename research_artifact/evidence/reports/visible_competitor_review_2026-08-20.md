# Visible competitor trail: evidence review

Date: 2026-08-20 09:37 CEST (07:37 UTC)  
Scope: the official Learn2Design GitHub issue tracker and anonymously accessible
Codabench competition APIs.  
Confidence boundary: this is a review of **publicly revealed activity**, not a
leaderboard or a measurement of competitor capability.

## Current public state

The anonymous competition endpoint reported **44 participants** and **48 total
submissions** at the verification time. The public leaderboard endpoint returned
an empty `submissions` array. Round 1 is still the current phase and ends at
2026-08-27 11:59 UTC, which is 2026-08-26 23:59 AoE.

Sources: [competition API](https://submit.learn2design2026.com/api/competitions/4/),
[public leaderboard API](https://submit.learn2design2026.com/api/leaderboards/4/).

This means there is currently **no public score evidence** with which to compare
algorithms or rank entrants. Submission volume also cannot identify which
methods were submitted, which submissions passed the five-minute check, or who
will score well on the ten hidden four-hour runs.

## What named issue authors actually revealed

### Pranay Vandanapu (`pranay172`)

**Direct evidence.** Pranay opened issue 5 because the released 30k corpus is
keyed by topology string and he wanted a supported way to use that string for
dataset lookup, warm starts, or topology-dependent initialization. He identified
that `dfbench` 0.3.2 exposed only private access to the wrapped problem and asked
for a public accessor. The organizer then released `dfbench` 0.3.3 with
`objective.problem_spec` and explicitly permitted reading it before logging for
warm starts or topology-dependent model initialization. Private `_problem`
access remains prohibited.

Source: [issue 5 and organizer resolution](https://github.com/artificial-scientist-lab/Learn2Design-2026/issues/5).

**Bounded inference.** This is credible evidence that Pranay was actively
considering a topology-keyed initialization strategy. It is **not** evidence
that he implemented one, used exact lookup rather than learned similarity,
combined it with resets, obtained any measured gain, or submitted it. The issue
reveals the strategic direction, not performance.

### Gabriele Karra (`gabrielekarra`)

**Direct evidence.** Gabriele opened issue 7 after finding a 12-hour deadline
discrepancy and round-3 configuration values that looked like defaults: a
600-second time limit, visible output, and an inconsistent phase label. The
organizers standardized deadlines to AoE and updated the defaults and labels.

Source: [issue 7 and organizer replies](https://github.com/artificial-scientist-lab/Learn2Design-2026/issues/7).

**Bounded inference.** The report shows careful competition-configuration and
deadline auditing. It reveals no optimizer, initialization method, experiment,
submission result, or topology-aware mechanism, so it cannot support an
algorithmic comparison.

### Nkosi / `thrifts-za`

**Direct evidence.** `thrifts-za` opened issue 4 after submission 31 had remained
in `Submitting` for about 19 hours while the leaderboard was empty. The report
correctly separated participant-visible symptoms, API behavior, queue questions,
and the `Force_Last` deadline consequence. The organizer explained that the
current check is a manual compilation plus five-minute run, and that full
evaluations begin only after the phase deadline.

Source: [issue 4 and organizer reply](https://github.com/artificial-scientist-lab/Learn2Design-2026/issues/4).

**Bounded inference.** This demonstrates operational attention but reveals no
method or score. It cannot be used to estimate competitive performance.

## The rest of the visible issue trail

The remaining public issues concern Sebastian's unresolved strict pre-clock
ordering question, A100 VRAM, country eligibility, and where to find submission
instructions. They add no public evidence about another entrant's optimizer or
results.

Sources: [all official issues](https://github.com/artificial-scientist-lab/Learn2Design-2026/issues),
[strict pre-clock issue 6](https://github.com/artificial-scientist-lab/Learn2Design-2026/issues/6),
[A100 issue 3](https://github.com/artificial-scientist-lab/Learn2Design-2026/issues/3),
[eligibility issue 2](https://github.com/artificial-scientist-lab/Learn2Design-2026/issues/2),
[submission issue 1](https://github.com/artificial-scientist-lab/Learn2Design-2026/issues/1).

## Decision-useful conclusion

The only publicly visible competitor mechanism is Pranay's interest in
topology-keyed warm starts or initialization. That is strategically relevant
because the organizers changed the official interface specifically to support
the use case. It should be treated as evidence that topology awareness is an
obvious competitive axis, not as evidence that any competitor has solved it.

Nothing public currently supports claims that one named entrant is ahead of
another, that topology-aware initialization beats Adam or archive resets, or
that a particular approach has transferred to the official four-hour hidden
benchmark. Those questions still require local paired experiments and, later,
the official leaderboard.

## Verification record

- Queried all seven official issues, including complete bodies and organizer
  comments, with GitHub's authenticated API through `gh`.
- Queried the public Codabench competition endpoint anonymously and observed
  `participants_count = 44`, `submissions_count = 48`.
- Queried the public leaderboard endpoint anonymously and observed
  `{\"submissions\": []}`.
- The Codabench administrative results export returned HTTP 403 anonymously;
  no private or organizer-only result was used.

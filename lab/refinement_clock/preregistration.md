# EXP122: authorized refinement x correction-clock interaction

September15user explicitly requests another autonomous two-lane48h campaign.
Hypothesis: fixed donor refinement and mixed correction ages need not compose;
native correction clocks after the same refinement may improve mean4h loss.
This is a missing interaction control, not a general optimizer sweep or a
claim that the intervention cures numerical variability.

R=EXP121 fixed64x24refinement then mixed8+8clocks.
F=identical fixed64x24refinement then native correction clocks.
N=complete attributed native recipe, S=exact213mixed-clock recipe.
Keep1536refinement evaluations, lr0.2, screen1024, selected16, native schedule,
donor corpus, clipping and hardware lane unchanged. All arms retain nominal4h
budget; diagnostics0/1terminate externally at10minutes.
No reserved seeds1000001–1000005, portal upload or historical source edits.

## Schedule

| Block | Scored time per lane | Lane A | Lane B | Topology |
|---|---|---|---|---|
|0|10min|R|R|402 diagnostic|
|1|10min|F|F|402 diagnostic|
|2|4h|R|R|402 repeat|
|3|4h|F|F|402 repeat|
|4|4h|F|R|405 fresh|
|5|4h|R|F|406 fresh|
|6|4h|F|S|405|
|7|4h|S|F|406|
|8|4h|F|N|405|
|9|4h|N|F|406|
|10|4h|F|R|407 fresh, conditional|
|11|4h|S|F|407, conditional|
|12|4h|F|N|407, conditional|

402optimizer130101 intentionally reuses EXP121 for diagnosis, not fresh evidence.
405/406/407optimizer and proposal seeds150101/150102/150103 respectively.
Average all three F outcomes per fresh topology, never select the best repeat.
Report contemporaneous paired deltas secondarily.407is a gated development
extension, not reserved independent confirmation. Local uncompressed-history
audit includes EXP121. Compute-node zero-evaluation metadata/corpus checks
require distinct bases and no historical topology/base or ZIPcorpus collision.
No automatic replacement seed on collision.

## Gates

At block1require identical initial base, screen and refinement-input identities,
24steps/1536points/chunk8, two gradient calls captured, Fmean refinement time
<=1.10R. Numerical output inequality is a measured diagnostic, not itself an
infrastructure failure. Contract/overhead failure ends the campaign.
Blocks2/3quantify simultaneous same-seed4h variability without cherry-picking.
At block9average F's three repeats separately on405and406. Continue to407only
if mean F-minus-R<=-0.01, F-minus-N<=0, F-minus-S<=0, each max topology harm<=0.15.
Missing/nonfinite outcomes fail. Otherwise stop; no replacement candidate.
No45min candidate rejection: prior history demonstrates horizon reversals.
Final eligibility requires3topology mean F-minus-each-control<=-0.02,
all leave-one-topology-out means<=0, max harm<=0.15, F402repeat spread<=0.05
and each fresh Fthree-repeat spread<=0.05. High spread withholds promotion,
not evidence deletion. Passing never authorizes an upload or hidden-panel claim.

## Runtime and authority

One2A100Slurm allocation47h55 plus1GPU5min smoke, <=95.916667allocatedGPUh.
Positive path88.666667scoredGPUh;7.25GPUh remain for setup/transition overhead.
Only admit a full block if its duration+1500seconds remain. Probe and scored
processes exit between arms. Retain raw traces, screen/start/refinement arrays,
first two gradient-call arrays, source/base/fork/runtime hashes and event times.
All arms share observation hooks; official H100transfer is not assumed.
Exact SSHmlcloud-galvani, clustergalvani, usergfh527, accountgehler,
partitiona100-galvani,QOSnormal. Require118/120/121exact jobs terminal first.
Keep their pending evidence/accounting reservations and all roots; append122only.
Use held-submit controller and unique nonce. Failure stops without retry.
On-cluster coordinator owns both lanes and gates; heartbeat/SSHnot required.
Actual start is ASAP after preparation and queue admission, not guaranteed.

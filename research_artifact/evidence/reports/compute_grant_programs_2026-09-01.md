# Compute-credit programs relevant to Learn2Design

**Checked:** 2026-09-01
**Scope:** Public, first-party program pages and the application forms they link.
“Open” below means a public application or interest form is currently served; it
does not imply approval or accelerator capacity. No application was submitted and
no cloud resource or account was touched.

## Decision

1. **Lambda Research Grant is the best direct application now.** It accepts
   independent researchers, has a live application, funds Lambda On-Demand
   Instances up to `$5,000`, and asks for exactly the evidence Learn2Design can
   provide: problem, novelty, GPU need, achievements, roadmap, and publishing
   plan. Apply only when the next preregistered GPU campaign and a
   competition-compatible publication timeline are concrete.
2. **Google Cloud Research Credits are worth pursuing through an eligible PI.**
   Germany is supported and the program is rolling, but Master's and other
   non-PhD students cannot apply directly. Credits also do not guarantee the
   exact NVIDIA SKU or quota needed for a matched transfer gate.
3. **TRC is open but is not a substitute for NVIDIA evidence.** It is useful only
   for a separately isolated, TPU-compatible JAX lane such as surrogate training
   or instance-independent analysis. The current Learn2Design evidence contract
   is tied to matched A40/A100/H100 CUDA runtimes.
4. **Modal Academics and Strong Compute are closed.** Their public pages still
   advertise benefits, but the forms/pages explicitly say no grant applications
   are being accepted. Do not spend application effort on them now.

## Current comparison

| Program | Accepting on 2026-09-01? | Published eligibility | Value / allowed use | Cadence and application |
|---|---|---|---|---|
| **Google Cloud Research Credits** | **Yes.** The full application form is live and Google says applications are accepted on an ongoing basis. | Faculty, PhD students, postdoctoral researchers, and nonprofit-lab researchers at accredited academic or eligible nonprofit research institutions in approved countries. Germany is listed. For-profit institutions are excluded. **Master's students are explicitly ineligible; undergraduates are not an eligible category.** | Up to `$5,000` once for faculty, postdocs, and nonprofit-lab researchers; up to `$1,000` per year for PhD students. Most Google Cloud compute, storage, and data-analysis services; not Maps, support packages, cryptocurrency mining, commercial use, or work outside the proposal. Credits expire after 365 days. | Rolling; Google says review normally takes 6–8 weeks. [Application](https://edu.google.com/intl/ALL_us/programs/credits/research/), [eligibility and countries](https://support.google.com/google-cloud-higher-ed/answer/10324705), [application rules](https://support.google.com/google-cloud-higher-ed/answer/10724468), [uses and award values](https://support.google.com/google-cloud-higher-ed/answer/10723679). |
| **Google TPU Research Cloud (TRC)** | **Yes, as an interest/application flow.** Google says anyone may express interest and approved invitations are issued on a rolling basis. | No degree, institutional-affiliation, or country restriction is published. Google explicitly addresses researchers and students worldwide; its TPU pricing page also names students, tinkerers, artists, and entrepreneurs. Participants must openly share the resulting research, provide feedback, follow Google's AI Principles, and accept the terms. | Temporary free Cloud TPU quota from a pool of 1,000+ TPU devices. TensorFlow, PyTorch, Julia, and JAX are supported. Driver VMs and Cloud Storage are **not** free, and TRC quota is not compatible with Vertex AI workflows. The public page does not promise a fixed dollar value, TPU generation, chip count, or duration. | Rolling approval; no deadline published. [Program and interest link](https://sites.research.google/trc/about/), [FAQ](https://sites.research.google/trc/faq/), [interest form](https://forms.gle/uwWjUewyxZ5okL3W7), [current Google Research listing](https://research.google/resources/). |
| **Modal for Academics** | **No.** The embedded form says Modal is not currently running a credit-grant program; it is only a mailing-list signup for future calls. | When calls reopen, the form says they are for researchers from eligible institutions submitting to selected AI/ML conferences: ICLR, ICML, and NeurIPS. Modal's pricing page more broadly says “graduate students, labs, and researchers.” No country list, definition of eligible institution, or separate rules for Master's, PhD, faculty, or undergraduates are published. | The landing page advertises **up to `$10,000`** in Modal credits, including B200/H100-backed workloads and research support. Those are advertised program benefits, not an award currently available. | No current deadline because no call is open. Join the mailing list at the provider-operated form: [program page](https://modal.com/academics), [mailing-list form](https://modal.fillout.com/t/2czD8LNaiJus), [pricing eligibility wording](https://modal.com/pricing). |
| **Lambda Research Grant** | **Yes.** Lambda's current research page links a live grant application; its 2026 research posts continue to direct independent researchers and labs to it. | “Qualifying researchers,” independent researchers, and research groups/labs are named. The form asks for a company/group but publishes **no degree, academic-affiliation, country, or career-stage restriction**. Master's students and undergraduates are therefore not expressly excluded, but selection remains discretionary. | Up to `$5,000` in credits for Lambda **On-Demand Instances**, with selected work potentially showcased by Lambda. The form asks applicants to quantify needs at the scale of 100, 1,000, or 10,000 H100 hours and to give a roadmap and publication/open-source plan; this question does not raise the published `$5,000` cap. | Live application; no deadline or review cadence is published. [Research program](https://lambda.ai/research), [application](https://form.typeform.com/to/Wn8YWMIj), [independent-researcher wording](https://lambda.ai/blog/iclr-2026-12-papers), [research-group expansion](https://lambda.ai/blog/lambda-at-cvpr-2026). |
| **Strong Compute Research Grants** | **No.** The current provider page says the call is closed and no new proposals are accepted. | The closed call was open to individuals and organizations. No degree, institutional-affiliation, or geography restriction is stated. Required outputs were a public demonstration, public code plus at least sample data, and a goal to publish within three months. | Closed-call terms were `$2,500–$25,000` in Strong Compute credits: up to 100×24 GB Ampere GPUs, shared cycling-cluster time for 5–50% of a day over three months, dedicated single-GPU machines, and roughly 1 TB storage per researcher. The stack required PyTorch/`torch run` and Strong Compute cycling utilities. | Closed; there is no application deadline or waitlist. [Current program page](https://strongcompute.com/research-grants). |

## Screenshot claims: verified, stale, or unsupported

- **Google Cloud:** The `$5,000` faculty/postdoc and `$1,000` PhD amounts are
  current. The screenshot omits nonprofit-lab researchers, the approved-country
  requirement, and the explicit Master's exclusion.
- **TRC:** Free Cloud TPU access and JAX/PyTorch support are current. “Best suited
  for JAX or PyTorch XLA” is not an official eligibility rule or provider claim;
  Google also supports TensorFlow and Julia. TPU access is free, but the required
  VM/storage services can cost money.
- **Modal:** The up-to-`$10,000`, H100, and B200 benefits remain advertised, but
  presenting them as currently unlockable is stale. The current form is an email
  collector, not an award application.
- **Lambda:** The program is active, but the current cap is **up to `$5,000`**.
  “Low-friction” is subjective, and the grant page promises credits for Lambda
  Instances, not ownership of hardware or guaranteed hands-on research support.
- **Strong Compute:** `$2,500–$25,000` describes the prior call accurately, but
  the call is now closed. The current provider page must override older posts or
  partner pages that quote other ranges.

## Learn2Design fit and application boundary

Learn2Design is a JAX/CUDA optimization campaign whose next useful evidence must
be matched across exact A40/A100/H100 runtimes. Its Round 1 submission scored
`0.885837` (rank 31/43), and EXP-075 stopped the parallel-8 family after a failed
bounded-harm and exact-repeat gate. No experiment is currently live
([current status](../../../STATUS.md), [research narrative](../../PAPER.md)).
Official runs use ten hidden topologies with four scored hours each and no
network access inside the evaluator
([submission contract](../../../docs/submission.md),
[scoring](../../../docs/scoring.md)).

That makes the programs materially different:

- **Lambda:** strongest fit for a future sealed, preregistered A100/H100 campaign.
  The existing artifact gives a credible negative-results story, exact runtime
  provenance, and a reproducibility roadmap. The proposal should request a
  bounded number of GPU hours tied to one frozen gate, not “more compute.” The
  publishing plan must respect the competition's private-submission window; do
  not promise immediate disclosure of a live submission method.
- **Google Cloud credits:** technically viable for GPU experiments if an eligible
  faculty/PhD/postdoc applicant owns the proposal and Google grants the required
  quota. If the intended applicant is a Master's student, the correct route is an
  eligible university PI rather than a direct application.
- **TRC:** JAX support alone does not establish scientific transfer. A TPU result
  cannot replace the CUDA ranking-transfer gate. Use it only for a hypothesis
  whose output is explicitly instance-independent or for a pretraining artifact
  later validated on the reference NVIDIA runtime.
- **Modal:** even after reopening, the current eligibility wording targets
  ICLR/ICML/NeurIPS submissions. Learn2Design is presently a competition project,
  so fit would require a genuine conference-paper plan, not relabeling it.
- **Strong Compute:** its alternative-optimizer theme fits the research topic,
  but the 24 GB shared cycling cluster, PyTorch requirement, and interrupted
  timeslices conflict with the current four-hour, JAX/CUDA, exact-runtime evidence
  contract. Closure is decisive in any case.

The repo's existing provider audit also found Lambda's ordinary paid A100 product
to have an eight-GPU minimum while a one-GPU H100 is available; any grant plan
must therefore verify the exact grant-visible SKU before treating the credit as
usable ([provider audit](gpu_provider_cost_audit_2026-08-31.md)). A credit award
would fund a future approved campaign; it does not itself authorize a launch.

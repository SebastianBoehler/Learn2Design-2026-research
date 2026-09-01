# Learn2Design GPU-provider cost audit

**Date:** 2026-08-31  
**Price snapshot:** 2026-08-31T16:12:12Z  
**Scope:** one-GPU, non-interruptible, four-hour JAX/CUDA experiments using exact
A40 48 GB, A100 80 GB, or H100 80 GB hardware. No account, authenticated offer,
or resource was accessed; no provider state was changed.

## Decision

**Keep RunPod as the validated fallback, but qualify one verified Vast.ai
on-demand A100 SXM4 before buying the Round 2 campaign.** An unauthenticated query
to Vast's official offer endpoint at the snapshot time returned a rentable,
verified one-GPU A100 SXM4 80 GB offer at `$0.9467/h` compute and `$0.9570/h`
including 20 GB disk, with reliability `0.9939745`. It also returned a verified
A100 PCIe 80 GB at `$1.0056/h` total. These are expiring marketplace
observations, not guaranteed future quotes; max duration, bandwidth, driver,
tax, and final checkout total still require a pre-purchase gate
([search schema](https://docs.vast.ai/api-reference/search/search-offers),
[pricing](https://docs.vast.ai/guides/instances/pricing)).

At that observed rate, one four-hour SXM4 arm is `$3.83`, a paired topology is
`$7.66`, and 80 GPU-hours are `$76.56`, about 40% below RunPod A100 SXM.
TensorDock and Thunder Compute also publish cheap leads, but TensorDock's pages
conflict and Thunder does not identify the A100 socket or production-mode total.

RunPod's current public Pod list remains internally clear: A40 48 GB `$0.44/h`,
A100 PCIe 80 GB `$1.39/h`, A100 SXM 80 GB `$1.59/h`, H100 PCIe `$2.89/h`, and
H100 SXM `$3.29/h`, with per-second pricing. Persistent storage starts at
`$0.05/GB-month` ([RunPod pricing](https://www.runpod.io/pricing)). The cheaper
RunPod A100 PCIe is useful for a transfer experiment, but it is not automatically
equivalent to the campaign's measured A100-SXM4 control.

For this LU-dominated workload, GPU model, socket, power limit, host CPU, driver,
CUDA/JAX stack, and wall-clock throughput can change how many evaluations fit in
four hours. A cheaper offer is scientific infrastructure only after a matched
trace and ranking-transfer gate; price alone cannot authorize it.

## Comparable public offers

Prices are USD per GPU-hour before tax. `From` and marketplace prices are not
availability guarantees. The 80-GPU-hour column is the raw compute cost of ten
topologies, two arms, four hours each; it excludes setup, storage, and failures.

| Provider / exact product | Public on-demand price | 80 GPU-h | Billing and access | Reliability / hidden-cost boundary | Round 2 fit |
|---|---:|---:|---|---|---|
| **RunPod Secure Pod**: A40 48 / A100 PCIe 80 / A100 SXM 80 / H100 SXM 80 | `$0.44 / $1.39 / $1.59 / $3.29` | A100 SXM `$127.20` | Per second; dedicated Pod, Docker image, SSH; persistent volume and network storage are separate. | Familiar, already integrated and measured. Public reserved clusters, not ordinary Pods, are explicitly SLA-backed. | **Validated fallback and final-fidelity reference.** |
| **Vast.ai verified on-demand**: A100 SXM4 80 / A100 PCIe 80 / H100 PCIe or SXM 80 | Snapshot totals: `$0.9570 / $1.0056 / $2.53–2.67`; no rentable A40 returned | A100 SXM4 `$76.56` | Per second; exclusive Docker GPU, SSH/Jupyter; storage while the instance exists and bandwidth per byte are host-specific. | Observed SXM4 reliability `0.9939745`; filter exact model, verified/datacenter, CUDA, direct port and max duration. Stock and prices move. | **First qualification target.** On-demand only; reject if the final total or parity gate fails. |
| **TensorDock marketplace VM**: A40 48 / A100 SXM4 80 / H100 SXM5 80 | Public surfaces conflict: A40 `$0.35`; A100 `$0.85–1.80`; H100 `$1.99–2.25` | A100 base `$68–144` | Per second/no minimum; KVM VM, SSH, root-level OS control, Docker; CPU/RAM/storage extra. | Independent hosts and variable stock. Core Compute hosts are selected for reliability; downtime compensation is not an uptime SLA. | **Secondary quote target only if a final one-GPU total is `<= $1.05/h`.** |
| **Thunder Compute**: A6000 48 / A100 80 / H100 PCIe 80 | Advertised `$0.35 / $1.09 / $3.20`; A100 socket and mode-specific total undisclosed | A100 floor `$87.20` | Per minute; SSH, CUDA 13 and snapshots; no egress fee. Extra CPU/storage can add cost. | Cheap prototyping mode virtualizes CUDA; production is a standard VM. Nested Docker is experimental. | **Qualification fallback.** Require production mode and exact JAX parity; prototype mode cannot establish evaluator fidelity. |
| **io.net VMaaS**: A40 / A100 80 / H100 PCIe/SXM | April marketing: `$0.85–0.89 / $1.49 / $1.49 / $2.20`; not a current live quote | A100 `$119.20` | VM supports SSH and Ubuntu/CUDA; deployment API uses integer hours and says the first hour is non-refundable. | Official pages conflict on price ranges, per-second versus hourly booking, and egress. Nodes use proof-of-work verification; no decision-grade public current offer was available. | **Too little verified A100 saving to absorb migration risk.** |
| **Akash marketplace**: A100 SXM4 80 / H100 SXM5 80 | Live public API at snapshot: A100 min/median `$1.83/$1.84`; H100 `$2.04/$2.56` | A100 `$146.40` | Container deployment; payment per block (~6 s); console/CLI shell rather than a normal VM requirement; provider-local persistence optional. | Current API showed 64/214 A100 and 17/70 H100 available. Audited-provider badge exists, but persistent data is lost on lease termination/provider migration and may be lost on provider failure. | **H100 cheaper than RunPod; A100 is not. Operational overhead is unjustified here.** |
| **Prime Intellect exchange**: exact current A100/A40 not public; H100 80 advertised | Homepage H100 `$2.43/h`, spot `$0.94/h`; no current public exact A100/A40 quote | Unknown | Aggregates many underlying providers; on-demand credits deducted per minute; VM/images and SSH supported. | Prime states no formal SLA for on-demand instances. Spot is interruptible; underlying provider and socket must be captured. | **Quote aggregator, not yet a cheaper A100 result.** Do not count spot for four-hour evidence. |
| **SaladCloud** | Public self-serve catalog has consumer GPUs only. Secure sales page claims dedicated H100/A100/L40S clusters `<$1/GPU-h`; exact SKU, minimum, and PAYG price undisclosed. | Unknown | Bring-your-own container; ordinary priority tiers can interrupt; Secure is sales-gated rather than a self-serve SSH VM. | Secure page claims isolation, monitoring/failover, and no egress fees, but there is no purchasable one-GPU public quote. | **Potentially cheap, presently non-actionable for a `$100` burst campaign.** |
| **Lambda On-Demand Cloud**: A100 SXM 80 / H100 PCIe 80 / H100 SXM 80 | A100 `$2.79` but only 8-GPU node; H100 `$3.29 / $4.29` at 1 GPU | A100 `$223.20`, plus 8-GPU minimum concurrency | Pay by minute; Linux VM/SSH; no egress fee; persistent filesystem separate. | Central cloud and straightforward environment, but A100 80 cannot be bought as a one-GPU instance. | **Not competitive.** |
| **CoreWeave**: A100 80 / HGX H100 80 | 8-GPU nodes: `$21.60/h` / `$49.24/h` (`$2.70` / `$6.155` per GPU-h) | A100 `$216`, with 8-GPU node | Kubernetes/VM platform; storage priced separately; ingress/egress advertised free. | Enterprise-oriented, resilient infrastructure; minimum node is eight GPUs for these SKUs. | **Wrong granularity and price.** |
| **Fluidstack** | No public hourly A40/A100/H100 SKU | Unknown | Managed Kubernetes or Slurm, sales-led cluster access. | Enterprise/frontier-cluster product with monitoring and health checks; no public one-GPU burst offer. | **Exclude.** |

## First-party operating evidence

- TensorDock describes root-access KVM VMs, Docker on templates, and marketplace
  hosts; Core Compute providers have demonstrated consistent uptime and provide
  network storage and static IPs
  ([product](https://www.tensordock.com/),
  [Core Compute](https://docs.tensordock.com/virtual-machines/introduction-to-core-compute-vms),
  [SSH](https://docs.tensordock.com/virtual-machines/how-to-add-your-ssh-key),
  [downtime policy](https://docs.tensordock.com/legal-information/downtime-compensation)).
- Thunder publishes its hourly floors and minute billing, but separately warns
  that prototyping mode applies CUDA-level virtualization and Docker inside its
  containerized instances is experimental
  ([pricing](https://www.thundercompute.com/pricing),
  [modes](https://www.thundercompute.com/docs/prototyping-mode),
  [Docker](https://www.thundercompute.com/docs/guides/using-docker-on-thundercompute)).
- Vast prices compute, storage, and bandwidth separately, bills actual usage by
  the second, exposes reliability and verified/Secure Cloud filters, and offers
  on-demand, reserved, and interruptible contracts
  ([pricing](https://docs.vast.ai/guides/instances/pricing),
  [offer selection](https://docs.vast.ai/guides/instances/choosing/find-and-rent),
  [API workflow](https://docs.vast.ai/api-reference/hello-world)).
- io.net's VM route exposes GPU/socket/location/storage and SSH-key selection,
  but its deployment API states that the first booked hour is non-refundable
  ([VM guide](https://io.net/docs/guides/clouds/deploy-vm-on-demand),
  [VMaaS API](https://io.net/docs/reference/vmaas/example-deploying-using-APIs),
  [hardware verification](https://io.net/docs/guides/workers/proof-of-work),
  [price article](https://io.net/p/faq-how-much-does-it-cost-to-rent-a-gpu-in-the-cloud)).
- Akash's public pricing table is fed by its public
  [`/v1/gpu-prices`](https://console-api.akash.network/v1/gpu-prices) endpoint.
  Providers bid, leases pay per block, audited badges require a long benchmark,
  container shells are supported, and persistence is provider-local
  ([leases](https://akash.network/docs/learn/core-concepts/providers-leases/),
  [audit](https://akash.network/docs/providers/operations/provider-audit/),
  [shell](https://akash.network/docs/learn/core-concepts/shell-access/),
  [storage](https://akash.network/docs/learn/core-concepts/persistent-storage/)).
- Prime Intellect publishes minute billing and explicitly says it supplies no
  formal on-demand SLA
  ([FAQ](https://docs.primeintellect.ai/faq),
  [public exchange](https://www.primeintellect.ai/)).
- Salad's ordinary price list and priority policy do not expose exact enterprise
  GPU PAYG prices; the `<$1/h` claim belongs to a sales-led Secure product
  ([pricing](https://salad.com/pricing),
  [priority/interruption policy](https://cloud-support.salad.com/article/483-organizations-billing),
  [Secure](https://salad.com/salad-container-engine-secure)).
- Lambda's current rate card gives GPU form factor, instance multiplicity,
  minute billing, and no egress fee
  ([instances](https://lambda.ai/instances)). CoreWeave's current rate card
  lists eight-GPU A100/H100 nodes
  ([pricing](https://coreweave.com/pricing)). Fluidstack documents only its
  managed Kubernetes/Slurm cluster products
  ([docs](https://docs.fluidstack.io/)).

## Cheapest safe qualification

Do not fund a four-hour experiment on a new provider first. Spend at most `$5`
on a two-provider acceptance test:

1. Before purchase, require a Vast **one-GPU A100 SXM4 80 GB**, on-demand,
   rentable, verified with reliability at least `0.99`, and with at least six
   hours of remaining duration. Capture the
   final all-in hourly total including the minimum viable CPU, RAM, disk, IP,
   bandwidth, tax, and any funding minimum. Stop if it exceeds `$1.05/h`.
2. Run the exact same frozen container/source/base/topology/optimizer fingerprints
   on Vast and the established RunPod A100-SXM4 lane. Capture `nvidia-smi
   -q`, GPU UUID/model/socket, power limit and clocks, CPU model, driver, CUDA,
   Python/JAX/JAXlib/package lock, storage, and source/result hashes.
3. After equal warmup, compare batch-1 loss, aux, gradient, Adam updates, feasible
   archive decisions, compile time, and warm eval/s at equal evaluation counts.
   Apply the retrospective's numerical tolerance gate; byte identity is not a
   requirement. Reject on any lifecycle, clock, feasibility, archive, or package
   mismatch.
4. Only after numerical acceptance, run one cheap equal-clock candidate/control
   pair on both providers. Screening transfer requires the same paired sign and
   decision-equivalent magnitude. The final competition-like control remains on
   the A100-SXM4 reference unless this ranking gate passes.

At the observed Vast total, the complete ten-topology, two-arm, four-hour matrix
costs `$76.56` before bandwidth/tax, leaving `$18.44` after a `$5` qualification.
Eight paired four-hour topologies cost `$61.25`, versus `$101.76` on RunPod A100
SXM. This creates room for screens and a reserve inside a hard `$100` campaign,
but only if the observed price, duration, and transfer result persist.

## Budget conclusion

1. **Vast verified on-demand first**, only through the exact-offer and matched
   calibration gate above. Never use interruptible capacity for a four-hour arm.
2. **TensorDock or Thunder production second**, only after an exact all-in quote;
   their headline prices are not yet decision-grade for this workload.
3. **RunPod remains the validated fallback.** Its own A100 PCIe at `$1.39/h` saves only
   `$16` across 80 GPU-hours and requires transfer validation; its A100 SXM lane
   cannot fit the full matrix under `$100`.
4. Do not use spot/preemptible capacity for an indivisible scored arm. Do not use
   H100 merely because Akash, Prime Intellect, or TensorDock lists it cheaply:
   this workload has no matched evidence that its higher useful-evaluation rate
   compensates for price or preserves algorithm ranking.

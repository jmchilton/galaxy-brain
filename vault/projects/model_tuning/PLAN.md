# Model tuning in Galaxy: hackathon plan

Updated 2026-12-29. Build status: [tools lab draft PR #19](https://github.com/galaxyproject/tools-iwc-lab/pull/19), [IWC lab draft PR #45](https://github.com/galaxyproject/iwc-lab/pull/45), and a field-guide outline in isolated checkouts under `work/`. Preprocessing and conversion each passed Galaxy 26.1 Planemo tool tests; the four-step GPU workflow passed its Planemo smoke test, including a second GPU job that stages the trained archive. An independent review found its `--disable-checkpointing` path does not restore trained weights; a positive restoration test is pending. Biological evaluation is planned as a follow-on application; see [[RUN_LOG]].

The wrapper granularity and EC2 deployment route are reviewed in
[[GRANULARITY_REVIEW]] and [[GPU_DEPLOYMENT]].
The proposed cross-model tutorial pathway is in [[PATHWAY_MINDMAP]].

## Goal and first use case

Build a reproducible Galaxy route for fine-tuning a pretrained biological model, then teach it with a field guide. Start with BioNeMo Evo2 1B because Ben Busby's [NVIDIA tutorial](https://docs.nvidia.com/bionemo-framework/latest/main/examples/bionemo-evo2/fine-tuning-tutorial/) supplies a concrete sequence of operations and hardware estimates. Keep this first guide close to NVIDIA's sequence: prepare FASTA, obtain or convert a checkpoint, train on a GPU, inspect loss, and retain the checkpoint. The learner question is: **Can I adapt the Evo2 1B checkpoint on my available GPU and preserve a usable checkpoint in Galaxy?**

Scoring variants, comparing measured effects, and choosing whether further tuning is useful belong to subsequent application guides in the pathway. The [NVIDIA BRCA1 scoring tutorial](https://docs.nvidia.com/bionemo-framework/latest/main/examples/bionemo-evo2/zeroshot_brca1/) is the nearest follow-on because it can consume the saved Evo2 checkpoint. Fine-tuning on unlabelled FASTA does not by itself train a variant-effect classifier or prove improved biology. The yeast reference FASTA used in the infrastructure spike is a reproducible technical fixture; it should not be presented as a BRCA1 adaptation dataset.

The first milestone is a working, recorded *small demonstration* of the Galaxy path. Do not present a short training run as recovery of BF16 accuracy: NVIDIA says its roughly one-hour example is insufficient for that result. The guide can teach how to inspect a validation-loss trace and a portable checkpoint while clearly deferring biological performance to the BRCA1 and later application guides.

## Existing material and gap

The [Galaxy Training Network machine-learning pathway](https://training.galaxyproject.org/training-material/learning-pathways/machine-learning.html) already includes protein-model fine-tuning. Its [genomics LLM pathway](https://training.galaxyproject.org/training-material/learning-pathways/ml-using-python.html) covers DNA pretraining, classification, zero-shot variant analysis, and generation. This project should teach the distinct Galaxy workflow of preparing genome FASTA for BioNeMo, converting a pretrained Evo2 checkpoint, running GPU fine-tuning, inspecting loss, and saving a reusable artifact. Link to existing GTN lessons for general concepts rather than repeating them; map biological applications as later pathway guides.

## Deliverables and homes

1. Tested Galaxy wrappers in [galaxyproject/tools-iwc-lab](https://github.com/galaxyproject/tools-iwc-lab): start with Evo2 FASTA preprocessing, checkpoint conversion, and training. A scoring/evaluation wrapper is a candidate for the follow-on BRCA1 application. Pin BioNeMo/container versions and record model and data sources.
2. A runnable workflow and tests in [galaxyproject/iwc-lab](https://github.com/galaxyproject/iwc-lab). Keep inputs explicit and outputs portable: processed data, run metrics, checkpoint, and a positive checkpoint restoration check. Biological evaluation belongs to a subsequent application workflow. The lab's README says this repository's merged workflows deploy to an experimental catalog; that is not a public-server installation.
3. A draft field guide in [galaxy-field-guides](https://github.com/jmchilton/galaxy-field-guides), with an outline, real Galaxy run, checks against Galaxy history, independent reader run, and reviews. Its repository requires a human approver before a guide can be marked finished.
4. A concise deployment recipe for the GPU-backed Galaxy destination used at the hackathon, including container access, storage for large checkpoints, and a compute budget. Keep cloud account identifiers and credentials out of public files.

## First vertical slice

| Order | Work                                                                                                                                                                 | Evidence that it is done                                                                                     |
| ----- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| 1     | Inventory existing Evo2/BioNeMo wrappers, lab repository conventions, and available GPU destinations. Identify the BioNeMo release and container used for the spike. | Versions, URLs, and a short gap list recorded here.                                                          |
| 2     | Prove that Galaxy can run one GPU job in the target environment and retain a small directory-shaped output.                                                          | Job record, GPU details, and retrievable output in a disposable history.                                     |
| 3     | Wrap FASTA preprocessing with tiny synthetic FASTA containing at least three records; test train/validation/test artifacts and bad-input behavior without GPU.       | Tool tests plus inspected `.bin`/`.idx` outputs.                                                             |
| 4     | Wrap checkpoint conversion and training on a GPU. Begin with a smoke run, then a bounded demonstration run using public data.                                        | Pinned commands, successful tool tests, logs/metrics, and retrievable checkpoint.                            |
| 5     | Make the workflow and test it from fresh inputs. Inspect loss and reload the saved checkpoint; keep biological claims for a follow-on task.                          | Workflow test, output checks, and a second job that opens the checkpoint.                                     |
| 6     | Draft and run the guide through the field-guides process.                                                                                                            | Outline, exploratory run, page, state checks, replay, literal run, and reviews attached to the page version. |

The Galaxy GPU path and workflow smoke test, including a second job consuming the saved checkpoint, have passed on the project L40S. The next gate for this guide is a reader-facing server and guide run. A held-out biological evaluation belongs to the next application guide. The cloud credit balance remains unavailable through the CLI; do not put the account number in this project.

## Interfaces to settle during the spike

- **Input data:** a small synthetic fixture for tool tests; a public, licensed FASTA for the demonstration. Decide whether the NVIDIA chromosome 20/21/22 example is practical for a hackathon download and storage budget.
- **Dataset split:** make train/validation/test proportions and seed visible. Check record-level split behavior and leakage risk with more than the minimum three records.
- **Checkpoint:** document source, version/revision, license/access terms, conversion command, and estimated transfer/storage size. The model must enter Galaxy as a traceable input or pinned external resource, not an unrecorded path.
- **Training:** expose a safe subset of parameters first (steps, batch size, precision, learning rate, sequence length, seed); log the full resolved command and software versions. Establish the GPU request and minimum memory from a real run.
- **Outputs:** choose a Galaxy representation that preserves checkpoint directory structure and makes it usable by a later scoring step. Verify it through a second job, not just by inspecting files on the training host.
- **Evaluation:** keep validation loss separate from a biological task metric. NVIDIA's page points to BRCA1 zero-shot scoring and reports AUC above 0.73 as a success indication for its target; link to that as a follow-on, and reproduce the value only if the data and scoring path are actually run.

## Decisions and open dependencies

1. **Hackathon target:** select the Galaxy instance and GPU destination that participants will use. This controls deployment, storage, permissions, and whether a one-hour exercise is feasible.
2. **Teaching outcome:** the first guide demonstrates NVIDIA's fine-tuning sequence and checkpoint portability, with an honest interpretation of loss. A before/after biological evaluation belongs to the next pathway guide. A longer run to reach NVIDIA's reported accuracy can be a separate demonstration if credits and time allow.
3. **Cloud account:** the NVIDIA account may supply compute, but its usable GPU products, quota, region, credits, and expiration have not been verified. Search the welcome email only when those details are needed for provisioning.
4. **Publishing:** develop and review in the two lab repositories first, then consider tools-iuc and IWC after the wrappers, workflow, licenses, and deployment have been exercised.

## GPU cost and ownership (2026-12-28)

The Brev API key in a local, owner-only file was verified with read-only CLI calls. The organization has a stopped instance named `nfm-test` with an RTX PRO Server 6000; its owner and purpose are unknown, so use a new, project-named instance for this work. The organization invite shared on 2026-12-28 contained a 2026-12-22 expiration and cannot be used now. The API key already gives access to resource listings.

Live `brev search gpu --min-vram 45 --stoppable --sort price --json` listed a one-GPU 48 GB L40S at **$1.74/hour** and a one-GPU 80 GB A100 at **$1.98/hour**. These are listed compute rates, not a full bill; storage can continue to accrue while an instance is stopped. Prefer the stoppable L40S for the first Galaxy probe, subject to capacity and a disk-size check. The original vertical-slice estimate was **40–100 GPU hours ($70–$174 at that rate)** with a $250 initial compute cap. For the full pathway build-out, John authorized a **$500 incremental Brev spend cap on 2026-12-29**, covering all project compute, storage and other charges from that handoff. Re-estimate before larger biological benchmark runs or expanding to multiple GPUs; reserve budget for graceful shutdown. The reported ~$1,400 credit balance has not been independently verified; the Brev CLI does not expose it in the commands checked here. Check the console balance during active work and report it if observed below $200. Stop the instance after each working session; stopped instances can still incur storage costs.

The project-named `galaxy-evo2-dev` L40S is now in use. Its measured memory is 46,068 MiB. The requested 500 GB disk filter did not yield 500 GB in the guest: `/` is 124 GB and `/data` is 118 GB. The pinned model converted to a 2.1 GB archive; the trained smoke-test checkpoint archive was about 15.5 GB with optimizer state. Place Galaxy temporary files on `/data` to accommodate job files and Planemo output downloads. The GPU/container setup and Planemo evidence are in [[RUN_LOG]] and [[GPU_DEPLOYMENT]].

## Immediate next actions

- Finish the NVIDIA-shaped Evo2 guide on a reader-facing GPU Galaxy from local tools: a bounded run, inspected loss, and a saved checkpoint whose trained weights are positively restored in another job. Explain the short run's biological limits.
- Revise and execute the field-guide outline in `work/galaxy-field-guides/planning/guides/evo2-finetuning/`. Add the Orbit route after stable steps and a passing state check.
- Build Evo2 BRCA1 scoring as the next pathway tutorial. Compare starting and tuned checkpoints on the same held-out assay only in that application guide, then consider a guide for the learner's own variant data.
- Decide whether repeated Evo2 use warrants Tool Shed publication after the first guide is tested; keep the lab PRs as drafts in the meantime. Replace local tool IDs with exact Tool Shed revisions only if the tools are published.

## Sources checked

- [NVIDIA BioNeMo Evo2 fine-tuning tutorial](https://docs.nvidia.com/bionemo-framework/latest/main/examples/bionemo-evo2/fine-tuning-tutorial/), read 2026-12-28. Describes FASTA preprocessing, checkpoint conversion, `train_evo2`, an approximately 45 GB GPU requirement, and the limits of its short run.
- [GTN machine-learning pathway](https://training.galaxyproject.org/training-material/learning-pathways/machine-learning.html) and [DNA sequence classification tutorial](https://training.galaxyproject.org/topics/statistics/tutorials/genomic-llm-finetuning/tutorial.html), checked 2026-12-28 for overlap.
- [IWC Lab README](https://github.com/galaxyproject/iwc-lab), checked 2026-12-28 for deployment behavior.
- Local `galaxy-field-guides/AGENTS.md` and `skills/research-and-outline/SKILL.md`, read 2026-12-28 for the tutorial process.

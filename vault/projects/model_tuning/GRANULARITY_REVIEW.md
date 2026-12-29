# Evo2 tool boundaries for the hackathon

Reviewed 2026-12-29 against the pinned BioNeMo 2.7.1 tutorial, its BRCA1
follow-on, and GTN model-training examples. This is a design review, not a
claim of biological model performance.

| Current tool | Assessment | Next change before IUC-style publication |
| --- | --- | --- |
| `evo2_prepare` | A useful Galaxy boundary: FASTA becomes indexed train/validation/test data that can be inspected and reused. | Make split membership visible and support user-supplied splits or grouped records so related sequences do not leak across training and evaluation. |
| `evo2_convert` | The conversion operation is useful, but the current wrapper has no input and always downloads one fixed Arc checkpoint. It is best treated as a reproducible tutorial fixture. | Accept a checkpoint dataset or a small set of verified model sources, with explicit format, model size, revision and checksum. Keep a pinned preset for the lesson. Test CPU-only execution before declaring it CPU-compatible. |
| `evo2_train` | The right core operation for a first Evo2 1B route: takes indexed data and a checkpoint, exposes bounded training controls, returns a portable checkpoint and metrics. | Add standalone GPU test fixtures, explicit precision and checkpoint policy, and a documented path for larger/multiple-GPU runs. Avoid a model-agnostic trainer: BioNeMo architectures, data formats and CLI options differ. |
| `evo2_probe` | A second Galaxy job stages and extracts the saved archive, but the current `--disable-checkpointing` path skips model-state restoration in BioNeMo 2.7.1. It does not yet prove trained-weight reuse or biological accuracy. | Add a positive model-state restoration check before claiming checkpoint reuse. Keep the probe as a development check with its actual limits. Build `predict_evo2` sequence scoring and evaluation in a separate follow-on tutorial. |

The [BioNeMo fine-tuning tutorial](https://docs.nvidia.com/bionemo-framework/2.7.1/main/examples/bionemo-evo2/fine-tuning-tutorial/)
itself separates FASTA preprocessing, optional starting-checkpoint conversion,
training, and downstream use. Keep the first Galaxy guide close to those
steps. Its [BRCA1 follow-on](https://docs.nvidia.com/bionemo-framework/2.7.1/main/examples/bionemo-evo2/zeroshot_brca1/)
uses `predict_evo2` on reference and variant FASTA and computes a variant
score and AUROC. That is the next useful tool boundary and a separate
application guide: checkpoint plus FASTA to sequence likelihoods, followed
by a CPU evaluation tool consuming labels and both score tables. Compare
starting and tuned checkpoints on the same held-out examples and precision
settings in that guide. A training loss or successful reload alone is
insufficient for a biological-performance claim.

The [GTN ProtTrans fine-tuning lesson](https://training.galaxyproject.org/topics/statistics/tutorials/fine_tuning_protTrans/tutorial.html)
and [DNA classification lesson](https://training.galaxyproject.org/topics/statistics/tutorials/genomic-llm-finetuning/tutorial.html)
teach through Jupyter in Galaxy. The [GTN machine-learning basics lesson](https://training.galaxyproject.org/training-material/topics/statistics/tutorials/machinelearning/tutorial.html)
uses Galaxy tools and a workflow for training and test-set evaluation.
Our contribution is a repeatable, provenance-bearing Evo2 workflow. A
model-family-specific wrapper is appropriate for the hackathon; generic
interfaces should mean reusable inputs and outputs within Evo2 first, not a
single form that pretends all biological models share a training contract.

BioNeMo's newer Recipes API differs from the pinned Framework 2.7.1 CLI, so
keep the release pin and revisit interface generalization with actual second
use cases. The immediate teaching workflow should remain explicit about its
fixed model source. The later application workflow should take a checkpoint
as an input so repeat evaluations do not need to download and convert it for
every run.

# Evo2 development run log

## 2026-12-28/29: project Brev L40S

- Created a new, stoppable `galaxy-evo2-dev` instance. The existing stopped
  `nfm-test` was not touched. Brev reported L40S; `nvidia-smi` reported
  46,068 MiB and compute capability 8.9. The GPU credit balance was not
  available through the CLI check.
- Requested a 500 GB minimum disk filter, but the instance actually exposed
  a 124 GB root filesystem (68 GB free after image pull) and a 118 GB `/data`
  filesystem (112 GB free). Recheck storage before checkpoint conversion and
  training; do not assume the request filter guaranteed 500 GB.
- Pulled `nvcr.io/nvidia/clara/bionemo-framework:2.7.1` on the instance;
  Docker reported image digest
  `sha256:7d15abfbd648915c367ec14a1eef93d4aa40f3e346bacfe63c05f9269dabd678`.
  The image contains `preprocess_evo2`, `evo2_convert_to_nemo2`, and
  `train_evo2`; container Python is 3.12.3.
- Initial GPU Docker startup failed with an unresolved `nvidia.com/gpu=all`
  CDI device. `nvidia-ctk cdi list` found no devices. On this driver 565 VM,
  `nvidia-ctk cdi generate` crashed at `nvSandboxUtilsShutdown`. Generated
  `/etc/cdi/nvidia.yaml` with
  `sudo nvidia-ctk cdi generate --feature-flag=disable-nvsandboxutils --output=/etc/cdi/nvidia.yaml`.
  [The Brev workaround](https://momoiorg-repository.github.io/urdf2vla/guides/brev/#enable-docker-gpu-access-with-cdi)
  describes this exact driver/toolkit failure. This changed only the new
  project instance.
- With GPU Docker working, ran the local `evo2_stage.py prepare` helper in
  the pinned image against six synthetic 16-base FASTA records, validation
  and test fractions 0.2, seed 42. It exited 0. `tar tf indexed.tar` showed
  train, val, and test `.bin` and `.idx` pairs under `processed/`.
  BioNeMo logged 12 processed sequences after reverse-complement embedding.
- Downloaded the pinned 2.7 GB Arc Institute model to `/data` and verified its
  SHA-256. BioNeMo 2.7.1 conversion then failed because its `torch.load`
  call uses PyTorch's `weights_only=True` default and the file contains an
  `_io.BytesIO` object. A safe-global scan found four serialized types; the
  loader also needed NumPy's `UInt32DType` class. Added only those types in a
  dedicated converter entry point. Conversion then exited 0. The resulting
  `checkpoint.tar` is 2.1 GB and contains `checkpoint/context/` and
  `checkpoint/weights/` with `common.pt` and distributed checkpoint shards.
  The `evo2_convert.xml` Planemo test on disposable Galaxy 26.1 then passed:
  one success, zero failures/skips, Galaxy job `ok`, source manifest and
  checkpoint output assertions satisfied in 70.3 seconds. The subsequent
  Galaxy workflow training job consumed the converted archive.
- Installed Planemo 0.75.48 on `/data`, then ran
  `planemo test evo2_prepare.xml --install_galaxy --docker
  --docker_run_extra_arguments='--gpus all --ipc=host'` on the instance.
  The disposable Galaxy 26.1 test reported one success, zero failures,
  zero skips in 30.8 seconds. The Galaxy job state was `ok`, with
  `indexed_data` and `manifest` outputs and no output assertion problems.
  This proves the local tool's Galaxy GPU/container/output route for the
  synthetic fixture. It does not prove checkpoint conversion or training.

## Local checks

- The first end-to-end Format 2 workflow attempt on Galaxy 26.1 scheduled
  conversion, preprocessing, and training. The first two jobs succeeded;
  training failed at argument parsing because BioNeMo 2.7.1 does not accept
  `--no-wandb`. Removed that unsupported flag and queued a repeat test.
- The corrected workflow attempt reached `max_steps=2`, observed
  `val_loss=1.41037` on the synthetic smoke fixture, and wrote a roughly
  15.5 GB final checkpoint archive. The default checkpoint policy also kept
  a second 15.5 GB best checkpoint and transient unfinished copies. Planemo
  fetched the large archive during assertions and filled the 124 GB root
  filesystem to 99%, so I terminated only that disposable test; it cleaned
  up and root space recovered. The complete Planemo assertion result is
  therefore remained unverified in that attempt. Changed the wrapper to save only the last
  checkpoint, avoid asynchronous duplicate writes, and validate at the final
  step for a two-step smoke run.
- Reran the three-step Format 2 workflow with `TMPDIR=/data/planemo-tmp`
  and the local wrapper files on disposable Galaxy 26.1. The Planemo JSON
  report at `/data/evo2-workflow-test-3.json` states one test, zero errors,
  zero failures, zero skips, status `success`, no execution or output
  problems. Galaxy showed three green jobs. The test ran from
  03:48:16 to 03:53:31 UTC (5 minutes 15 seconds). The test checked the
  starting and trained checkpoint archives, source manifest revision,
  indexed data, metrics table, and resolved command. This proves Galaxy
  can stage the pinned model, run two GPU training steps, and retain the
  output archive on this destination. It does not prove biological model
  quality or a second job's ability to load the trained checkpoint.
- The trained archive was about 15.5 GB. The test's disposable Galaxy
  cleaned its object store before a separate copy could be preserved from
  that path. Planemo retained a downloaded copy of the Galaxy dataset,
  which was moved to `/home/ubuntu/evo2-smoke-trained.tar` on the project
  instance. It is 15,517,624,320 bytes and begins with `checkpoint/`.
  Added an `evo2_probe` wrapper and fourth workflow step to reopen the
  trained archive in a second Galaxy GPU job without saving another
  checkpoint. The four-step Planemo test then passed on disposable Galaxy
  26.1: one test, zero errors/failures/skips, status `success`, no execution
  or output problems, and four green Galaxy jobs. It ran from 04:02:18 to
  04:08:49 UTC (6 minutes 31 seconds). The probe's command and metrics
  outputs passed assertions, including `--disable-checkpointing` in its
  command. A later independent source review found that BioNeMo 2.7.1 skips
  AutoResume and model-state restoration when checkpointing is disabled.
  This run verifies archive staging/extraction and a completed GPU step, but
  **does not verify that trained weights were loaded**. A positive restoration
  test remains open. It also does not establish biological accuracy.
- Stopped `galaxy-evo2-dev` after the tests and verified Brev reports
  `STOPPED`. The unrelated `nfm-test` still reports `STOPPED`. The Brev
  CLI did not expose a remaining credit balance.

- `python3 -m unittest discover -s work/tools-iwc-lab/tools/bionemo_evo2 -p 'test_stage.py' -v`: 5 tests passed (FASTA validation, archive staging, traversal rejection, model digest check).
- `planemo lint work/tools-iwc-lab/tools/bionemo_evo2 --skip_file
  work/tools-iwc-lab/tools/bionemo_evo2/.lint_skip --fail_level warn`:
  passed. The skip file documents missing heavy GPU tests for conversion
  and training and the intentional fixed source on the conversion tool.
- `gxwf validate` and `gxwf lint` on the Format 2 workflow: structural and
  best-practices checks passed. Tool-state checks skipped because the local
  wrappers are not in the Tool Shed.
- `gxwf validate-tests` with the workflow cross-check: passed. Repeated
  flake8, five local helper tests, and Planemo lint after the checkpoint
  policy change: passed.

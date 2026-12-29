# GPU Galaxy deployment notes

These are the measured requirements for the experimental Evo2 1B workflow,
not a public-server deployment claim. See [[RUN_LOG]] for the tests.

## Instance and runtime

- The project Brev `l40s-48gb.1x` supplies one NVIDIA L40S with 46,068 MiB
  reported by `nvidia-smi`. Its listed rate at provisioning was $1.74/hour.
- The requested 500 GB disk filter yielded a 124 GB root filesystem and a
  separate 118 GB `/data` filesystem. Place model caches, Galaxy object
  storage, temporary job data, and Planemo files deliberately; conversion
  alone creates a 2.7 GB source file and roughly 2.1 GB archive.
- `evo2_train` and `evo2_probe` declare one CUDA device in their XML resource
  requirements. Galaxy destinations must route these jobs to a GPU host and
  pass that device into Docker; the XML requirement is routing metadata, not
  a container runtime setting. The tested one-GPU configuration needs roughly
  45 GB of device memory. `evo2_prepare` and `evo2_convert` do not explicitly
  invoke CUDA; CPU-only host compatibility is still untested.
- The tested image is
  `nvcr.io/nvidia/clara/bionemo-framework:2.7.1`, resolved to
  `sha256:7d15abfbd648915c367ec14a1eef93d4aa40f3e346bacfe63c05f9269dabd678`.
  A hackathon destination must permit that image, one GPU, and shared memory
  for the training container.
- On this instance, the NVIDIA Container Toolkit initially had no CDI device
  definitions. Generating them with
  `sudo nvidia-ctk cdi generate --feature-flag=disable-nvsandboxutils --output=/etc/cdi/nvidia.yaml`
  made `docker run --gpus all` work. Recheck after driver or toolkit changes.

## Local Galaxy smoke-test route

The local wrapper XML files are in
`work/tools-iwc-lab/tools/bionemo_evo2/`. The Format 2 workflow and test
fixture are in
`work/iwc-lab/workflows/machine-learning/evo2-finetuning/`.
Planemo 0.75.48 starts disposable Galaxy 26.1 with these local tools.
Set `TMPDIR` on the larger `/data` volume: the trained checkpoint archive
is approximately 15.5 GB and Planemo may download it again for assertions.

```sh
mkdir -p /data/planemo-tmp
export TMPDIR=/data/planemo-tmp
planemo test evo2-finetuning.gxwf.yml \
  --extra_tools /path/to/bionemo_evo2 \
  --install_galaxy --docker --no_docker_sudo \
  --docker_run_extra_arguments='--gpus all --ipc=host' \
  --database_type sqlite --galaxy_startup_timeout 600 \
  --test_output_json evo2-workflow-test.json
```

The test file uses synthetic FASTA, two training steps, and a second GPU
job that stages and extracts the trained archive and completes an update.
BioNeMo 2.7.1 bypasses model-state restoration under the probe's
`--disable-checkpointing` flag, so trained-weight reuse remains unverified.
The test checks archive transport and metrics, not biological accuracy. The public hackathon server
still needs a GPU job destination, container policy, checkpoint storage
quota, and the four tools installed from their eventual Tool Shed revisions.
Keep the workflow unpublished until that deployment and a reader-facing run
are verified.

For an ad-hoc EC2 machine with Docker and the NVIDIA Container Toolkit,
Planemo can start a disposable Galaxy on that same GPU host using the command
above and `--extra_tools` to load the local wrapper directory. If the
hackathon Galaxy is already running as a separate service, install the local
wrapper directory in its tool configuration and test against its URL; Planemo's
`--extra_tools` applies to a Galaxy it starts, not to an external instance.
An external-server Planemo test needs the tools installed there first and can
then use `--galaxy_url` plus an admin or user API key. Keep that key outside
the repository. The GPU host must also have enough disk for the 15.5 GB
checkpoint, temporary unpacked copies, and Galaxy dataset storage.

## Budget

The earlier $250 initial compute cap is superseded by a $500 cap for the
pathway build-out, authorized 2026-12-29. Track incremental Brev spend from
that handoff across all project instances, including storage and other charges,
and leave enough budget to shut down cleanly. At the previously listed
$1.74/hour, $500 would cover at most about 287 compute hours before those
other charges. Use the listed instance rate and a conservative runtime/storage
ledger if Billing cannot be accessed; lack of a console balance does not block
development within the $500 cap. The Brev CLI has not shown the remaining
credit balance; check the console if available and tell John if it falls below
$200. Stop project instances between active
sessions. The L40S was verified `STOPPED` after the smoke test. Do not modify
the separate stopped `nfm-test` instance.

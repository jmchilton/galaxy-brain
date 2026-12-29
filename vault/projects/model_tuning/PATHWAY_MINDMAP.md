# Galaxy biological model tutorials: pathway map

Research map, 2026-12-29. **Solid arrows** suggest a sensible learner order;
**dotted arrows** connect concepts or reusable inputs, not interchangeable
model checkpoints. This is a proposed pathway, not a claim that the proposed
Galaxy tutorials or tools already exist.

```mermaid
flowchart LR
  B[GTN machine-learning basics] --> G[GTN genomics LLM pathway]
  G --> D0[GTN DNA pretraining concepts]
  G --> D1[GTN DNA classification]
  G --> D2[GTN zero-shot mutation impact]
  G --> D3[GTN yeast DNA generation]

  N0[NVIDIA Evo2 1B fine-tuning] --> E0[Galaxy Evo2 fine-tuning guide<br/>current draft]
  E0 --> C[Evo2 checkpoint in Galaxy]
  C --> E1[Galaxy Evo2 BRCA1 scoring<br/>next candidate]
  E1 --> E2[Use Evo2 on a measured variant set<br/>later application]
  D2 -. variant scoring concepts .-> E1
  D1 -. supervised comparison .-> E2
  D3 -. generation and evaluation concepts .-> E3[Evo2 sequence generation<br/>later candidate]

  P0[GTN ProtTrans fine-tuning] -. protein-model concepts .-> P1[NVIDIA ESM-2 inference]
  P1 --> P2[ESM-2 zero-shot mutant ranking<br/>Galaxy candidate]
  P1 --> P3[ESM-2 supervised fine-tuning<br/>Galaxy candidate]
  P3 --> P4[ESM-2 PEFT / LoRA<br/>later candidate]

  S0[GTN single-cell analysis<br/>AnnData and annotation] --> S1[Geneformer cell-type benchmark<br/>Galaxy candidate]
  S1 --> S2[Geneformer embeddings and GRN<br/>later candidate]

  classDef gtn fill:#dceeff,stroke:#286090,color:#142434;
  classDef current fill:#d7f4dd,stroke:#278443,color:#142434;
  classDef next fill:#fff0c2,stroke:#a47200,color:#142434;
  classDef later fill:#f2e2f7,stroke:#87539a,color:#142434;
  class B,G,D0,D1,D2,D3,P0,S0 gtn;
  class E0,C current;
  class N0,E1,P1,P2,P3,S1 next;
  class E2,E3,P4,S2 later;
```

## Sequencing and Galaxy applications

| Lane | Source tutorial and proposed Galaxy application | Connection and priority |
| --- | --- | --- |
| DNA core | [NVIDIA Evo2 1B fine-tuning](https://docs.nvidia.com/bionemo-framework/2.7.1/main/examples/bionemo-evo2/fine-tuning-tutorial/): FASTA preprocessing, checkpoint conversion, training, loss inspection, reusable checkpoint. | **Now.** Keep the Galaxy guide close to NVIDIA's hardware-adaptation narrative. Our four-step local workflow passes a GPU smoke test, but the current probe proves archive transport rather than trained-weight restoration. Do not imply the short run improves biological accuracy. |
| DNA follow-on | [NVIDIA Evo2 BRCA1 zero-shot prediction](https://docs.nvidia.com/bionemo-framework/2.7.1/main/examples/bionemo-evo2/zeroshot_brca1/): variant/ref sequence preparation, `predict_evo2`, likelihood differences, AUROC. | **Next.** Consumes the Evo2 checkpoint, gives a reason to preserve it, and supplies a biological performance check. It connects conceptually to the [GTN zero-shot DNA LLM tutorial](https://training.galaxyproject.org/training-material/topics/statistics/tutorials/genomic-llm-zeroshot-prediction/tutorial.html), which uses a different model and embedding-distance method. |
| DNA application | A learner's measured variants, evaluated against starting and tuned Evo2 checkpoints with the same scoring settings. | **After the BRCA1 route works.** Extend inputs and benchmarks rather than putting a new assay into the introductory fine-tuning guide. The [GTN DNA classification lesson](https://training.galaxyproject.org/training-material/topics/statistics/tutorials/genomic-llm-finetuning/tutorial.html) teaches a supervised alternative with a task head. |
| DNA generation | [GTN yeast sequence generation](https://training.galaxyproject.org/training-material/topics/statistics/tutorials/genomic-llm-sequence-generation/tutorial.html) already covers generation concepts and sequence checks. Evo2 generation could be a later Galaxy application. | **Later.** Needs an explicit biological question and independent sequence/function checks; the GTN lesson already teaches the general pattern. |
| Protein | [GTN ProtTrans fine-tuning](https://training.galaxyproject.org/topics/statistics/tutorials/fine_tuning_protTrans/tutorial.html) teaches a notebook route. NVIDIA's [ESM-2 inference](https://docs.nvidia.com/bionemo-framework/2.7/main/examples/bionemo-esm2/inference/) and [zero-shot mutant design](https://docs.nvidia.com/bionemo-recipes/2.6.1/main/examples/bionemo-esm2/mutant-design/index.html) could become a Galaxy protein sequence-to-score workflow. | **Second model family.** Start with inference and tabular outputs; compare candidates to measured protein data before presenting likelihood as improved function. |
| Protein tuning | NVIDIA's [ESM-2 fine-tuning](https://docs.nvidia.com/bionemo-framework/2.7/main/examples/bionemo-esm2/finetune/) covers sequence regression/classification and token classification; its newer [PEFT recipe](https://docs.nvidia.com/bionemo-recipes/latest/main/recipes/recipes/esm2_peft_te/) covers LoRA. | **After protein inference.** A task-labeled dataset and held-out metric give this branch a sharper application than another generic training demo. It should link to, not duplicate, GTN ProtTrans. |
| Single cell | GTN's [single-cell introduction](https://training.galaxyproject.org/training-material/learning-pathways/intro_single_cell.html) teaches AnnData, clustering and annotation. NVIDIA's [Geneformer cell-type benchmark](https://docs.nvidia.com/bionemo-framework/2.7.1/main/examples/bionemo-geneformer/geneformer-celltype-classification/) adds an AnnData-to-SCDL conversion, model embeddings, classifier and conventional baseline. | **Separate branch.** A strong Galaxy application because the upstream data and baseline analyses already live in Galaxy. Keep dataset provenance and donor/batch splits explicit. |
| Single-cell follow-on | NVIDIA's [Geneformer gene-embedding GRN tutorial](https://docs.nvidia.com/bionemo-framework/2.7/main/examples/bionemo-geneformer/geneformer-gene-embedding-GRN/) and [single-cell inference tutorial](https://docs.nvidia.com/bionemo-framework/2.7.1/main/examples/bionemo-geneformer/geneformer_cellxgene_tutorial/) reuse model and SCDL concepts. | **Later.** Gene/gene networks and cell embeddings need interpretation beyond a green inference job. |
| Advanced protein training | NVIDIA's [ESM-2 pretraining tutorial](https://docs.nvidia.com/bionemo-framework/2.7/main/examples/bionemo-esm2/pretrain/) and [AMPLIFY optimized model recipe](https://docs.nvidia.com/bionemo-framework/latest/main/recipes/models/amplify/amplify/) are further candidates. | **Backlog.** Pretraining asks for larger compute and a different research goal; AMPLIFY inference could later reuse the protein input/output teaching pattern after ESM-2 is validated. |

## Scope decision

The [GTN genomics LLM pathway](https://training.galaxyproject.org/training-material/learning-pathways/ml-using-python.html)
already orders pretraining, classification, zero-shot mutation prediction and
generation. The [GTN machine-learning pathway](https://training.galaxyproject.org/training-material/learning-pathways/machine-learning.html)
already ends in ProtTrans fine-tuning. Link to those lessons as prerequisites
or adjacent methods. Our distinct contribution is a Galaxy-native,
reproducible BioNeMo model route with explicit checkpoint, GPU and workflow
provenance, followed by application guides that consume the checkpoint.

The model-family branches share teaching concepts and evaluation practices,
but they do not share a single training CLI or checkpoint format. Select
future wrappers from concrete application workflows, rather than designing a
universal model-tuning tool in advance. The current Evo2 tools and workflow
remain experimental drafts until the reader-facing Galaxy route is tested.
NVIDIA's newer BioNeMo Recipes have different interfaces from the pinned
Framework 2.7.1 Evo2 wrapper, so each conversion needs a release-specific
feasibility test. Mathematical MoCo interpolant notebooks are present in
NVIDIA's catalog, but they have no immediate molecular biology workflow
connection in this pathway.

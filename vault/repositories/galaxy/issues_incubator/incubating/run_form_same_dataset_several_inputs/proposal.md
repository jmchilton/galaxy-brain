# Workflow run form puts the newest dataset into several inputs at once

When a workflow has two required inputs that accept the same kind of data, the run form fills both with the same dataset, ticks both as done, and lets the run start.

A workflow with three inputs, opened in a history with `1: counts.tabular`, `2: genome.fasta` and `3: de_results.tabular`:

| Input | Accepts | The form starts with | Shown as |
| --- | --- | --- | --- |
| Differential expression | tabular | `3: de_results.tabular` | ✅ "Step is populated" |
| Normalised counts | tabular | ❌ `3: de_results.tabular` | ✅ "Step is populated" |
| Genome | fasta | `2: genome.fasta` | ✅ "Step is populated" |

At least one of the first two is almost certainly wrong, but nothing says so. In a real workflow with the first two inputs, all 8 jobs finished and the report showed a [believable heatmap of the wrong numbers](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/notebook-to-workflow/2026-12-27-explore-2/screenshots/both-inputs-as-filled.webp): its columns are logFC, AveExpr and t, not samples.

Of the 136 workflows in [IWC](https://github.com/galaxyproject/iwc), at least 21 have two or more required inputs that can start on the same dataset or collection. Some examples:

| Workflow | Inputs |
| --- | --- |
| `rnaseq-de-filtering-plotting` | "Counts from changed condition", "Counts from reference condition" |
| `goseq-go-kegg-enrichment-analsis` | "Differential expression result", "gene length", "KEGG pathways" |
| `bacterial_genome_assembly` | forward reads, reverse reads |
| `kmer-profiling-hifi-trio-VGP2` | "Pacbio Hifi reads", "Paternal reads", "Maternal reads" |

The same happens with collections, and in the expanded run form (which has no ticks). It's the same in 25.1, 26.0, 26.1, 26.2 and `dev`.

**Galaxy has an option for this, and it does nothing.** `enable_unique_workflow_defaults` is still in `galaxy.yml.sample`: "default datasets are selected […] such that the same input will not be selected twice". The code behind it was removed in 2016. With the option on, the form still starts as in the table above.

<details><summary>Cause</summary>

The dataset is picked in two places. Both look at one input at a time:

- **Server:** `BaseDataToolParameter.get_initial_value` returns the newest dataset or collection that fits. A dataset that Galaxy can convert fits too, so a new fasta file can also end up in a tabular input.
- **Client:** `FormData.vue` takes the first option if a required input has no value. So it picks the same dataset even if the server sends none.

The tick only means that the input isn't empty.

The option came in 2011 (`cdb1b47d8f1`), off by default, "for the paired-end scenario, to attempt to match inputs correctly by default". The code that skipped datasets already in use was removed when the run form was rewritten (`7b2d71e86ee`, `4d6754f4a4e`, 2016), with the note "remove unused repeat avoiding mechanism for now".

</details>

## Context

- The same problem as 🔀 #25255, for datasets. That PR (26.2) stopped the run form from choosing and ticking the first option of a required text parameter with a list of choices. Anyone who overlooked it got wrong results with no warning.
- Related to 🎯 #11136: **Expanded workflow form** resets the chosen inputs to these automatic ones.

## Proposed Approach

If the form would put the same dataset or collection into two or more required inputs, leave those inputs empty. The form then asks for a dataset in each, and the workflow can't be run until they are chosen. Everything else stays as it is: a single input, or inputs that start on different datasets, are still filled.

<details><summary>Details</summary>

- **Only automatic choices count.** Choosing the same dataset twice by hand stays possible. Values from a rerun or a landing page are kept, and so are default files. The rule only compares what the inputs would start on by themselves, not values from a request or the user.
- **All of them are left empty, not only the second.** The form can't know which input the newest dataset belongs to. One exception: if only one of them takes it without a conversion or mapping over it, that one keeps it. A new FASTA file then still fills the genome input, although a table input could convert it.
- **A note says why** an input was left empty.
- **Where:** the server sees all inputs when it builds the form (`_workflow_to_dict_run`), for both run forms. It can drop the value and send `default_to_first_option: false`, as #25255 does. `FormData` has to respect that, or it fills the input again.
- **Empty inputs already block the run**, for datasets and collections, in 25.1 and later. The simple form disables **Run**. In the expanded form, **Run** goes to the empty input instead of starting.
- **Cost:** if the newest dataset was right for one of the inputs, that is one more choice to make. Sometimes it's right for both: `hi-c-map-for-assembly-manual-curation` in IWC says to use haplotype 1 for both inputs if there is no second one. Users then have to choose it twice.
- **Tool forms stay as they are.** They also start two inputs on the same dataset, but have no tick, and other fields, such as column lists, need a dataset to show their choices. The same goes for tool steps in the expanded run form.
- **The old option** can be removed, since the form would no longer need it.

</details>

## Alternative Approaches

We prefer an empty input to a better guess, because a wrong guess looks the same as a right one.

<details><summary>Alternatives In Detail</summary>

### Alternative: Keep the choice and add a note

Each of these inputs says that another one holds the same dataset. Nobody has to click more, but the run can still start with the wrong data. Useful in addition, for datasets chosen twice by hand.

### Alternative: Make the old option work again

The second input gets the second newest dataset that fits. That is right only if the files were added in the opposite order of the inputs, with nothing else that fits in between. In the table above, "Normalised counts" would start on `genome.fasta`, because Galaxy can convert it to tabular. Two files added in the order of the inputs would be swapped. Swapped forward and reverse reads, or conditions, are harder to notice than the same dataset twice.

### Alternative: Never fill a required dataset input

The simplest rule, and the same as #25255 for text parameters. But it takes away a default that works well for workflows with one input: 58 of the 136 in IWC.

</details>

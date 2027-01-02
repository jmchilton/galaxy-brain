// What autoPairWithCommonFilters and the one-fifth rule of ListWizard.vue make of sets of names.
// node --experimental-strip-types reproduce_names.mjs <path to client/src/components/Collections/pairing.ts>
import { pathToFileURL } from "node:url";

const { autoPairWithCommonFilters } = await import(pathToFileURL(process.argv[2]).href);
const numbered = (prefix, count, ext = "") => Array.from({ length: count }, (_, i) => `${prefix}_${i + 1}${ext}`);
const reads = (sample) => [`${sample}_R1.fastq.gz`, `${sample}_R2.fastq.gz`];

const sets = {
    "culture_1 to culture_4": numbered("culture", 4),
    "wt_1, wt_2, ko_1, ko_2": ["wt_1", "wt_2", "ko_1", "ko_2"],
    "wt_1 to wt_3, ko_1 to ko_3": [...numbered("wt", 3), ...numbered("ko", 3)],
    "culture_01 to culture_04": ["culture_01", "culture_02", "culture_03", "culture_04"],
    "culture_01 to culture_24": Array.from({ length: 24 }, (_, i) => `culture_${String(i + 1).padStart(2, "0")}`),
    ...Object.fromEntries([3, 9, 10, 12, 20, 21, 24, 30].map((n) => [`sample_1 to sample_${n}`, numbered("sample", n)])),
    "reads: 12 pairs, 3 lone files": [
        ...numbered("s", 12).flatMap(reads),
        "a_R1.fastq.gz",
        "b_R1.fastq.gz",
        "c_R2.fastq.gz",
    ],
    "reads: 1 pair, 2 lone files": [...reads("a"), "b_R1.fastq.gz", "c_R1.fastq.gz"],
    "reads: 1 pair, 5 single-end": [...reads("a"), ...["b", "c", "d", "e", "f"].map((s) => `${s}.fastq.gz`)],
};

for (const [label, names] of Object.entries(sets)) {
    const { pairs } = autoPairWithCommonFilters(
        names.map((name) => ({ name })),
        true,
    );
    const builder = pairs.length * 2 > names.length * 0.2 ? "list:paired" : "list";
    const shown = pairs.slice(0, 3).map((p) => `${p.name} = ${p.forward.name} + ${p.reverse.name}`);
    console.log(`${label.padEnd(32)}${builder.padEnd(13)}${pairs.length * 2}/${names.length} in pairs  ${shown.join(", ")}`);
}

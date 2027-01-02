# The upload form pairs files by their order

Finding 12 in the Galaxy field guides' [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md), seen in the browser on 26.2 rc1. Run evidence: the [Galaxy review](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/workbook-import/reviews/2026-12-27-galaxy.md) of the workbook guide (point 2), and its [accessibility review](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/workbook-import/reviews/2026-12-27-accessibility-2.md) for sorting by **Name**.

- **Steps:** **Upload** > **Upload from Computer**, choose `S1_1`, `S2_1`, `S2_2` and `S3_1`, switch on **Create a collection from these files**, set **Collection Type** to **List of Pairs** and click **Start**.
- **Seen:** `S1_1` is paired with `S2_1`, and `S2_2` with `S3_1`. The list turns green. The pairs are called S1 and S, and the files in them only forward and reverse. Files chosen in a mixed order are paired wrongly in the same way. **Pairing Preview** shows the pairs before **Start**. A click on **Name** sorts the files and corrects a mixed order.
- **Expected by the finding:** a warning that the names in a pair don't match, or the file names somewhere in the result.

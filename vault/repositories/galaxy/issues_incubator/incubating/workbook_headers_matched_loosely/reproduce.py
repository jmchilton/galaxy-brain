"""Show how Galaxy reads workbook headers and what the two parsers return.

Run with a Galaxy virtualenv, and PYTHONPATH set to that version's lib directory. No server is needed.
"""

import base64

from galaxy.model.dataset_collections.rule_target_columns import column_title_to_target_type
from galaxy.model.dataset_collections.types.sample_sheet_workbook import (
    parse_workbook,
    ParseWorkbook,
)
from galaxy.tools.fetch.workbooks import (
    parse,
    ParseFetchWorkbook,
)

HEADERS = """Urine|Uridine|Uric acid|Urinary pH|Download URL|md5_url|Sample type|Cell type|Library type|Genotype|Phenotype
Serotype|Data type|Extension temperature|Sample name|Patient name|Strain name|File name|File name (reverse)|Genome size
Genome coverage|Reference genome|Build date|Informed consent|Sample info|Barcode tag|Name Tag 1|URL deferred 1
Paired Indicator|Organism|Condition|Replicate|Volume of urine""".replace("\n", "|").split("|")

LINK = "https://example.org/%s.bed"


def content(*lines: str) -> str:
    return base64.b64encode("\n".join(lines).encode()).decode()


def show(label: str, function, *lines: str) -> None:
    print(f"\n{label}: {lines[0]!r}")
    try:
        for row in function(content(*lines)).rows:
            print("  ", row)
    except Exception as e:
        print("  ", type(e).__name__, str(e)[:200])


def fetch(text: str):
    return parse(ParseFetchWorkbook(content=text))


def sample_sheet(text: str):
    columns = [{"name": "dose", "type": "int", "optional": False}]
    return parse_workbook(ParseWorkbook(collection_type="sample_sheet", column_definitions=columns, content=text))


for header in HEADERS:
    print(f"{header:24} {column_title_to_target_type(header)}")

a = LINK % "a"
show("Rule-based, list", fetch, "List Identifier,URI,Urine", f"s1,{a},yes")
show("Rule-based, datasets", fetch, "Name,URI,Urine", f"s1,{a},yes")
show("Rule-based, file type", fetch, "List Identifier,URI,Genotype,File type", f"s1,{a},wt,bed")
show("Rule-based, genome", fetch, "Name,URI,Genome size,Genome", f"s1,{a},3.1 Gb,hg38")
show("Rule-based, unknown header", fetch, "Name,URI,Notes,Genome", f"s1,{a},first try,hg38")
for extra, value in [("Urine", "yes"), ("Download URL", "https://portal.example.org/1"), ("Genotype", "wt"), ("Patient name", "P1")]:
    show("Sample sheet", sample_sheet, f"URI,Element identifier,dose,{extra}", f"{a},s1,1,{value}")

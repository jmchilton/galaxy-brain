"""Compare today's header matching with the proposed rule, on headers to keep, to drop and to decide about.

A sketch to test the rule, not the implementation. Run it like reproduce.py.
"""

import re

from galaxy.model.dataset_collections.rule_target_columns import (
    COLUMN_TITLE_PREFIXES,
    column_title_to_target_type,
)
from galaxy.model.dataset_collections.rule_target_models import COMMON_COLUMN_TARGETS

# Spellings from Galaxy's templates, help sheet, tests and examples. header_spellings.md says where each is from.
KEEP = """URI|URL|uri|url|URI 1|URI 2|URI 3|URI_1|url1|URI 1 (Forward)|URI 2 (Reverse)|URI 2 (Optional/Reverse)
URI 2 (Optional)|forward_url|reverse_url|url deferred|deferred url|Name|NAME|List Identifier|LIST IDENTIFIER
List Identifier 1|List Identifier 2|Outer List Identifier|Inner List Identifier|Paired Identifier
Paired Identifier (Optional)|Collection Name|List Name|listname|genome|Genome|Genome Build|build|dbkey|DB Key|Type|TYPE
file type|File type|file extension|extension|Info|tag|Tags|grouptag|Group Tag|nametag|Name Tag|MD5|MD5Sum|MD5 Hash|Hash MD5
MD5 - Sum - 1 |MD5 Sum - 2|MD5 Sum 1 (Forward)|MD5 Sum 2 (Reverse)|SHA1|SHA-1 Sum|SHA-1 Hash|Hash SHA-1|SHA256|SHA-256 Sum
SHA-256 Hash|Hash SHA-256|SHA512|SHA-512 Sum|SHA-512 Hash|Hash SHA-512|SHA-512 - 1|SHA-512 - 2|General Purpose Tag|Hash (MD5)
Hash (SHA1)|Hash (SHA256)|Hash (SHA512)""".replace("\n", "|").split("|")
for target in COMMON_COLUMN_TARGETS:
    KEEP += target.example_column_names or []

DROP = """Urine|Uridine|Uric acid|Urinary pH|Sample type|Cell type|Library type|Genotype|Phenotype|Serotype|Typed by
Extension temperature|Patient name|Strain name|Species name|File name|Genome size|Genome coverage|Build date
Informed consent|Sample info|Barcode tag""".replace("\n", "|").split("|")

DECIDE = """Sample name|Dataset name|Data type|Datatype|Galaxy file type|Reference genome|Genome assembly|FASTQ URL
Download URL|R1 URL|md5_url|MD5 checksum|Checksum (MD5)|Name Tag 1|URL deferred 1|Paired Indicator
Group tags|Name tags""".replace("\n", "|").split("|")

TITLES = {
    **COLUMN_TITLE_PREFIXES,
    "tags": "tags",
    "generalpurposetag": "tags",
    "grouptags": "group_tags",
    "nametags": "name_tag",
    "md5hash": "hash_md5",
    "datatype": "file_type",
    "galaxyfiletype": "file_type",
    "referencegenome": "dbkey",
    "pairedindicator": "paired_identifier",
}
# Too common in lab sheets to mean anything as a part of a header.
ONLY_AS_WHOLE_TITLE = {"name", "type", "genome", "build", "info", "tag", "tags", "extension"}


def proposed(title: str):
    words = re.findall(r"[a-z0-9]+", title.lower().replace("optional", ""))
    squeezed = "".join(words)
    if squeezed in TITLES:
        return TITLES[squeezed]
    without_position = re.sub("forward|reverse|inner|outer", "", squeezed)
    for whole_title in (without_position, re.sub(r"\d$", "", without_position)):
        if whole_title in TITLES:
            return TITLES[whole_title]
    for key, target_type in TITLES.items():
        if key not in ONLY_AS_WHOLE_TITLE:
            for i in range(1, len(words)):
                if key in ("".join(words[:i]), "".join(words[i:])):
                    return target_type
    return None


for label, headers in (("KEEP", KEEP), ("DROP", DROP), ("DECIDE", DECIDE)):
    headers = list(dict.fromkeys(headers))
    print(f"\n{label}: {len(headers)} headers")
    for header in headers:
        before, after = column_title_to_target_type(header), proposed(header)
        if label != "KEEP" or before != after:
            print(f"  {header:24} {before or '-':18} {after or '-'}")

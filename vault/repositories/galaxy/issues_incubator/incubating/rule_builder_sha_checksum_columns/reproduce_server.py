"""What the server does with the checksums the rule builder sends, and with two links in a row.

Run with Galaxy's virtualenv: PYTHONPATH=<galaxy>/lib python reproduce_server.py
"""

import base64

from pydantic import ValidationError

from galaxy.model.dataset_collections.types.sample_sheet_workbook import (
    parse_workbook,
    ParseWorkbook,
)
from galaxy.schema.fetch_data import UrlDataElement
from galaxy.tools.fetch.workbooks import (
    parse,
    ParseFetchWorkbook,
)

print("Names of hash functions in a fetch request:")
for name in ["MD5", "SHA1", "SHA-1", "SHA256", "SHA-256", "SHA512", "SHA-512"]:
    element = {"src": "url", "url": "https://example.org/a.txt", "hashes": [{"hash_function": name, "hash_value": "abc"}]}
    try:
        UrlDataElement(**element)
        print(f"  {name}: accepted")
    except ValidationError as e:
        print(f"  {name}: refused, {sorted({error['msg'] for error in e.errors() if 'hash_function' in error['loc']})}")


def show(title, header, row):
    content = base64.b64encode(f"{header}\n{row}\n".encode()).decode()
    parsed = parse(ParseFetchWorkbook(content=content))
    print(title)
    for parsed_row in parsed.rows:
        print(f"  {parsed_row}")


links = "https://example.org/1.fq,https://example.org/2.fq"
show("Two links and one checksum column:", "List Identifier,URI 1,URI 2,SHA256", f"s1,{links},forward")
show("Two links and two checksum columns:", "List Identifier,URI 1,URI 2,SHA256 1,SHA256 2", f"s1,{links},forward,reverse")

payload = ParseWorkbook(
    collection_type="sample_sheet:paired",
    column_definitions=[],
    content=base64.b64encode(f"URI 1,URI 2,Element identifier,MD5 1,MD5 2\n{links},s1,forward,reverse\n".encode()).decode(),
)
sample_sheet = parse_workbook(payload)
print("The same two checksum columns in a paired sample sheet:")
print(f"  {sample_sheet.rows[0]}")
print(f"  {[(column.title, column.type, column.type_index) for column in sample_sheet.extra_columns]}")

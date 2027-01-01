"""The sample sheet parser accepts repeated and empty identifiers. Run with PYTHONPATH=lib."""
import base64

from galaxy.model.dataset_collections.types.sample_sheet_workbook import (
    parse_workbook,
    ParseWorkbook,
)

COLUMNS = [{"type": "string", "name": "condition", "optional": False, "default_value": "none"}]
SHEET = """URI\tElement identifier\tcondition
https://example.org/s1/quant.sf\tquant\tcontrol
https://example.org/s2/quant.sf\tquant\ttreated
https://example.org/s3/quant.sf\t\ttreated
"""
payload = ParseWorkbook(
    collection_type="sample_sheet",
    column_definitions=COLUMNS,
    content=base64.b64encode(SHEET.encode()).decode(),
    prefix_columns_type="URI",
)
for row in parse_workbook(payload).rows:
    print(row)

"""Utility for exporting extraction results to Excel format."""

import json
import os

import pandas as pd


def flatten_to_excel(json_file_path: str, excel_file_path: str) -> str:
    """
    Flatten RFP extraction results from JSON to Excel format.

    Creates one row per SKU match, preserving all original product description fields.

    Args:
        json_file_path: Path to the JSON file containing extraction results
        excel_file_path: Path where the Excel file should be saved

    Returns:
        Path to the created Excel file

    Raises:
        FileNotFoundError: If the JSON file doesn't exist
    """
    # Check if JSON file exists
    if not os.path.exists(json_file_path):
        raise FileNotFoundError(f"JSON file not found at {json_file_path}")

    # Read JSON file
    print(f"📖 Reading extraction results from {json_file_path}")
    with open(json_file_path, "r", encoding="utf-8") as f:
        extraction_results = json.load(f)

    # Flatten the data structure
    flattened_rows = []

    for result_idx, result in enumerate(extraction_results):
        products = result.get("products", [])

        for product in products:
            rfp_product = product.get("rfp_product", {})
            catalogue_matches = product.get("catalogue_matches", [])

            # Extract RFP product fields
            rfp_product_name = rfp_product.get("product_name", "")
            rfp_product_description = rfp_product.get("product_description", "")
            rfp_position_number = rfp_product.get("position_number", "")

            # If there are no catalogue matches, create a row with empty match fields
            if not catalogue_matches:
                flattened_rows.append(
                    {
                        "rfp_product_name": rfp_product_name,
                        "rfp_product_description": rfp_product_description,
                        "rfp_position_number": rfp_position_number,
                        "sku": "NO_MATCH",
                        "matched_product_name": "",
                        "match_score": "NONE",
                        "dimension_match": "",
                        "source_page": "",
                        "confidence": 0.0,
                    }
                )
            else:
                # Create one row per catalogue match
                for match in catalogue_matches:
                    flattened_rows.append(
                        {
                            "rfp_product_name": rfp_product_name,
                            "rfp_product_description": rfp_product_description,
                            "rfp_position_number": rfp_position_number,
                            "sku": match.get("sku", ""),
                            "matched_product_name": match.get("product_name", ""),
                            "match_score": match.get("match_score", ""),
                            "dimension_match": match.get("dimension_match", ""),
                            "source_page": match.get("source_page", ""),
                            "confidence": match.get("confidence", 0.0),
                        }
                    )

    # Create DataFrame
    df = pd.DataFrame(flattened_rows)

    # Ensure output directory exists
    os.makedirs(os.path.dirname(excel_file_path), exist_ok=True)

    # Export to Excel with formatting
    with pd.ExcelWriter(excel_file_path, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Extraction Results")

        # Get the workbook and worksheet
        workbook = writer.book
        worksheet = writer.sheets["Extraction Results"]

        # Freeze the header row
        worksheet.freeze_panes = "A2"

        # Auto-adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter

            for cell in column:
                try:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                except:
                    pass

            # Set column width (with a max of 80 for readability)
            adjusted_width = min(max_length + 2, 80)
            worksheet.column_dimensions[column_letter].width = adjusted_width

        # Bold the header row
        for cell in worksheet[1]:
            cell.font = cell.font.copy(bold=True)

    print(f"✅ Exported {len(flattened_rows)} rows to {excel_file_path}")
    print(f"📊 Total unique RFP products: {len(df['rfp_product_name'].unique())}")
    print(f"📦 Total SKU matches: {len(df[df['sku'] != 'NO_MATCH'])}")

    return excel_file_path

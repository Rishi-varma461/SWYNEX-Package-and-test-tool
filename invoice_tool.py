import csv
import argparse
import sys
from pathlib import Path


REQUIRED_COLUMNS = [
    "invoice_id",
    "date",
    "customer_code",
    "quantity",
    "unit_price",
    "tax_rate"
]


def process_invoices(input_file, output_file):
    input_path = Path(input_file)

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_file}")

    with input_path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("Input CSV is empty or has no header.")

        missing_columns = [
            column for column in REQUIRED_COLUMNS
            if column not in reader.fieldnames
        ]

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

        valid_records = []
        seen_ids = set()
        rejected_count = 0

        for row in reader:
            if not row or all(
                not str(value or "").strip()
                for value in row.values()
            ):
                rejected_count += 1
                continue

            invoice_id = (row.get("invoice_id") or "").strip()

            if not invoice_id:
                rejected_count += 1
                continue

            if invoice_id in seen_ids:
                print(f"Duplicate invoice rejected: {invoice_id}")
                rejected_count += 1
                continue

            if any(
                not (row.get(column) or "").strip()
                for column in REQUIRED_COLUMNS
            ):
                rejected_count += 1
                continue

            try:
                quantity = float(row["quantity"])
                unit_price = float(row["unit_price"])
                tax_rate = float(row["tax_rate"])

                if quantity <= 0 or unit_price < 0 or tax_rate < 0:
                    raise ValueError("Invalid numeric value")

            except ValueError:
                rejected_count += 1
                continue

            seen_ids.add(invoice_id)
            valid_records.append(row)

    if not valid_records:
        raise ValueError("No valid invoice records found.")

    with Path(output_file).open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=REQUIRED_COLUMNS
        )
        writer.writeheader()
        writer.writerows(valid_records)

    print("Invoice processing completed successfully!")
    print(f"Accepted records: {len(valid_records)}")
    print(f"Rejected records: {rejected_count}")
    print(f"Output file: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Python Invoice Processing Tool"
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to input invoice CSV file"
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Path to output CSV file"
    )

    args = parser.parse_args()

    try:
        process_invoices(args.input, args.output)

    except (FileNotFoundError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
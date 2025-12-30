#!/usr/bin/env python3
"""
Vendor Data Parser and Validator
Ensures data integrity before processing
"""

import csv
import re
from pathlib import Path

def parse_currency(value: str) -> float:
    """Convert currency string to float, handling various formats."""
    if not value or value.strip() == '':
        return 0.0
    # Remove $, commas, quotes, and whitespace
    cleaned = re.sub(r'[\$,\"\s]', '', value.strip())
    try:
        return float(cleaned)
    except ValueError:
        print(f"Warning: Could not parse currency value: '{value}'")
        return 0.0

def load_vendor_data(filepath: str) -> list[dict]:
    """Load and parse vendor CSV data with validation."""
    vendors = []

    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)

        print(f"Header columns: {header}")
        print(f"Number of columns: {len(header)}")

        for row_num, row in enumerate(reader, start=2):
            if len(row) < 3:
                print(f"Warning: Row {row_num} has insufficient columns: {row}")
                continue

            vendor_name = row[0].strip()

            # Skip blank or empty vendor names
            if not vendor_name or vendor_name.lower() == '(blank)':
                print(f"Skipping row {row_num}: blank vendor name")
                continue

            cost_str = row[2].strip() if len(row) > 2 else '0'
            cost = parse_currency(cost_str)

            vendors.append({
                'row_num': row_num,
                'vendor_name': vendor_name,
                'cost_usd': cost,
                'cost_original': cost_str,
                'department': '',
                'description': '',
                'recommendation': ''
            })

    return vendors

def validate_data(vendors: list[dict]) -> dict:
    """Validate data integrity and return statistics."""
    stats = {
        'total_vendors': len(vendors),
        'total_spend': sum(v['cost_usd'] for v in vendors),
        'vendors_with_zero_cost': sum(1 for v in vendors if v['cost_usd'] == 0),
        'duplicate_names': [],
        'max_spend_vendor': None,
        'min_spend_vendor': None
    }

    # Check for duplicates
    name_counts = {}
    for v in vendors:
        name_lower = v['vendor_name'].lower()
        name_counts[name_lower] = name_counts.get(name_lower, 0) + 1

    stats['duplicate_names'] = [name for name, count in name_counts.items() if count > 1]

    # Find max/min
    if vendors:
        sorted_by_cost = sorted(vendors, key=lambda x: x['cost_usd'], reverse=True)
        stats['max_spend_vendor'] = sorted_by_cost[0]
        stats['min_spend_vendor'] = sorted_by_cost[-1]

    return stats

def main():
    filepath = '/Users/jbbrack03/Crossover_Project/A - TEMPLATE - RWA - Vendor Spend Strategy (NAME) - Vendor Analysis Assessment.csv'

    print("=" * 60)
    print("VENDOR DATA PARSING AND VALIDATION")
    print("=" * 60)

    vendors = load_vendor_data(filepath)
    stats = validate_data(vendors)

    print(f"\n{'=' * 60}")
    print("VALIDATION RESULTS")
    print("=" * 60)
    print(f"Total vendors loaded: {stats['total_vendors']}")
    print(f"Total spend: ${stats['total_spend']:,.2f}")
    print(f"Vendors with zero cost: {stats['vendors_with_zero_cost']}")
    print(f"Duplicate vendor names: {len(stats['duplicate_names'])}")

    if stats['duplicate_names']:
        print(f"  Duplicates: {stats['duplicate_names']}")

    if stats['max_spend_vendor']:
        print(f"\nHighest spend: {stats['max_spend_vendor']['vendor_name']} - ${stats['max_spend_vendor']['cost_usd']:,.2f}")
    if stats['min_spend_vendor']:
        print(f"Lowest spend: {stats['min_spend_vendor']['vendor_name']} - ${stats['min_spend_vendor']['cost_usd']:,.2f}")

    # Output vendor list for verification
    print(f"\n{'=' * 60}")
    print("TOP 20 VENDORS BY SPEND")
    print("=" * 60)
    sorted_vendors = sorted(vendors, key=lambda x: x['cost_usd'], reverse=True)
    for i, v in enumerate(sorted_vendors[:20], 1):
        print(f"{i:3}. ${v['cost_usd']:>12,.2f} - {v['vendor_name']}")

    # Save parsed data for next step
    import json
    output_path = '/Users/jbbrack03/Crossover_Project/output/parsed_vendors.json'
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(vendors, f, indent=2, ensure_ascii=False)
    print(f"\nParsed data saved to: {output_path}")

    return vendors, stats

if __name__ == '__main__':
    main()

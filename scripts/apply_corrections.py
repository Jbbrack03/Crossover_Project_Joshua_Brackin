#!/usr/bin/env python3
"""
Apply Manual Corrections Based on Validation Review
These corrections are based on web research of actual vendor businesses
"""

import json
from pathlib import Path

# Corrections based on validation research
# Format: vendor_name_lower: (correct_department, correct_description, recommendation)
CORRECTIONS = {
    # ERROR: Was classified as Facilities, actually a Salesforce app developer
    'cloudcrossing bvba': (
        'Engineering',
        'Salesforce document automation apps (PDF Butler, Collaboration Butler)',
        'Optimize'
    ),

    # ERROR: Was classified as Finance, actually HR/leadership consulting
    'big frontier pty ltd (cult of monday)': (
        'HR & People',
        'Leadership development and organizational consulting firm',
        'Optimize'
    ),

    # ERROR: Was classified as Finance, actually finance recruitment
    'harmonic group limited': (
        'HR & People',
        'Finance and operations recruitment agency (B Corp certified)',
        'Consolidate'  # Could consolidate with other recruiters
    ),

    # ERROR: Was classified as Finance, actually IT/Atlassian consulting
    'veniture d.o.o.': (
        'Engineering',
        'Atlassian solutions and DevOps consultancy (now part of Adaptavist)',
        'Optimize'
    ),

    # REVIEW: Industry association - changing to G&A (membership fees)
    'tmforum': (
        'G&A',
        'Telecommunications industry association membership',
        'Optimize'
    ),

    # Duplicate entry flag - both are same company
    'navan, inc': (
        'Travel & Expenses',
        'Corporate travel and expense management (duplicate entry with Navan Tripactions)',
        'Consolidate'  # Flag as duplicate
    ),
}


def apply_corrections():
    """Apply corrections to the classified vendor data."""
    input_path = Path('/Users/jbbrack03/Crossover_Project/output/classified_vendors_final.json')
    with open(input_path, 'r', encoding='utf-8') as f:
        vendors = json.load(f)

    print("Applying corrections based on validation research...")
    print("=" * 70)

    corrections_made = 0
    for v in vendors:
        name_lower = v['vendor_name'].lower()
        if name_lower in CORRECTIONS:
            old_dept = v['department']
            new_dept, new_desc, new_rec = CORRECTIONS[name_lower]

            print(f"\nCorrecting: {v['vendor_name']}")
            print(f"  Spend: ${v['cost_usd']:,.2f}")
            print(f"  Department: {old_dept} -> {new_dept}")
            print(f"  Description: {new_desc}")
            print(f"  Recommendation: {new_rec}")

            v['department'] = new_dept
            v['description'] = new_desc
            v['recommendation'] = new_rec
            v['validation_note'] = f'Corrected from {old_dept} based on web research'
            corrections_made += 1

    print(f"\n{'=' * 70}")
    print(f"Total corrections applied: {corrections_made}")

    # Save corrected data
    output_path = Path('/Users/jbbrack03/Crossover_Project/output/classified_vendors_validated.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(vendors, f, indent=2, ensure_ascii=False)
    print(f"Saved to: {output_path}")

    # Print updated summary
    dept_counts = {}
    dept_spend = {}
    for v in vendors:
        dept = v['department']
        dept_counts[dept] = dept_counts.get(dept, 0) + 1
        dept_spend[dept] = dept_spend.get(dept, 0) + v['cost_usd']

    print(f"\n{'=' * 70}")
    print("UPDATED CLASSIFICATION SUMMARY")
    print("=" * 70)
    for dept in sorted(dept_counts.keys()):
        print(f"{dept:25} | {dept_counts[dept]:4} vendors | ${dept_spend[dept]:>12,.2f}")

    return vendors


if __name__ == '__main__':
    apply_corrections()

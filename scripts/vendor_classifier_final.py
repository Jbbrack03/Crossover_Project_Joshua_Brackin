#!/usr/bin/env python3
"""
Vendor Classification - Final Pass
Handles the remaining 12 vendors
"""

import json
from pathlib import Path

# Final manual classifications for remaining vendors
FINAL_CLASSIFICATIONS = {
    'telefã³nica compras electrã³nicas s.l.': ('IT & Security', 'Spanish telecommunications procurement services', 'Consolidate'),
    'oâ€™donnell salzano lawyers': ('Legal', 'Legal services', 'Optimize'),
    'united flow ltd (the goodness project)': ('HR & People', 'Employee wellness program', 'Optimize'),
    'pink ribbon shop': ('G&A', 'Charity merchandise/promotional items', 'Optimize'),
    'clime india private limited': ('Finance & Accounting', 'Corporate compliance and secretarial services', 'Optimize'),
    'etm concessions ltd': ('G&A', 'Catering and concessions services', 'Optimize'),
    'the cycle gap adyar': ('HR & People', 'Cycle to work scheme provider', 'Optimize'),
    'magic mountain saloon': ('G&A', 'Entertainment venue', 'Terminate'),
    'australian taxation office (ato)': ('Finance & Accounting', 'Australian government tax authority', 'Optimize'),
    'specijalisticka ordinacija medicine rada i sporta ina kardos': ('HR & People', 'Occupational health clinic (Croatia)', 'Consolidate'),
    'specijalisticka ordinacija medicine rada helena blazic': ('HR & People', 'Occupational health clinic (Croatia)', 'Consolidate'),
    'ustanova za medicinu rada i sporta dr. novacki': ('HR & People', 'Occupational health clinic (Croatia)', 'Consolidate'),
}


def main():
    # Load pass 2 results
    input_path = Path('/Users/jbbrack03/Crossover_Project/output/classified_vendors_pass2.json')
    with open(input_path, 'r', encoding='utf-8') as f:
        vendors = json.load(f)

    print(f"Loaded {len(vendors)} vendors")

    # Apply final classifications
    classified = 0
    for v in vendors:
        if v['department'] == 'NEEDS_REVIEW':
            name_lower = v['vendor_name'].lower()
            if name_lower in FINAL_CLASSIFICATIONS:
                v['department'], v['description'], v['recommendation'] = FINAL_CLASSIFICATIONS[name_lower]
                classified += 1
                print(f"Classified: {v['vendor_name']} -> {v['department']}")

    # Check for any remaining
    remaining = [v for v in vendors if v['department'] == 'NEEDS_REVIEW']
    print(f"\nClassified: {classified}")
    print(f"Remaining: {len(remaining)}")

    if remaining:
        print("\nSTILL UNCLASSIFIED:")
        for v in remaining:
            print(f"  {v['vendor_name']}")

    # Final summary
    dept_counts = {}
    dept_spend = {}
    for v in vendors:
        dept = v['department']
        dept_counts[dept] = dept_counts.get(dept, 0) + 1
        dept_spend[dept] = dept_spend.get(dept, 0) + v['cost_usd']

    print("\n" + "=" * 70)
    print("FINAL CLASSIFICATION SUMMARY")
    print("=" * 70)
    total_vendors = 0
    total_spend = 0
    for dept in sorted(dept_counts.keys()):
        print(f"{dept:25} | {dept_counts[dept]:4} vendors | ${dept_spend[dept]:>12,.2f}")
        total_vendors += dept_counts[dept]
        total_spend += dept_spend[dept]

    print("-" * 70)
    print(f"{'TOTAL':25} | {total_vendors:4} vendors | ${total_spend:>12,.2f}")

    # Save final results
    output_path = Path('/Users/jbbrack03/Crossover_Project/output/classified_vendors_final.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(vendors, f, indent=2, ensure_ascii=False)
    print(f"\nFinal results saved to: {output_path}")

    return vendors


if __name__ == '__main__':
    main()

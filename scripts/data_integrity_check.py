#!/usr/bin/env python3
"""
Data Integrity & Math Verification Agent
Validates data consistency across all output files.
"""

import json
import csv
from collections import Counter
from pathlib import Path

OUTPUT_DIR = Path("/Users/jbbrack03/Crossover_Project/output")

def load_json(filename):
    """Load JSON file from output directory."""
    with open(OUTPUT_DIR / filename, 'r', encoding='utf-8') as f:
        return json.load(f)

def count_csv_rows(filename):
    """Count data rows in CSV file (excluding header)."""
    with open(OUTPUT_DIR / filename, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)  # Skip header
        return sum(1 for row in reader), header

def main():
    print("=" * 70)
    print("DATA INTEGRITY & MATH VERIFICATION REPORT")
    print("=" * 70)

    report = {
        "vendor_count": {},
        "total_spend": {},
        "recommendation_counts": {},
        "department_counts": {},
        "data_integrity_score": 10,
        "discrepancies": []
    }

    # Load all data files
    vendors = load_json("final_validated_vendors.json")
    summary = load_json("validation_summary.json")
    opportunities = load_json("strategic_opportunities.json")

    csv_row_count, csv_header = count_csv_rows("final_vendor_analysis.csv")

    # =========================================================================
    # 1. VENDOR COUNT CONSISTENCY
    # =========================================================================
    print("\n1. VENDOR COUNT CONSISTENCY")
    print("-" * 40)

    json_count = len(vendors)
    summary_count = summary.get("total_vendors", 0)
    opportunities_count = opportunities.get("total_vendors", 0)

    print(f"   final_validated_vendors.json: {json_count}")
    print(f"   validation_summary.json:      {summary_count}")
    print(f"   strategic_opportunities.json: {opportunities_count}")
    print(f"   final_vendor_analysis.csv:    {csv_row_count}")

    all_counts_match = (json_count == summary_count == opportunities_count == csv_row_count == 385)

    report["vendor_count"] = {
        "json": json_count,
        "csv": csv_row_count,
        "summary": summary_count,
        "opportunities": opportunities_count,
        "expected": 385,
        "match": all_counts_match
    }

    if not all_counts_match:
        report["discrepancies"].append(f"Vendor count mismatch: JSON={json_count}, CSV={csv_row_count}, Summary={summary_count}, Expected=385")
        report["data_integrity_score"] -= 2
        print(f"   [FAIL] Counts do not all match expected 385")
    else:
        print(f"   [PASS] All counts match: 385 vendors")

    # =========================================================================
    # 2. TOTAL SPEND CALCULATION
    # =========================================================================
    print("\n2. TOTAL SPEND CALCULATION")
    print("-" * 40)

    calculated_spend = sum(v.get("cost_usd", 0) for v in vendors)
    stated_spend = 7887222.0
    summary_spend = summary.get("total_spend", 0)
    opportunities_spend = opportunities.get("total_annual_spend", 0)

    spend_diff = abs(calculated_spend - stated_spend)
    spend_match = spend_diff < 1  # Allow for rounding

    print(f"   Calculated from JSON:         ${calculated_spend:,.2f}")
    print(f"   Stated in validation_summary: ${summary_spend:,.2f}")
    print(f"   Stated in strategic_opps:     ${opportunities_spend:,.2f}")
    print(f"   Expected value:               ${stated_spend:,.2f}")
    print(f"   Difference:                   ${spend_diff:,.2f}")

    report["total_spend"] = {
        "calculated": calculated_spend,
        "stated": stated_spend,
        "summary_stated": summary_spend,
        "opportunities_stated": opportunities_spend,
        "difference": spend_diff,
        "match": spend_match
    }

    if not spend_match:
        report["discrepancies"].append(f"Total spend mismatch: calculated={calculated_spend}, stated={stated_spend}")
        report["data_integrity_score"] -= 2
        print(f"   [FAIL] Spend calculation does not match")
    else:
        print(f"   [PASS] Total spend verified")

    # =========================================================================
    # 3. RECOMMENDATION COUNT ACCURACY
    # =========================================================================
    print("\n3. RECOMMENDATION COUNT ACCURACY")
    print("-" * 40)

    # Calculate from JSON
    calc_recs = Counter(v.get("recommendation", "Unknown") for v in vendors)

    # Stated values
    stated_recs = {
        "Optimize": 344,
        "Terminate": 22,
        "Consolidate": 16,
        "Retain": 3
    }

    summary_recs = summary.get("recommendations", {})

    print(f"   {'Category':<15} {'Calculated':<12} {'Summary':<12} {'Expected':<12} {'Match':<8}")
    print(f"   {'-'*15} {'-'*12} {'-'*12} {'-'*12} {'-'*8}")

    recs_match = True
    for rec in ["Optimize", "Terminate", "Consolidate", "Retain"]:
        calc = calc_recs.get(rec, 0)
        summ = summary_recs.get(rec, 0)
        expected = stated_recs[rec]
        match = calc == summ == expected
        if not match:
            recs_match = False
        status = "PASS" if match else "FAIL"
        print(f"   {rec:<15} {calc:<12} {summ:<12} {expected:<12} [{status}]")

    report["recommendation_counts"] = {
        "calculated": dict(calc_recs),
        "stated": stated_recs,
        "summary": summary_recs,
        "match": recs_match
    }

    if not recs_match:
        report["discrepancies"].append(f"Recommendation count mismatch: calculated={dict(calc_recs)}, expected={stated_recs}")
        report["data_integrity_score"] -= 2

    # Verify recommendation spend totals
    print("\n   Recommendation Spend Breakdown:")
    rec_spend = {}
    for rec in ["Optimize", "Terminate", "Consolidate", "Retain"]:
        total = sum(v.get("cost_usd", 0) for v in vendors if v.get("recommendation") == rec)
        rec_spend[rec] = total
        print(f"   {rec:<15} ${total:,.2f}")

    print(f"   {'TOTAL':<15} ${sum(rec_spend.values()):,.2f}")

    # Compare with strategic_opportunities recommendations_summary
    opps_recs = opportunities.get("recommendations_summary", {})
    print("\n   Comparison with strategic_opportunities.json:")
    for rec in ["Optimize", "Terminate", "Consolidate", "Retain"]:
        opps_count = opps_recs.get(rec, {}).get("count", 0)
        opps_spend = opps_recs.get(rec, {}).get("spend", 0)
        calc_count = calc_recs.get(rec, 0)
        print(f"   {rec}: count={calc_count} vs {opps_count}, spend=${rec_spend.get(rec, 0):,.2f} vs ${opps_spend:,.2f}")

    # =========================================================================
    # 4. DEPARTMENT COUNT ACCURACY
    # =========================================================================
    print("\n4. DEPARTMENT COUNT ACCURACY")
    print("-" * 40)

    # Calculate from JSON
    calc_depts = Counter(v.get("department", "Unknown") for v in vendors)

    # From validation_summary
    summary_depts = summary.get("departments", {})

    # Expected values from the taxonomy
    allowed_depts = [
        "Engineering", "Sales & Marketing", "Finance & Accounting", "Legal",
        "HR & People", "Facilities & Real Estate", "G&A", "IT & Security",
        "Insurance", "Travel & Expenses"
    ]

    print(f"   {'Department':<25} {'Calculated':<12} {'Summary':<12} {'Match':<8}")
    print(f"   {'-'*25} {'-'*12} {'-'*12} {'-'*8}")

    depts_match = True
    all_depts = set(list(calc_depts.keys()) + list(summary_depts.keys()))

    for dept in sorted(all_depts):
        calc = calc_depts.get(dept, 0)
        summ = summary_depts.get(dept, 0)
        match = calc == summ
        if not match:
            depts_match = False
        status = "PASS" if match else "FAIL"

        # Check if department is in allowed taxonomy
        taxonomy_status = "" if dept in allowed_depts else " [NON-STANDARD]"
        print(f"   {dept:<25} {calc:<12} {summ:<12} [{status}]{taxonomy_status}")

    total_calc = sum(calc_depts.values())
    total_summ = sum(summary_depts.values())
    print(f"   {'-'*25} {'-'*12} {'-'*12}")
    print(f"   {'TOTAL':<25} {total_calc:<12} {total_summ:<12}")

    # Check for non-standard departments
    non_standard_depts = [d for d in calc_depts.keys() if d not in allowed_depts]
    if non_standard_depts:
        print(f"\n   WARNING: Non-standard departments found: {non_standard_depts}")
        report["discrepancies"].append(f"Non-standard departments in data: {non_standard_depts}")
        report["data_integrity_score"] -= 1

    report["department_counts"] = {
        "calculated": dict(calc_depts),
        "stated": dict(summary_depts),
        "non_standard_departments": non_standard_depts,
        "match": depts_match
    }

    if not depts_match:
        report["discrepancies"].append(f"Department count mismatch")
        report["data_integrity_score"] -= 1

    # =========================================================================
    # 5. JSON/CSV CONSISTENCY CHECK
    # =========================================================================
    print("\n5. JSON/CSV CONSISTENCY CHECK")
    print("-" * 40)

    # Load CSV for spot checks
    csv_data = []
    with open(OUTPUT_DIR / "final_vendor_analysis.csv", 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        csv_data = list(reader)

    # Create lookup by vendor name from JSON
    json_lookup = {v["vendor_name"]: v for v in vendors}

    # Spot check first 10, last 10, and 10 random vendors
    spot_checks = csv_data[:10] + csv_data[-10:]

    consistency_issues = []
    print(f"   Checking {len(spot_checks)} vendor records...")

    # Map CSV column names to JSON field names
    csv_to_json_fields = [
        ("Department", "department"),
        ("Recommendation", "recommendation"),
        ("Description", "description")
    ]

    for csv_vendor in spot_checks:
        # CSV uses "Vendor Name" with space
        vendor_name = csv_vendor.get("Vendor Name", csv_vendor.get("vendor_name", ""))
        if vendor_name in json_lookup:
            json_vendor = json_lookup[vendor_name]

            for csv_field, json_field in csv_to_json_fields:
                csv_val = csv_vendor.get(csv_field, "")
                json_val = json_vendor.get(json_field, "")
                if csv_val != json_val:
                    consistency_issues.append(f"{vendor_name}: {csv_field} mismatch (CSV='{csv_val}' vs JSON='{json_val}')")

    if consistency_issues:
        print(f"   [FAIL] Found {len(consistency_issues)} inconsistencies:")
        for issue in consistency_issues[:5]:
            print(f"      - {issue}")
        if len(consistency_issues) > 5:
            print(f"      ... and {len(consistency_issues) - 5} more")
        report["discrepancies"].extend(consistency_issues)
        report["data_integrity_score"] -= 1
    else:
        print(f"   [PASS] All spot-checked records match between JSON and CSV")

    # =========================================================================
    # 6. CONFIDENCE FIELD VALIDATION
    # =========================================================================
    print("\n6. CONFIDENCE FIELD VALIDATION")
    print("-" * 40)

    confidence_counts = Counter(v.get("confidence", "MISSING") for v in vendors)
    print(f"   Confidence distribution:")
    for conf, count in sorted(confidence_counts.items()):
        print(f"      {conf}: {count}")

    non_high = {k: v for k, v in confidence_counts.items() if k != "HIGH"}
    if non_high:
        print(f"   [FAIL] Found non-HIGH confidence vendors")
        report["discrepancies"].append(f"Non-HIGH confidence vendors: {non_high}")
        report["data_integrity_score"] -= 1
    else:
        print(f"   [PASS] All vendors have HIGH confidence")

    # =========================================================================
    # 7. REQUIRED FIELDS CHECK
    # =========================================================================
    print("\n7. REQUIRED FIELDS CHECK")
    print("-" * 40)

    required_fields = ["vendor_name", "department", "description", "recommendation", "confidence", "cost_usd"]
    missing_fields_count = 0

    for v in vendors:
        for field in required_fields:
            if field not in v or v[field] is None or v[field] == "":
                missing_fields_count += 1
                if missing_fields_count <= 5:
                    print(f"   Missing {field} in vendor: {v.get('vendor_name', 'Unknown')}")

    if missing_fields_count > 0:
        print(f"   [FAIL] {missing_fields_count} missing required field values")
        report["discrepancies"].append(f"{missing_fields_count} missing required field values")
        report["data_integrity_score"] -= 1
    else:
        print(f"   [PASS] All required fields populated")

    # =========================================================================
    # FINAL REPORT
    # =========================================================================
    print("\n" + "=" * 70)
    print("FINAL DATA INTEGRITY REPORT")
    print("=" * 70)

    # Ensure score doesn't go below 0
    report["data_integrity_score"] = max(0, report["data_integrity_score"])

    print(f"\nDATA INTEGRITY SCORE: {report['data_integrity_score']}/10")

    print(f"\nSUMMARY:")
    print(f"   Vendor Count Match:        {'PASS' if report['vendor_count'].get('match') else 'FAIL'}")
    print(f"   Total Spend Match:         {'PASS' if report['total_spend'].get('match') else 'FAIL'}")
    print(f"   Recommendation Match:      {'PASS' if report['recommendation_counts'].get('match') else 'FAIL'}")
    print(f"   Department Match:          {'PASS' if report['department_counts'].get('match') else 'FAIL'}")

    if report["discrepancies"]:
        print(f"\nDISCREPANCIES FOUND ({len(report['discrepancies'])}):")
        for d in report["discrepancies"]:
            print(f"   - {d}")
    else:
        print(f"\nNO DISCREPANCIES FOUND")

    # Save report
    report_path = OUTPUT_DIR / "data_integrity_report.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    print(f"\nReport saved to: {report_path}")

    return report

if __name__ == "__main__":
    main()

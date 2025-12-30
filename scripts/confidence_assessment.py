#!/usr/bin/env python3
"""
Assess confidence level for each vendor classification.
Categorize into HIGH (100% certain) vs NEEDS_RESEARCH
"""

import json
from pathlib import Path

# Vendors we are 100% confident about (well-known global companies)
HIGH_CONFIDENCE_PATTERNS = {
    # Major SaaS/Tech - universally known
    'salesforce': ('Sales & Marketing', 'Customer relationship management (CRM) platform'),
    'amazon web services': ('Engineering', 'Cloud infrastructure and computing services'),
    'aws': ('Engineering', 'Cloud infrastructure and computing services'),
    'microsoft': ('IT & Security', 'Enterprise software and cloud services'),
    'google': ('Sales & Marketing', 'Digital advertising and cloud services'),
    'hubspot': ('Sales & Marketing', 'Inbound marketing, sales, and CRM platform'),
    'linkedin': ('Sales & Marketing', 'Professional networking and recruiting platform'),
    'slack': ('Engineering', 'Team communication and collaboration platform'),
    'atlassian': ('Engineering', 'Software development and collaboration tools (Jira, Confluence)'),
    'trello': ('Engineering', 'Project management and collaboration tool'),
    'figma': ('Engineering', 'Collaborative interface design tool'),
    'adobe': ('IT & Security', 'Creative and document software suite'),
    'docusign': ('Legal', 'Electronic signature and agreement platform'),
    'zapier': ('Engineering', 'Workflow automation platform'),
    'smartsheet': ('Engineering', 'Work management and collaboration platform'),
    'jetbrains': ('Engineering', 'Software development IDE and tools'),
    'github': ('Engineering', 'Source code repository and version control'),
    'pluralsight': ('Engineering', 'Technology skills development platform'),

    # Known Coworking/Office
    'wework': ('Facilities & Real Estate', 'Flexible coworking office space'),
    'regus': ('Facilities & Real Estate', 'Flexible office and coworking space'),
    'tog ': ('Facilities & Real Estate', 'Flexible office space provider (The Office Group)'),
    'the office group': ('Facilities & Real Estate', 'Flexible office space provider'),

    # Known Accounting/Consulting firms
    'bdo ': ('Finance & Accounting', 'Global accounting and advisory firm'),
    'grant thornton': ('Finance & Accounting', 'Global audit, tax, and advisory firm'),
    'rsm ': ('Finance & Accounting', 'Global audit, tax, and consulting firm'),
    'pricewaterhousecoopers': ('Finance & Accounting', 'Global accounting and consulting firm'),
    'pwc': ('Finance & Accounting', 'Global accounting and consulting firm'),
    'kpmg': ('Finance & Accounting', 'Global accounting and consulting firm'),
    'deloitte': ('Finance & Accounting', 'Global accounting and consulting firm'),
    'ernst & young': ('Finance & Accounting', 'Global accounting and consulting firm'),
    'crowe': ('Finance & Accounting', 'Global audit, tax, and advisory firm'),

    # Known Insurance
    'aetna': ('Insurance', 'Health insurance provider'),
    'bupa': ('Insurance', 'Health insurance provider'),
    'cigna': ('Insurance', 'Health insurance provider'),
    'allianz': ('Insurance', 'Insurance and financial services provider'),

    # Known Travel
    'navan': ('Travel & Expenses', 'Corporate travel and expense management platform'),
    'tripactions': ('Travel & Expenses', 'Corporate travel and expense management platform'),

    # Known HR/Recruiting platforms
    'indeed': ('HR & People', 'Job search and recruiting platform'),
    'glassdoor': ('HR & People', 'Job search and company reviews platform'),

    # Known Telecom
    'vodafone': ('IT & Security', 'Telecommunications provider'),
    'telefonica': ('IT & Security', 'Telecommunications provider'),
    't-mobile': ('IT & Security', 'Telecommunications provider'),
    'british telecom': ('IT & Security', 'Telecommunications provider'),

    # Known IT Services
    'infosys': ('IT & Security', 'Global IT consulting and services'),
    'wipro': ('IT & Security', 'Global IT consulting and services'),
    'tcs': ('IT & Security', 'Global IT consulting and services'),
    'accenture': ('IT & Security', 'Global consulting and IT services'),

    # Known shipping/logistics
    'fedex': ('G&A', 'Shipping and logistics services'),
    'dhl': ('G&A', 'Shipping and logistics services'),
    'ups': ('G&A', 'Shipping and logistics services'),

    # Known retail/office supplies
    'amazon.co': ('G&A', 'Office supplies and general purchasing'),
    'amazon (aus)': ('G&A', 'Office supplies and general purchasing'),
    'staples': ('G&A', 'Office supplies retailer'),
    'officeworks': ('G&A', 'Office supplies retailer'),
    'ikea': ('Facilities & Real Estate', 'Office furniture and supplies'),

    # Apple - hardware
    'apple': ('IT & Security', 'Computer hardware and software'),
    'hp inc': ('IT & Security', 'Computer hardware'),
    'dell': ('IT & Security', 'Computer hardware'),
    'lenovo': ('IT & Security', 'Computer hardware'),
}

# Vendors confirmed through our earlier research
RESEARCHED_CONFIRMED = {
    'cloudcrossing bvba': ('Engineering', 'Salesforce document automation apps (PDF Butler)'),
    'big frontier pty ltd (cult of monday)': ('HR & People', 'Leadership development and organizational consulting'),
    'harmonic group limited': ('HR & People', 'Finance and operations recruitment agency'),
    'veniture d.o.o.': ('Engineering', 'Atlassian solutions and DevOps consultancy'),
    'tmforum': ('G&A', 'Telecommunications industry association membership'),
    'gpt space': ('Facilities & Real Estate', 'Australian coworking and flexible office space'),
    '4i advisory': ('Finance & Accounting', 'Tax, M&A, compliance, and audit consulting'),
}


def assess_confidence(vendors: list[dict]) -> tuple[list, list]:
    """
    Categorize vendors into HIGH confidence vs NEEDS_RESEARCH.
    Returns (high_confidence_list, needs_research_list)
    """
    high_confidence = []
    needs_research = []

    for v in vendors:
        name_lower = v['vendor_name'].lower()
        confident = False

        # Check if matches high confidence patterns
        for pattern, (dept, desc) in HIGH_CONFIDENCE_PATTERNS.items():
            if pattern in name_lower:
                v['confidence'] = 'HIGH'
                v['confidence_reason'] = f'Well-known company matching pattern: {pattern}'
                # Update classification if needed
                if v['department'] != dept:
                    v['department'] = dept
                    v['description'] = desc
                high_confidence.append(v)
                confident = True
                break

        if confident:
            continue

        # Check if already researched
        for pattern, (dept, desc) in RESEARCHED_CONFIRMED.items():
            if pattern in name_lower:
                v['confidence'] = 'HIGH'
                v['confidence_reason'] = 'Verified through web research'
                v['department'] = dept
                v['description'] = desc
                high_confidence.append(v)
                confident = True
                break

        if confident:
            continue

        # Everything else needs research
        v['confidence'] = 'NEEDS_RESEARCH'
        v['confidence_reason'] = 'Vendor identity/classification not verified'
        needs_research.append(v)

    return high_confidence, needs_research


def main():
    # Load current data
    input_path = Path('/Users/jbbrack03/Crossover_Project/output/classified_vendors_validated.json')
    with open(input_path, 'r', encoding='utf-8') as f:
        vendors = json.load(f)

    high_conf, needs_research = assess_confidence(vendors)

    print("=" * 80)
    print("CONFIDENCE ASSESSMENT RESULTS")
    print("=" * 80)
    print(f"HIGH CONFIDENCE (100% certain): {len(high_conf)} vendors")
    print(f"NEEDS RESEARCH: {len(needs_research)} vendors")

    # Calculate spend
    high_spend = sum(v['cost_usd'] for v in high_conf)
    research_spend = sum(v['cost_usd'] for v in needs_research)
    total_spend = high_spend + research_spend

    print(f"\nHigh confidence spend: ${high_spend:,.2f} ({high_spend/total_spend*100:.1f}%)")
    print(f"Needs research spend: ${research_spend:,.2f} ({research_spend/total_spend*100:.1f}%)")

    # Save needs_research list for agent processing
    research_path = Path('/Users/jbbrack03/Crossover_Project/output/vendors_needing_research.json')
    with open(research_path, 'w', encoding='utf-8') as f:
        json.dump(needs_research, f, indent=2, ensure_ascii=False)

    print(f"\nVendors needing research saved to: {research_path}")

    # Print the research list sorted by spend
    print(f"\n{'=' * 80}")
    print("VENDORS NEEDING RESEARCH (sorted by spend)")
    print("=" * 80)

    sorted_research = sorted(needs_research, key=lambda x: x['cost_usd'], reverse=True)
    for i, v in enumerate(sorted_research, 1):
        print(f"{i:3}. ${v['cost_usd']:>10,.2f} | {v['vendor_name'][:50]:<50} | {v['department']}")

    return high_conf, needs_research


if __name__ == '__main__':
    main()

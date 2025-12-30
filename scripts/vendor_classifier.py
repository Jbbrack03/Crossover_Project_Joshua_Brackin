#!/usr/bin/env python3
"""
Vendor Classification System
Systematically classifies vendors by department with descriptions and recommendations
"""

import json
import re
from pathlib import Path
from dataclasses import dataclass
from typing import Optional

# =============================================================================
# DEPARTMENT TAXONOMY
# =============================================================================
DEPARTMENTS = {
    'Engineering': 'Software development, DevOps, technical tools, and IT infrastructure',
    'Sales & Marketing': 'CRM, sales tools, marketing platforms, lead generation, advertising',
    'Finance & Accounting': 'Accounting firms, audit, tax, financial planning, payment processing',
    'Legal': 'Law firms, legal services, compliance, IP protection',
    'HR & People': 'Recruiting, employee benefits, HR systems, training, employee wellness',
    'Facilities & Real Estate': 'Office space, coworking, property management, utilities',
    'G&A': 'General administrative, office supplies, shipping, miscellaneous services',
    'IT & Security': 'IT services, security tools, telecommunications, hardware',
    'Customer Support': 'Customer service tools, support platforms',
    'Travel & Expenses': 'Corporate travel, expense management',
    'Insurance': 'Corporate insurance, employee health insurance, workers comp'
}

# =============================================================================
# VENDOR CLASSIFICATION RULES
# These patterns help identify vendor types by name
# =============================================================================

CLASSIFICATION_PATTERNS = {
    'Engineering': [
        (r'amazon web services|aws', 'Cloud infrastructure provider'),
        (r'jetbrains', 'Software development IDE and tools provider'),
        (r'npm', 'JavaScript package registry'),
        (r'github|gitlab|bitbucket', 'Source code repository and version control'),
        (r'papertrail', 'Cloud-hosted log management service'),
        (r'ag grid', 'JavaScript data grid library'),
        (r'atlassian', 'Software development and collaboration tools'),
        (r'slack', 'Team communication and messaging platform'),
        (r'trello', 'Project management and collaboration tool'),
        (r'figma', 'Collaborative interface design tool'),
        (r'aha!?\s*labs', 'Product roadmap and management software'),
        (r'smartsheet', 'Work management and collaboration platform'),
        (r'pluralsight', 'Technology skills development platform'),
        (r'gitkraken|axosoft', 'Git client and development tools'),
        (r'dnsimple', 'DNS hosting and domain management'),
        (r'uptime robot', 'Website monitoring service'),
        (r'zapier', 'Workflow automation platform'),
        (r'workato', 'Enterprise automation platform'),
        (r'solarwinds', 'IT management software'),
        (r'goto\s*technologies|gotomeeting|gotowebinar', 'Video conferencing and webinar platform'),
    ],
    'Sales & Marketing': [
        (r'salesforce', 'Customer relationship management (CRM) platform'),
        (r'hubspot', 'Inbound marketing, sales, and CRM platform'),
        (r'linkedin', 'Professional networking and recruiting platform'),
        (r'cognism', 'B2B sales intelligence and prospecting platform'),
        (r'lusha', 'B2B contact and company data provider'),
        (r'outreach', 'Sales engagement and automation platform'),
        (r'uberflip', 'Content experience and marketing platform'),
        (r'6sense', 'Account-based marketing and sales intelligence'),
        (r'semrush', 'SEO and digital marketing toolkit'),
        (r'cision|pr newswire', 'PR distribution and media monitoring'),
        (r'mightyhive', 'Digital advertising and marketing services'),
        (r'google ireland|google ads', 'Digital advertising platform'),
        (r'guardian', 'Media advertising'),
        (r'time out', 'Media and advertising'),
        (r'terrapinn', 'B2B events and conferences'),
    ],
    'Finance & Accounting': [
        (r'bdo\s', 'Global accounting and advisory firm'),
        (r'rsm\s', 'Audit, tax, and consulting services'),
        (r'grant thornton', 'Audit, tax, and advisory services'),
        (r'pricewaterhousecoopers|pwc', 'Global accounting and consulting firm'),
        (r'crowe horwath', 'Audit, tax, and advisory services'),
        (r'collards', 'Chartered accountants'),
        (r'mcburneys', 'Chartered accountants'),
        (r'planful', 'Financial planning and analysis software'),
        (r'sage\s', 'Accounting and business management software'),
        (r'kimble', 'Professional services automation and financials'),
        (r'ariba', 'Procurement and supply chain management'),
        (r'ss&c intralinks', 'Secure document sharing for financial transactions'),
        (r'taxstudio', 'Tax preparation and compliance services'),
        (r'n s shastri', 'Accounting services'),
        (r'vector capital', 'Private equity and financial advisory'),
        (r'houlihan lokey', 'Investment banking and financial advisory'),
        (r'dun & bradstreet', 'Business credit and analytics'),
    ],
    'Legal': [
        (r'bisley law', 'Legal services'),
        (r'pinsent masons', 'International law firm'),
        (r'curzon green', 'Legal services'),
        (r'thomas mansfield', 'Legal services'),
        (r'kilgannon', 'Legal services'),
        (r'quadrant law', 'Legal services'),
        (r'landu law', 'Legal services'),
        (r'klg.*kalra legal', 'Legal services'),
        (r'induslaw', 'Legal services'),
        (r'o\'?donnell salzano', 'Legal services'),
        (r'virtual legal counsel', 'Legal services'),
        (r'franklin.*gringer.*cohen', 'Legal services'),
        (r'zuric i partneri|odvjetni', 'Legal services (Croatian law firm)'),
        (r'lane ip', 'Intellectual property legal services'),
        (r'docusign', 'Electronic signature and agreement platform'),
    ],
    'HR & People': [
        (r'hr solution', 'HR consulting and services'),
        (r'peakon', 'Employee engagement platform'),
        (r'mason frank', 'Salesforce recruitment agency'),
        (r'technet.*recruit', 'IT recruitment agency'),
        (r'cedar recruit', 'Recruitment agency'),
        (r'accutrainee', 'Legal trainee recruitment'),
        (r'info edge', 'Job portal and recruitment (Naukri)'),
        (r'benefit systems', 'Employee benefits platform'),
        (r'sodexo', 'Employee benefits and food services'),
        (r'pluxee', 'Employee benefits platform'),
        (r'green commute', 'Cycle to work scheme provider'),
        (r'epignosis', 'Learning management system'),
        (r'emerge development', 'Training and development consultancy'),
        (r'performancepro', 'Performance management software'),
        (r'mercer', 'HR consulting and benefits'),
        (r'payroll professionals', 'Payroll services'),
        (r'integrated personnel', 'HR and staffing services'),
    ],
    'Facilities & Real Estate': [
        (r'wework', 'Flexible coworking office space'),
        (r'tog\s|the office group', 'Flexible office space provider'),
        (r'regus|iwg', 'Flexible office and coworking space'),
        (r'cbre', 'Commercial real estate services'),
        (r'jones lang|jll', 'Commercial real estate services'),
        (r'common desk', 'Coworking office space'),
        (r'gpt space', 'Office space provider'),
        (r'zagrebtower', 'Office building (Croatia)'),
        (r'innovent spaces', 'Office space provider (India)'),
        (r'cloudcrossing', 'Office/facility services'),
        (r'weking', 'Office space (Croatia)'),
        (r'work easy space', 'Office space provider (India)'),
        (r'office move', 'Office relocation services'),
        (r'safestore', 'Self-storage facilities'),
        (r'ikea', 'Office furniture and supplies'),
    ],
    'Travel & Expenses': [
        (r'navan|tripactions', 'Corporate travel and expense management'),
        (r'croatia airlines|hahn air', 'Airline services'),
        (r'uber.*eats', 'Food delivery'),
        (r'wolt', 'Food delivery'),
        (r'hotel|hilton|radisson|marriott|sheraton|hyatt|intercontinental', 'Hotel and accommodation'),
        (r'resort', 'Hotel and accommodation'),
        (r'winmaxi tours', 'Travel agency'),
        (r'lancefield bus', 'Transportation services'),
        (r'galop.*prijevoz|niva transport', 'Transportation services'),
        (r'student packers|movers', 'Moving and relocation services'),
    ],
    'Insurance': [
        (r'aetna', 'Health insurance provider'),
        (r'bupa', 'Health insurance provider'),
        (r'cigna', 'Health insurance provider'),
        (r'allianz', 'Insurance provider'),
        (r'icici lombard', 'General insurance provider'),
        (r'jensten insurance', 'Insurance broker'),
        (r'agram life|osiguranje', 'Insurance provider (Croatia)'),
        (r'care health insurance', 'Health insurance provider'),
        (r'cici prudential|prudential life', 'Life insurance provider'),
        (r'icare nsw', 'Workers compensation insurance'),
        (r'doctor anywhere', 'Telehealth and insurance services'),
    ],
    'IT & Security': [
        (r'telefonica|telekom|t-mobile|telemach|vodafone|british telecom|starhub', 'Telecommunications provider'),
        (r'microsoft', 'Enterprise software and cloud services'),
        (r'adobe', 'Creative and document software'),
        (r'apple', 'Hardware and software'),
        (r'hp\s|hewlett', 'Computer hardware'),
        (r'currys|pc world', 'Electronics retailer'),
        (r'lastpass', 'Password management'),
        (r'godaddy', 'Domain registration and web hosting'),
        (r'cloud technology solutions', 'Cloud consulting and services'),
        (r'infosys', 'IT consulting and services'),
        (r'shree info system', 'IT services'),
        (r'sniper systems', 'IT security and solutions'),
        (r'new star networks|nsn', 'Network services'),
        (r'zettanet', 'Network services'),
        (r'inet telecoms', 'Telecommunications'),
        (r'click send', 'SMS and communication services'),
        (r'avoxi', 'Cloud communications platform'),
    ],
    'G&A': [
        (r'4imprint', 'Promotional products'),
        (r'vistaprint', 'Printing services'),
        (r'kall kwik', 'Printing services'),
        (r'snappy snaps', 'Photo printing'),
        (r'fedex|dhl|parcelforce|post office', 'Shipping and logistics'),
        (r'amazon\.co|amazon \(aus\)|amazon\.com', 'Office supplies and general purchasing'),
        (r'officeworks', 'Office supplies'),
        (r'london waste', 'Waste management'),
        (r'uk postbox', 'Mail forwarding services'),
        (r'gophr', 'Courier services'),
        (r'merchandise ltd', 'Promotional merchandise'),
        (r'regency hampers', 'Corporate gifts'),
        (r'prezzee', 'Digital gift cards'),
        (r'formswift', 'Document templates and forms'),
        (r'computershare', 'Share registry and corporate services'),
        (r'intertrust|csc', 'Corporate services'),
        (r'acclime', 'Corporate services and compliance'),
        (r'capitol services', 'Registered agent services'),
        (r'bigshare', 'Share registry services'),
        (r'nsdl', 'Securities depository'),
        (r'cayman islands government', 'Government fees and registrations'),
    ],
}

# Catering and food services - typically G&A or Facilities
CATERING_PATTERNS = [
    r'catering', r'kitchen', r'cafe', r'coffee', r'restaurant', r'food',
    r'pantry', r'bakers', r'bakery', r'lunch', r'dinner', r'pret a manger',
    r'm&s.*food', r'coles', r'spar', r'konzum', r'gaucho', r'tattu',
    r'oakberry', r'taste of health', r'soho kitchen', r'riding house',
    r'maniax', r'axil coffee', r'cupcake'
]

# Event and entertainment
EVENT_PATTERNS = [
    r'event', r'djs for', r'comedy', r'entertainment', r'cinema|cinestar',
    r'escape', r'paint.*wine', r'paint.*fun', r'sports? club', r'gym',
    r'recreation', r'athlete service', r'football', r'sportkart'
]

# Professional services / Consulting
CONSULTING_PATTERNS = [
    r'advisory', r'consulting', r'consultancy', r'management consulting',
    r'4i advisory', r'4i management', r'harmonic group', r'westbrook advisers',
    r'granttree', r'big frontier|cult of monday', r'plus your business',
    r'mithras consultants', r'eurofast'
]

def classify_vendor(vendor_name: str) -> tuple[str, str, str]:
    """
    Classify a vendor and return (department, description, recommendation).
    Returns tuple of (department, description, recommendation)
    """
    name_lower = vendor_name.lower()

    # Check against classification patterns
    for department, patterns in CLASSIFICATION_PATTERNS.items():
        for pattern, description in patterns:
            if re.search(pattern, name_lower):
                return (department, description, 'Optimize')

    # Check catering/food - classify as G&A
    for pattern in CATERING_PATTERNS:
        if re.search(pattern, name_lower):
            return ('G&A', 'Food and catering services', 'Optimize')

    # Check events/entertainment - classify as G&A
    for pattern in EVENT_PATTERNS:
        if re.search(pattern, name_lower):
            return ('G&A', 'Events and entertainment services', 'Optimize')

    # Check consulting
    for pattern in CONSULTING_PATTERNS:
        if re.search(pattern, name_lower):
            return ('Finance & Accounting', 'Business consulting and advisory services', 'Optimize')

    # Croatian/regional business patterns
    if 'd.o.o.' in name_lower or 'j.d.o.o.' in name_lower:
        # Croatian limited company - need more context
        return ('NEEDS_REVIEW', 'Croatian company - requires classification', 'Review')

    if 'obrt' in name_lower:
        # Croatian sole proprietorship
        return ('NEEDS_REVIEW', 'Croatian business - requires classification', 'Review')

    return ('NEEDS_REVIEW', 'Vendor requires manual classification', 'Review')


def load_vendors() -> list[dict]:
    """Load parsed vendor data."""
    path = Path('/Users/jbbrack03/Crossover_Project/output/parsed_vendors.json')
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def classify_all_vendors(vendors: list[dict]) -> list[dict]:
    """Classify all vendors and return updated list."""
    classified = []

    for v in vendors:
        dept, desc, rec = classify_vendor(v['vendor_name'])
        v['department'] = dept
        v['description'] = desc
        v['recommendation'] = rec
        classified.append(v)

    return classified


def print_classification_summary(vendors: list[dict]):
    """Print summary of classifications."""
    dept_counts = {}
    dept_spend = {}
    needs_review = []

    for v in vendors:
        dept = v['department']
        dept_counts[dept] = dept_counts.get(dept, 0) + 1
        dept_spend[dept] = dept_spend.get(dept, 0) + v['cost_usd']

        if dept == 'NEEDS_REVIEW':
            needs_review.append(v)

    print("\n" + "=" * 70)
    print("CLASSIFICATION SUMMARY")
    print("=" * 70)

    for dept in sorted(dept_counts.keys()):
        print(f"{dept:25} | {dept_counts[dept]:4} vendors | ${dept_spend[dept]:>12,.2f}")

    print(f"\n{'=' * 70}")
    print(f"VENDORS NEEDING REVIEW: {len(needs_review)}")
    print("=" * 70)

    for v in sorted(needs_review, key=lambda x: x['cost_usd'], reverse=True)[:30]:
        print(f"  ${v['cost_usd']:>10,.2f} - {v['vendor_name']}")

    return needs_review


def main():
    print("Loading vendor data...")
    vendors = load_vendors()

    print(f"Classifying {len(vendors)} vendors...")
    classified = classify_all_vendors(vendors)

    needs_review = print_classification_summary(classified)

    # Save intermediate results
    output_path = Path('/Users/jbbrack03/Crossover_Project/output/classified_vendors_pass1.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(classified, f, indent=2, ensure_ascii=False)
    print(f"\nResults saved to: {output_path}")

    return classified, needs_review


if __name__ == '__main__':
    main()

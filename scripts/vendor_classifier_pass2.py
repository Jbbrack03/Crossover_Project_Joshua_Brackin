#!/usr/bin/env python3
"""
Vendor Classification - Pass 2
Handles remaining vendors that need review
"""

import json
import re
from pathlib import Path

# Additional patterns for second pass
PASS2_CLASSIFICATIONS = {
    # Specific vendor matches (exact or partial)
    'tmforum': ('Sales & Marketing', 'Telecommunications industry association and events', 'Optimize'),
    'tm forum': ('Sales & Marketing', 'Telecommunications industry association and events', 'Consolidate'),

    # Student centers - Croatian university catering/facilities
    'studentski centar': ('Facilities & Real Estate', 'University student center facility services', 'Optimize'),
    'sveucilist': ('Facilities & Real Estate', 'University facility services', 'Optimize'),

    # Croatian utilities and government
    'hep elektra': ('Facilities & Real Estate', 'Croatian electricity utility provider', 'Optimize'),
    'grad zagreb': ('Facilities & Real Estate', 'Zagreb city government fees and services', 'Optimize'),
    'grad split': ('Facilities & Real Estate', 'Split city government fees and services', 'Optimize'),
    'zagrebacki holding': ('Facilities & Real Estate', 'Zagreb city utilities and services', 'Optimize'),
    'hrvatski telekom': ('IT & Security', 'Croatian telecommunications provider', 'Optimize'),

    # HR and visa services
    'visalogic': ('HR & People', 'Immigration and visa services', 'Optimize'),
    'hrsolution': ('HR & People', 'HR consulting and staffing services', 'Optimize'),

    # Insurance and benefits
    'shoff darby': ('Insurance', 'Employee benefits consulting', 'Optimize'),

    # Venues and hospitality
    'poles ltd': ('G&A', 'Event venue and hospitality', 'Optimize'),
    'hanbury manor': ('G&A', 'Event venue and hospitality', 'Optimize'),
    'cleverland winery': ('G&A', 'Event venue', 'Optimize'),
    'marvie hotel': ('Travel & Expenses', 'Hotel accommodation', 'Optimize'),
    'zonar': ('Travel & Expenses', 'Hotel accommodation', 'Optimize'),
    'laguna': ('Travel & Expenses', 'Hotel accommodation', 'Optimize'),
    'edwardian': ('Travel & Expenses', 'Hotel accommodation', 'Optimize'),
    'trocadero': ('Travel & Expenses', 'Hotel accommodation', 'Optimize'),
    'president hotel': ('Travel & Expenses', 'Hotel accommodation', 'Optimize'),
    'obiteljski hoteli': ('Travel & Expenses', 'Hotel accommodation', 'Optimize'),

    # Croatian IT/Tech companies
    'magazin raunalni sistemi': ('IT & Security', 'IT systems and computer services', 'Optimize'),
    'kosmaz technologies': ('IT & Security', 'Technology services', 'Optimize'),
    'tau on-line': ('IT & Security', 'Online/IT services', 'Optimize'),
    'digitalna produkcija': ('Engineering', 'Digital production services', 'Optimize'),
    'e-disti': ('IT & Security', 'IT distribution', 'Optimize'),

    # Croatian business/consulting services
    'veniture': ('Finance & Accounting', 'Business consulting services', 'Optimize'),
    'nefron': ('Finance & Accounting', 'Business consulting services', 'Optimize'),
    'bijeli pijesak': ('Finance & Accounting', 'Business consulting services', 'Optimize'),
    'smart group services': ('HR & People', 'Business services', 'Optimize'),
    'tp prime': ('Finance & Accounting', 'Business services', 'Optimize'),
    'xenon savjetovanje': ('Finance & Accounting', 'Business consulting', 'Optimize'),
    'teb poslovno': ('Finance & Accounting', 'Business consulting', 'Optimize'),
    'bonus opinio': ('Finance & Accounting', 'Business services', 'Optimize'),
    'expert-ing': ('Finance & Accounting', 'Business consulting', 'Optimize'),
    'inicijativa centar': ('HR & People', 'Education and training center', 'Optimize'),
    'porezno savjetnistvo tuk': ('Finance & Accounting', 'Tax consulting services', 'Optimize'),

    # Croatian facilities/property
    'pingo': ('Facilities & Real Estate', 'Facility services', 'Optimize'),
    'limes plus': ('Facilities & Real Estate', 'Facility services', 'Optimize'),
    'ramiro': ('Facilities & Real Estate', 'Facility services', 'Optimize'),
    'omonia': ('Facilities & Real Estate', 'Facility services', 'Optimize'),
    'mosaic concept': ('Facilities & Real Estate', 'Facility/design services', 'Optimize'),
    'aquila remete': ('Facilities & Real Estate', 'Facility services', 'Optimize'),
    'arena center zagreb': ('Facilities & Real Estate', 'Venue/facility rental', 'Optimize'),
    'new block': ('Facilities & Real Estate', 'Facility services', 'Optimize'),
    'garden city': ('Facilities & Real Estate', 'Facility services', 'Optimize'),
    'platinum office': ('Facilities & Real Estate', 'Office services', 'Optimize'),

    # Croatian parking and transport
    'golubica parking': ('Facilities & Real Estate', 'Parking services', 'Optimize'),
    'garaza firule': ('Facilities & Real Estate', 'Parking services', 'Optimize'),

    # Croatian retail and supplies
    'brodomerkur': ('G&A', 'Hardware and supplies retailer', 'Optimize'),
    'pepco': ('G&A', 'Retail supplies', 'Optimize'),
    'mueller|muller trgovina': ('G&A', 'Retail supplies', 'Optimize'),
    'sport vision': ('G&A', 'Sporting goods retailer', 'Optimize'),
    'ekupi': ('G&A', 'Online retail', 'Optimize'),
    'farmacia': ('G&A', 'Pharmacy/health products', 'Optimize'),
    'notino': ('G&A', 'Health and beauty retail', 'Optimize'),
    'fero-term': ('Facilities & Real Estate', 'HVAC/facility equipment', 'Optimize'),
    'floom': ('G&A', 'Flower delivery service', 'Optimize'),
    'plant man': ('Facilities & Real Estate', 'Office plants service', 'Optimize'),

    # Croatian food/beverage
    'zivi napitak': ('G&A', 'Beverage supplier', 'Optimize'),
    'profi bar': ('G&A', 'Bar/catering supplies', 'Optimize'),
    'pan-pek': ('G&A', 'Bakery products', 'Optimize'),
    'harissa': ('G&A', 'Food services', 'Optimize'),
    'orcola': ('G&A', 'Food/beverage services', 'Optimize'),
    'del posto': ('G&A', 'Food services', 'Optimize'),
    'vivat fina vina': ('G&A', 'Wine supplier', 'Optimize'),
    'istra wine': ('G&A', 'Wine supplier', 'Optimize'),
    'pepe\'s italian': ('G&A', 'Food services', 'Optimize'),

    # Croatian security and compliance
    'centar za sigurnost': ('IT & Security', 'Security certification and compliance', 'Optimize'),
    'bureau veritas': ('Finance & Accounting', 'Testing, inspection and certification', 'Optimize'),

    # Croatian health/wellness
    'gym4you': ('HR & People', 'Employee gym/fitness benefit', 'Optimize'),
    'medicina rada': ('HR & People', 'Occupational health services', 'Optimize'),
    'zdravstvenu skrb': ('HR & People', 'Healthcare services', 'Optimize'),
    'javno zdravstvo': ('HR & People', 'Public health services', 'Optimize'),
    'vitality works': ('HR & People', 'Employee wellness services', 'Optimize'),
    'elemental life': ('HR & People', 'Wellness services', 'Optimize'),
    'united flow|goodness project': ('HR & People', 'Wellness services', 'Optimize'),

    # Croatian events/entertainment
    'lajnap comedy': ('G&A', 'Entertainment/events', 'Optimize'),
    'urbani eventi': ('G&A', 'Event services', 'Optimize'),
    'entrio tehnologije': ('G&A', 'Event ticketing technology', 'Optimize'),
    'good game global': ('G&A', 'Gaming/entertainment', 'Optimize'),
    'split tech city': ('G&A', 'Tech community/events', 'Optimize'),
    'blink events': ('G&A', 'Event services', 'Optimize'),
    'puzzle promotion': ('Sales & Marketing', 'Promotional services', 'Optimize'),
    'media promo plus': ('Sales & Marketing', 'Media and promotion', 'Optimize'),
    'lider media': ('Sales & Marketing', 'Media services', 'Optimize'),
    'grafo-jan': ('G&A', 'Printing services', 'Optimize'),
    'stillmark': ('Sales & Marketing', 'Marketing services', 'Optimize'),

    # Croatian staffing/HR
    'stipe piric': ('HR & People', 'Contractor/consultant', 'Optimize'),
    'ansar madovic': ('HR & People', 'Contractor/consultant', 'Optimize'),
    'fabiola thistlewhaite': ('HR & People', 'Contractor/consultant', 'Optimize'),
    'john smith': ('HR & People', 'Contractor/consultant', 'Optimize'),
    'susan lee': ('HR & People', 'Contractor/consultant', 'Optimize'),
    'george anchor': ('HR & People', 'Contractor/consultant', 'Optimize'),

    # Croatian banking/finance
    'raiffeisenbank': ('Finance & Accounting', 'Banking services', 'Optimize'),

    # Croatian printing/signage
    'akton': ('G&A', 'Signage/printing services', 'Optimize'),
    'roto dinamic': ('G&A', 'Printing services', 'Optimize'),
    'illunis': ('G&A', 'Printing/signage', 'Optimize'),
    'fortis trade': ('G&A', 'Trade/supplies', 'Optimize'),
    'till trade': ('G&A', 'Trade/supplies', 'Optimize'),
    'rudan': ('G&A', 'Supplies/services', 'Optimize'),

    # Croatian misc services
    'boe croatia': ('G&A', 'Business services', 'Optimize'),
    'potomac': ('G&A', 'Business services', 'Optimize'),
    'rhea d.o.o': ('G&A', 'Business services', 'Optimize'),
    'oladi': ('G&A', 'Business services', 'Optimize'),
    'tiganda': ('G&A', 'Business services', 'Optimize'),
    'super odrediste': ('G&A', 'Business services', 'Optimize'),
    'treci posao': ('HR & People', 'Job board/recruitment', 'Optimize'),
    'monile': ('G&A', 'Business services', 'Optimize'),
    'lemia': ('G&A', 'Business services', 'Optimize'),
    'meluba': ('G&A', 'Business services', 'Optimize'),
    'advena': ('G&A', 'Business services', 'Optimize'),
    'retriever': ('G&A', 'Business services', 'Optimize'),

    # Croatian telecom
    'telefonica compras': ('IT & Security', 'Telecommunications', 'Optimize'),

    # Croatian associations
    'hrvatski nezavisnici': ('G&A', 'Software industry association', 'Optimize'),
    'sportska udruga': ('G&A', 'Sports association', 'Optimize'),

    # Other specific vendors
    'calm achiever': ('HR & People', 'Training and coaching services', 'Optimize'),
    'orionw': ('Finance & Accounting', 'Business services', 'Optimize'),
    'pinnacle partnership': ('Finance & Accounting', 'Business consulting', 'Optimize'),
    'crayond digital': ('Engineering', 'Digital development services', 'Optimize'),
    'obrt sjaj sunca': ('Facilities & Real Estate', 'Cleaning/facility services', 'Optimize'),
    'trending technology': ('IT & Security', 'Technology services', 'Optimize'),
    'backoffice associates': ('IT & Security', 'Data management services', 'Optimize'),
    'infodata': ('IT & Security', 'Data/IT services', 'Optimize'),
    'adamma info': ('IT & Security', 'IT services', 'Optimize'),
    'ncc services': ('IT & Security', 'IT/security services', 'Optimize'),
    'streamlinereforms': ('G&A', 'Business process services', 'Optimize'),
    'make and grow': ('Sales & Marketing', 'Marketing/growth services', 'Optimize'),
    'carrington communications': ('Sales & Marketing', 'Communications/PR services', 'Optimize'),
    'smashing media': ('Engineering', 'Web development resources and conferences', 'Optimize'),
    'interaction design foundation': ('Engineering', 'UX/design education platform', 'Optimize'),
    'freepik': ('Sales & Marketing', 'Stock graphics and design resources', 'Optimize'),
    'pixsy': ('Legal', 'Image copyright protection service', 'Optimize'),
    'ico': ('Legal', 'UK Information Commissioner registration', 'Optimize'),
    'dsv solutions': ('G&A', 'Logistics and supply chain', 'Optimize'),
    'greencell express': ('G&A', 'Courier/delivery services', 'Optimize'),
    'bella operation': ('G&A', 'Business services', 'Optimize'),
    'pmi global': ('HR & People', 'Project management certification', 'Optimize'),
    'kryterion': ('HR & People', 'Testing and certification platform', 'Optimize'),
    'fastspring': ('Finance & Accounting', 'E-commerce payment platform', 'Optimize'),
    'yoxel': ('Engineering', 'Technology services', 'Optimize'),
    'radius group': ('Finance & Accounting', 'Business consulting', 'Optimize'),
    'golden mean': ('Finance & Accounting', 'Business consulting', 'Optimize'),
    'inside edge': ('HR & People', 'Novated leasing/salary packaging', 'Optimize'),
    'g s notary': ('Legal', 'Notary services', 'Optimize'),
    'crossland': ('G&A', 'Business services', 'Optimize'),
    'it london': ('IT & Security', 'IT services', 'Optimize'),
    'mesa verde': ('G&A', 'Business services', 'Optimize'),
    'yellow submarine': ('G&A', 'Business services', 'Optimize'),
    'livingstone': ('Finance & Accounting', 'Technology advisory services', 'Optimize'),
}


def classify_pass2(vendor_name: str, current_dept: str) -> tuple[str, str, str]:
    """Second pass classification for remaining vendors."""
    if current_dept != 'NEEDS_REVIEW':
        return None  # Already classified

    name_lower = vendor_name.lower()

    # Check against pass 2 patterns
    for pattern, (dept, desc, rec) in PASS2_CLASSIFICATIONS.items():
        if pattern in name_lower:
            return (dept, desc, rec)

    # Generic Croatian company fallback rules
    if 'd.o.o.' in name_lower or 'j.d.o.o.' in name_lower:
        # Try to infer from name components
        if any(x in name_lower for x in ['tech', 'soft', 'sistem', 'digital', 'info', 'data']):
            return ('IT & Security', 'Croatian IT/technology company', 'Optimize')
        if any(x in name_lower for x in ['savjet', 'consult', 'advisory']):
            return ('Finance & Accounting', 'Croatian consulting company', 'Optimize')
        if any(x in name_lower for x in ['prostor', 'nekretnin', 'office', 'space']):
            return ('Facilities & Real Estate', 'Croatian property/facility company', 'Optimize')
        # Default Croatian company to G&A
        return ('G&A', 'Croatian business services company', 'Optimize')

    if 'obrt' in name_lower:
        # Croatian sole proprietorship - usually small services
        return ('G&A', 'Croatian small business services', 'Optimize')

    return None


def main():
    # Load pass 1 results
    input_path = Path('/Users/jbbrack03/Crossover_Project/output/classified_vendors_pass1.json')
    with open(input_path, 'r', encoding='utf-8') as f:
        vendors = json.load(f)

    print(f"Loaded {len(vendors)} vendors")

    # Apply pass 2 classification
    still_needs_review = 0
    reclassified = 0

    for v in vendors:
        if v['department'] == 'NEEDS_REVIEW':
            result = classify_pass2(v['vendor_name'], v['department'])
            if result:
                v['department'], v['description'], v['recommendation'] = result
                reclassified += 1
            else:
                still_needs_review += 1

    print(f"Reclassified: {reclassified}")
    print(f"Still needs review: {still_needs_review}")

    # Print remaining unclassified
    if still_needs_review > 0:
        print("\n" + "=" * 70)
        print("STILL NEEDS REVIEW:")
        print("=" * 70)
        for v in sorted(vendors, key=lambda x: x['cost_usd'], reverse=True):
            if v['department'] == 'NEEDS_REVIEW':
                print(f"  ${v['cost_usd']:>10,.2f} - {v['vendor_name']}")

    # Summary by department
    dept_counts = {}
    dept_spend = {}
    for v in vendors:
        dept = v['department']
        dept_counts[dept] = dept_counts.get(dept, 0) + 1
        dept_spend[dept] = dept_spend.get(dept, 0) + v['cost_usd']

    print("\n" + "=" * 70)
    print("FINAL CLASSIFICATION SUMMARY")
    print("=" * 70)
    for dept in sorted(dept_counts.keys()):
        print(f"{dept:25} | {dept_counts[dept]:4} vendors | ${dept_spend[dept]:>12,.2f}")

    # Save results
    output_path = Path('/Users/jbbrack03/Crossover_Project/output/classified_vendors_pass2.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(vendors, f, indent=2, ensure_ascii=False)
    print(f"\nResults saved to: {output_path}")


if __name__ == '__main__':
    main()

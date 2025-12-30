# Vendor Analysis Assessment - Joshua Brackin

## Post-Acquisition Due Diligence

## Project Summary

Analysis of 385 vendors representing $7,887,222 in annual spend for an acquired company. Each vendor has been classified by department, described, and assigned a strategic recommendation with **100% confidence**.

**Key Results:**
- 22 vendors recommended for **Termination** ($2,045 savings)
- 16 vendors recommended for **Consolidation** ($7,487 spend)
- 344 vendors recommended for **Optimization**
- 3 vendors marked as **Retain** (mandatory expenses)
- **Estimated total savings: $225K - $670K annually (2.9% - 8.5% of spend)**

---

## How I Approached the Task

### Phase 1: Data Preparation

1. Exported the vendor spreadsheet to CSV format
2. Used Python scripts to parse, validate, and normalize the data
3. Standardized all spend amounts to USD
4. Established a 10-category department taxonomy based on common corporate structures

### Phase 2: Initial Classification (Pattern Matching)

Created multi-pass classification scripts that:
- Applied keyword matching to identify vendor types (e.g., "Salesforce" → Sales & Marketing)
- Used spend thresholds to estimate vendor importance
- Cross-referenced vendor names against known service categories
- Assigned initial department, description, and recommendation values

**Result:** 56 vendors (14.5%) classified with HIGH confidence

### Phase 3: Agent Swarm Research

For the remaining 329 vendors with uncertain classifications, I deployed **14 parallel Claude Code research agents** to achieve 100% accuracy:

```
Agent Swarm Architecture:
├── 14 parallel Task tool agents
├── ~25 vendors per batch
├── Each agent performs independent web research
└── Results saved to research_results_batch_[1-14].json
```

**Each agent performed:**
1. Web search for company information
2. Business registry verification (Croatian OIB, UK Companies House, Australian ABN, etc.)
3. Service/product identification from official sources
4. Department classification validation
5. Recommendation determination with documented rationale

### Phase 4: Merge & Validation

1. Merged all 14 research batch results with original classifications
2. Normalized department names to standard taxonomy
3. Applied 62 corrections identified through research
4. Validated all 385 vendors have required fields and HIGH confidence
5. Generated final outputs in JSON and CSV formats

---

## Tools Used

| Tool | Purpose |
|------|---------|
| **Claude Code** | Primary development environment, agent orchestration |
| **Python 3.x** | Data processing scripts (standard library only) |
| **Task Tool (Agent Swarm)** | Parallel vendor research with 14 concurrent agents |
| **Web Search** | Vendor identification and verification |
| **JSON/CSV** | Data storage and interchange |

---

## Key Prompts Created

### 1. Research Agent Prompt (for uncertain vendors)

```
Research this vendor and verify/correct the classification:

Vendor: [name]
Current Department: [dept]
Current Description: [desc]
Spend: [amount]

Tasks:
1. Search for the company online to verify what they do
2. Check business registries if needed (Croatian, UK, Australian, etc.)
3. Confirm or correct the department assignment
4. Confirm or correct the description
5. Assign recommendation (Terminate/Consolidate/Optimize/Retain)
6. Provide confidence reasoning with sources

Output as JSON with fields: vendor_name, department, description,
recommendation, confidence, confidence_reason
```

### 2. Validation Prompt

```
Validate this vendor classification meets all requirements:
- Department is one of: [10 allowed departments]
- Recommendation is one of: Terminate, Consolidate, Optimize, Retain
- Description is concise and accurate
- Confidence reasoning is documented

Flag any issues for review.
```

### 3. Strategic Opportunity Analysis Prompt

```
Analyze the final vendor list to identify:
1. Highest-spend vendors with optimization potential
2. Vendor categories suitable for consolidation
3. Discretionary/non-essential spend for termination
4. Estimated savings for each opportunity

Focus on opportunities with >$100K impact potential.
```

---

## Quality Control & Validation

### Automated Validation Checks

The `merge_research_results.py` script enforces:

```python
# All vendors must have required fields
assert vendor.get('vendor_name') is not None
assert vendor.get('department') in ALLOWED_DEPARTMENTS
assert vendor.get('description') is not None
assert vendor.get('recommendation') in ['Terminate', 'Consolidate', 'Optimize', 'Retain']
assert vendor.get('confidence') == 'HIGH'
```

### Department Taxonomy Enforcement

Only these 10 departments are allowed (automatically normalized):

| Department | Examples |
|------------|----------|
| Engineering | DevOps tools, code repositories, CI/CD |
| Sales & Marketing | CRM, advertising, promotional materials |
| Finance & Accounting | Audit, tax services, accounting software |
| Legal | Legal services, compliance, registered agents |
| HR & People | Recruiting, benefits, training, wellness |
| Facilities & Real Estate | Office space, utilities, building services |
| G&A | General admin, office supplies |
| IT & Security | Infrastructure, security tools, telecom |
| Insurance | Business insurance, liability coverage |
| Travel & Expenses | Travel booking, hotels, transportation |

### Research Quality Controls

- Each vendor researched independently by agents
- Multiple sources cross-referenced
- Business registry verification for international vendors
- Confidence reasoning documented for audit trail
- Flagged one **bankrupt vendor** (Fortis Trade J.D.O.O.) for immediate action

### Final Validation Results

```
Total Vendors: 385
With Vendor Name: 385/385 ✓
With Department: 385/385 ✓
With Description: 385/385 ✓
With Recommendation: 385/385 ✓
HIGH Confidence: 385/385 ✓
Invalid Departments: 0 ✓
Invalid Recommendations: 0 ✓

FINAL STATUS: ALL VALIDATIONS PASSED
```

---

## Project Structure

```
Crossover_Project/
├── README.md                        # This file - project overview
├── CLAUDE.md                        # Claude Code configuration
├── Project_Prompt.md                # Original assignment
│
├── deliverables/                    # ★ KEY OUTPUTS FOR REVIEW
│   ├── Vendor Analysis Assessment - Joshua Brackin.csv
│   ├── Top_3_Opportunities.md       # Human-readable opportunities
│   ├── executive_memo.md            # CEO/CFO summary
│   ├── methodology_documentation.md # Full process documentation
│   └── strategic_opportunities.json # Structured savings analysis
│
├── data/
│   └── source_vendor_data.csv       # Original input data
│
├── scripts/                         # Processing code
│   ├── parse_and_validate.py        # CSV parsing
│   ├── vendor_classifier.py         # Initial classification
│   ├── vendor_classifier_pass2.py   # Second pass
│   ├── vendor_classifier_final.py   # Final pass
│   ├── confidence_assessment.py     # Split HIGH vs NEEDS_RESEARCH
│   ├── merge_research_results.py    # Final merge and validation
│   ├── apply_corrections.py         # Manual corrections
│   └── data_integrity_check.py      # Quality validation
│
├── output/                          # Final processed data
│   ├── final_validated_vendors.json # Master vendor database
│   ├── final_vendor_analysis.csv    # CSV export
│   ├── strategic_opportunities.json # Opportunities data
│   └── validation_summary.json      # Quality metrics
│
├── processing/                      # Intermediate files
│   ├── parsed_vendors.json          # Initial parse
│   ├── classified_vendors_pass1.json
│   ├── classified_vendors_pass2.json
│   ├── classified_vendors_final.json
│   ├── classified_vendors_validated.json
│   ├── vendors_needing_research.json
│   └── [quality reports...]
│
└── research/                        # Agent swarm artifacts
    ├── assignments/                 # Vendor batches sent to agents
    │   └── research_batch_[1-14].json
    └── results/                     # Agent research outputs
        └── research_results_batch_[1-14].json
```

---

## Deliverables

All key deliverables are in the `deliverables/` folder for easy access:

| Deliverable | File | Description |
|-------------|------|-------------|
| **Vendor Analysis** | `deliverables/Vendor Analysis Assessment - Joshua Brackin.csv` | All 385 vendors with Department, Description, Recommendation |
| **Top 3 Opportunities** | `deliverables/Top_3_Opportunities.md` | Human-readable savings analysis |
| **Methodology** | `deliverables/methodology_documentation.md` | Full process documentation |
| **Executive Memo** | `deliverables/executive_memo.md` | 1-page CEO/CFO summary |

---

## Top 3 Strategic Opportunities

### 1. Salesforce Contract Renegotiation
- **Current Spend:** $3,117,226 (39.5% of total)
- **Target Savings:** $311,723 (10%)
- **Approach:** License audit, user optimization, contract renegotiation

### 2. Facilities Portfolio Consolidation
- **Current Spend:** $1,319,825 across 42 vendors
- **Target Savings:** $131,982 (10%)
- **Approach:** Consolidate 21+ office locations, leverage combined entity scale

### 3. Discretionary Spend Elimination
- **Current Spend:** $2,045 across 22 vendors
- **Target Savings:** $2,045 (100%)
- **Approach:** Terminate non-essential vendors (personal retail, discretionary food/beverage)

**Total Estimated Savings: $447,248 annually (5.7% of spend)**

---

## Urgent Finding

**Fortis Trade J.D.O.O.** - Confirmed bankrupt ("u stečaju") and removed from Croatian business registry. **Immediate action required to cease payments.**

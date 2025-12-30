# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Vendor Spend Analysis** project for post-acquisition due diligence. The goal is to classify ~385 vendors by department, provide descriptions, and assign cost optimization recommendations (Terminate/Consolidate/Optimize/Retain).

**Key Requirement:** 100% accuracy on all vendor classifications - vendors with uncertain classifications must be researched using parallel agent swarms.

## Running Scripts

All Python scripts are in `/scripts/` and use Python 3.x with only standard library dependencies:

```bash
# Parse source CSV and validate data
python3 scripts/parse_and_validate.py

# Multi-pass vendor classification
python3 scripts/vendor_classifier.py
python3 scripts/vendor_classifier_pass2.py
python3 scripts/vendor_classifier_final.py

# Assess confidence levels and identify vendors needing research
python3 scripts/confidence_assessment.py

# Merge research results into final output
python3 scripts/merge_research_results.py

# Apply manual corrections
python3 scripts/apply_corrections.py
```

## Architecture

### Data Flow Pipeline

1. **Input:** CSV file with vendor names and 12-month spend amounts
2. **Parse & Validate:** Extract and normalize vendor data to JSON
3. **Multi-Pass Classification:** Pattern matching assigns department/description/recommendation
4. **Confidence Assessment:** Split vendors into HIGH confidence vs NEEDS_RESEARCH
5. **Agent Swarm Research:** 14 parallel agents research uncertain vendors via web search
6. **Merge & Validate:** Combine research results, normalize departments, validate all fields
7. **Output:** Final JSON/CSV with 100% HIGH confidence classifications

### Department Taxonomy (10 categories)

Engineering, Sales & Marketing, Finance & Accounting, Legal, HR & People, Facilities & Real Estate, G&A, IT & Security, Insurance, Travel & Expenses

### Recommendation Framework

- **Terminate:** Non-essential/discretionary spend, personal expenses, bankrupt vendors
- **Consolidate:** Multiple vendors providing similar services
- **Optimize:** Essential services with negotiation potential
- **Retain:** Mandatory regulatory/government expenses

## Key Files

| File | Purpose |
|------|---------|
| `deliverables/` | **All key deliverables for review** |
| `output/final_validated_vendors.json` | Final vendor database with all classifications |
| `research/results/research_results_batch_[1-14].json` | Research agent outputs (preserve for audit) |
| `output/strategic_opportunities.json` | Top 3 savings opportunities with estimates |
| `output/validation_summary.json` | Quality metrics and statistics |

## Agent Swarm Pattern

For vendors requiring research, split into batches of ~25 vendors each and process with parallel Task tool agents. Each agent:

1. Web searches for company information
2. Verifies against business registries (Croatian OIB, UK Companies House, etc.)
3. Assigns/corrects department classification
4. Determines recommendation with confidence reasoning

Research results are saved to `research/results/research_results_batch_N.json` and merged via `merge_research_results.py`.

## Validation Requirements

All vendors must pass these checks before final output:
- `vendor_name`, `department`, `description`, `recommendation` fields populated
- `confidence` = "HIGH"
- `department` in allowed taxonomy list
- `recommendation` in [Terminate, Consolidate, Optimize, Retain]

# PO and Invoice Reconciliation Report

**Date**: 2025-12-11 21:08

## Document Summary
- **PO Number**: 332344
- **Invoice Number**: 19-1-01201
- **Vendor**: BANGBANG MOVERS

## Financial Summary
| Item | PO | Invoice | Difference |
|------|----|---------|------------|
| Total | $5,000.00 | $5,050.00 | $50.00 |

## Discrepancies

### ✅ Unit Price: Small Parcel Unit
- **PO Value**: $5.00
- **Invoice Value**: $5.05
- **Difference**: $0.05 (1.0%)
- **Percentage**: 1.0%
- **Severity**: INFO

### ✅ Line Total: Small Parcel Unit
- **PO Value**: $5,000.00
- **Invoice Value**: $5,050.00
- **Difference**: $50.00 (1.0%)
- **Percentage**: 1.0%
- **Severity**: INFO

### ✅ Total Amount
- **PO Value**: $5,000.00
- **Invoice Value**: $5,050.00
- **Difference**: $50.00 (1.0%)
- **Percentage**: 1.0%
- **Severity**: INFO

## Remediation Suggestions

### Accept Invoice (LOW Priority)
**Reasoning**: All discrepancies within tolerance. Total difference: $50.00
**Steps**:
- Process payment
- Document variance

## Tolerance Configuration
- **Percentage**: 5.0%
- **Absolute**: $100.00
- **Rule**: Whichever Is Lower
# PO and Invoice Reconciliation Report

**Date**: 2025-12-11 21:35

## Document Summary
- **PO Number**: 332344
- **Invoice Number**: 19-1-01201
- **Vendor**: BANGBANG MOVERS

## Financial Summary
| Item | PO | Invoice | Difference |
|------|----|---------|------------|
| Total | $5,000.00 | $5,050.00 | $50.00 |

## Discrepancies

### ✅ unit_price
- **PO Value**: 5.0
- **Invoice Value**: 5.05
- **Difference**: 0.05
- **Percentage**: 100.0%
- **Severity**: LOW

### ✅ total
- **PO Value**: 5000.0
- **Invoice Value**: 5050.0
- **Difference**: 50.0
- **Percentage**: 100.0%
- **Severity**: LOW

## Remediation Suggestions

### Monitor vendor (LOW Priority)
**Reasoning**: The discrepancies are within tolerance, but this could indicate a pattern of overcharging.
**Steps**:
- Keep a record of all invoices from this vendor and review them regularly for discrepancies.

## Tolerance Configuration
- **Percentage**: 5.0%
- **Absolute**: $100.00
- **Rule**: Whichever Is Lower
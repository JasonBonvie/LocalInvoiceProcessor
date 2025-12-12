# PO and Invoice Reconciliation Report

**Date**: 2025-12-11 21:28

## Document Summary
- **PO Number**: 332344
- **Invoice Number**: 19-1-01201
- **Vendor**: BANGBANG MOVERS

## Financial Summary
| Item | PO | Invoice | Difference |
|------|----|---------|------------|
| Total | $5,000.00 | $5,050.00 | $50.00 |

## Discrepancies

### ❌ unit_price
- **PO Value**: 5.0
- **Invoice Value**: 5.05
- **Difference**: 0.05
- **Percentage**: 100.0%
- **Severity**: LOW

### ❌ total
- **PO Value**: 5000.0
- **Invoice Value**: 5050.0
- **Difference**: 50.0
- **Percentage**: 100.0%
- **Severity**: LOW

## Remediation Suggestions

### Contact the vendor to discuss the price discrepancy (HIGH Priority)
**Reasoning**: The unit price and total amount on the invoice are higher than the PO. This discrepancy is not within the set tolerance limits.
**Steps**:
- Prepare a detailed email outlining the discrepancy
- Request for a revised invoice or a credit note for the difference
- If the vendor disagrees, escalate to the procurement team for negotiation

## Tolerance Configuration
- **Percentage**: 5.0%
- **Absolute**: $100.00
- **Rule**: Whichever Is Lower
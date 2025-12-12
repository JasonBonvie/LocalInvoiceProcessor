# PO and Invoice Reconciliation Report

## Document Summary
- **PO Number**: 332344
- **Invoice Number**: 19-1-01201
- **Reconciliation Date**: 2025-12-11 18:04
- **Overall Status**: ✅ All Discrepancies Within Tolerance

### Purchase Order Details
- **Vendor**: BANGBANG MOVERS
- **Order Date**: 07-29-2019
- **Payment Terms**: N/A

### Invoice Details
- **Vendor**: BANGBANG MOVERS
- **Invoice Date**: 08 - 01-2019
- **Due Date**: 11-01-2019

## Reconciliation Summary

| Metric | PO Value | Invoice Value | Difference | Status |
|--------|----------|---------------|------------|---------|
| Subtotal | $5,000.00 | $5,050.00 | $50.00 (1.0%) | ✅ Within Tolerance |
| **Total** | **$5,000.00** | **$5,050.00** | **$50.00 (1.0%)** | ✅ Within Tolerance |

## Line Item Comparison

| Item | PO Qty | PO Price | PO Total | Inv Qty | Inv Price | Inv Total | Status |
|------|--------|----------|----------|---------|-----------|-----------|---------|
| Small Parcel Unit | 1000.0 | $5.00 | $5,000.00 | 1000.0 | $5.05 | $5,050.00 | ⚠️ Price |

## Identified Discrepancies

### ℹ️ Informational
- Unit Price: Small Parcel Unit: $0.05 (1.0%)
- Line Total: Small Parcel Unit: $50.00 (1.0%)
- Subtotal: $50.00 (1.0%)
- Total Amount: $50.00 (1.0%)

## Remediation Suggestions

### 🟢 Accept Invoice with Documentation
**Reasoning**: All 4 discrepancies are within configured tolerance levels. Total difference of $50.00 is acceptable.

**Recommended Steps**:
1. Document the variance for audit trail
2. Process payment in full
3. Update forecast if this represents a trend
4. Consider reviewing tolerance settings if too many variances

**Alternative Actions**:
- Request explanation from vendor for record-keeping
- Flag for quarterly vendor review


## Applied Tolerance Rules
- **Percentage Tolerance**: 5.0%
- **Absolute Tolerance**: $100.00
- **Rule**: Whichever Is Lower

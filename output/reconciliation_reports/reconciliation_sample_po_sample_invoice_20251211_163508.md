# PO and Invoice Reconciliation Report

## Document Summary
- **PO Number**: PO-2024-001234
- **Invoice Number**: INV-2024-005678
- **Reconciliation Date**: 2025-12-11 16:35
- **Overall Status**: ⚠️ Discrepancies Found

### Purchase Order Details
- **Vendor**: Acme Corporation
- **Order Date**: 2024-12-01
- **Payment Terms**: Net 30

### Invoice Details
- **Vendor**: Acme Corporation
- **Invoice Date**: 2024-12-10
- **Due Date**: 2025-01-09
- **PO Reference**: PO-2024-001234

## Reconciliation Summary

| Metric | PO Value | Invoice Value | Difference | Status |
|--------|----------|---------------|------------|---------|
| Subtotal | $13,750.00 | $14,000.00 | $250.00 (1.8%) | ℹ️ Low Variance |
| Tax | $1,168.75 | $1,190.00 | $21.25 (1.8%) | ℹ️ Low Variance |
| Shipping | $250.00 | $275.00 | $25.00 (10.0%) | ✅ Within Tolerance |
| **Total** | **$15,168.75** | **$15,465.00** | **$296.25 (2.0%)** | ✅ Within Tolerance |

## Line Item Comparison

| Item | PO Qty | PO Price | PO Total | Inv Qty | Inv Price | Inv Total | Status |
|------|--------|----------|----------|---------|-----------|-----------|---------|
| Industrial Widget A | 100.0 | $50.00 | $5,000.00 | 100.0 | $51.00 | $5,100.00 | ⚠️ Price |
| Installation Service | 10.0 | $500.00 | $5,000.00 | 10.0 | $515.00 | $5,150.00 | ⚠️ Price |
| Industrial Widget B | 50.0 | $75.00 | $3,750.00 | 50.0 | $75.00 | $3,750.00 | ✅ Match |

## Identified Discrepancies

### 🟡 Medium Severity Issues
- **Shipping/Freight**: $250.00 → $275.00 (Difference: $25.00 (10.0%)) ✅

### 🟢 Low Severity Issues
- **Unit Price: Installation Service**: $500.00 → $515.00 (Difference: $15.00 (3.0%))
- **Line Total: Installation Service**: $5,000.00 → $5,150.00 (Difference: $150.00 (3.0%))

### ℹ️ Informational
- Unit Price: Industrial Widget A: $1.00 (2.0%)
- Line Total: Industrial Widget A: $100.00 (2.0%)
- Subtotal: $250.00 (1.8%)
- Tax Amount: $21.25 (1.8%)
- Total Amount: $296.25 (2.0%)

## Remediation Suggestions

### 🟡 Process with Adjustment Note
**Reasoning**: Discrepancies exist but are manageable. Total variance of $296.25 requires documentation but not payment hold.

**Recommended Steps**:
1. Calculate acceptable payment amount
2. Create internal adjustment documentation
3. Process payment with notes
4. Send variance report to vendor for their records

**Alternative Actions**:
- Request credit note for next invoice
- Adjust future PO to compensate

### 🟡 Review Price Agreement for Installation Service
**Reasoning**: Unit price variance detected - may indicate contract pricing not applied or price increase not communicated

**Recommended Steps**:
1. Check current vendor price agreement
2. Verify if price increase was authorized
3. Update price master if legitimate increase
4. Request credit if unauthorized increase


## Applied Tolerance Rules
- **Percentage Tolerance**: 5.0%
- **Absolute Tolerance**: $100.00
- **Rule**: Whichever Is Lower

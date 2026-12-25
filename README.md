# Utility Bill Generator (Electricity & Product Billing System)

A CLI-based Python billing engine for generating itemized electricity bills (using tiered consumption slabs) and product purchase invoices (with per-item discounts and GST).

## Features
- **Electricity Slab Calculator:** Applies progressive per-unit tariff tiers, fixed meter charges, and electricity duty.
- **Product Billing System:** Computes line totals, percentage discounts, subtotal, and GST.
- **Input Validation:** Guards against negative units, invalid quantities, or out-of-range discounts.
- **Receipt Export:** Saves itemized receipts as both `.txt` and `.json` inside `generated_bills/`.

## Run Locally
```bash
python3 billing_system.py
```

## Run Tests
```bash
python3 -m unittest discover -v
```

'''Electricity slab and product invoice billing system.'''

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

# Tiered slabs: (units_in_slab, rate_per_unit)
ELECTRICITY_SLABS = [
    (100, 3.50),
    (100, 5.00),
    (200, 6.50),
    (float("inf"), 8.00),
]
FIXED_METER_CHARGE = 75.00
ELECTRICITY_TAX_RATE = 0.05
DEFAULT_GST_RATE = 0.18


def calculate_electricity_bill(customer_name: str, units: float) -> dict:
    '''Calculate tiered electricity charges, fixed fee, and tax.'''
    if not customer_name or not customer_name.strip():
        raise ValueError("Customer name cannot be empty.")
    if units < 0:
        raise ValueError("Units consumed cannot be negative.")

    remaining = float(units)
    breakdown = []
    energy_charge = 0.0

    for slab_limit, rate in ELECTRICITY_SLABS:
        if remaining <= 0:
            break
        slab_units = min(remaining, slab_limit)
        slab_amount = round(slab_units * rate, 2)
        breakdown.append({
            "units": round(slab_units, 2),
            "rate": rate,
            "amount": slab_amount,
        })
        energy_charge += slab_amount
        remaining -= slab_units

    subtotal = round(energy_charge + FIXED_METER_CHARGE, 2)
    tax = round(subtotal * ELECTRICITY_TAX_RATE, 2)
    grand_total = round(subtotal + tax, 2)

    return {
        "bill_type": "electricity",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "customer_name": customer_name.strip(),
        "total_units": round(float(units), 2),
        "slab_breakdown": breakdown,
        "energy_charge": round(energy_charge, 2),
        "fixed_charge": FIXED_METER_CHARGE,
        "tax_rate_pct": int(ELECTRICITY_TAX_RATE * 100),
        "tax_amount": tax,
        "grand_total": grand_total,
    }


def calculate_product_bill(customer_name: str, items: list[dict], gst_rate: float = DEFAULT_GST_RATE) -> dict:
    '''Calculate itemized product invoice with discounts and GST.'''
    if not customer_name or not customer_name.strip():
        raise ValueError("Customer name cannot be empty.")
    if not items:
        raise ValueError("At least one product item is required.")
    if gst_rate < 0:
        raise ValueError("GST rate cannot be negative.")

    line_items = []
    subtotal = 0.0

    for item in items:
        name = str(item["name"]).strip()
        qty = int(item["qty"])
        unit_price = float(item["unit_price"])
        discount_pct = float(item.get("discount_pct", 0.0))

        if not name or qty <= 0 or unit_price < 0 or not (0.0 <= discount_pct <= 100.0):
            raise ValueError(f"Invalid item configuration: {item}")

        gross = round(qty * unit_price, 2)
        discount_amt = round(gross * (discount_pct / 100.0), 2)
        net = round(gross - discount_amt, 2)
        subtotal += net

        line_items.append({
            "name": name,
            "qty": qty,
            "unit_price": unit_price,
            "discount_pct": discount_pct,
            "net_total": net,
        })

    subtotal = round(subtotal, 2)
    gst_amount = round(subtotal * gst_rate, 2)
    grand_total = round(subtotal + gst_amount, 2)

    return {
        "bill_type": "product",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "customer_name": customer_name.strip(),
        "items": line_items,
        "subtotal": subtotal,
        "gst_rate_pct": int(round(gst_rate * 100)),
        "gst_amount": gst_amount,
        "grand_total": grand_total,
    }


def format_receipt(bill: dict) -> str:
    '''Render a human-readable itemized bill receipt.'''
    lines = [
        "=" * 50,
        f"{bill['bill_type'].upper()} BILL RECEIPT".center(50),
        "=" * 50,
        f"Customer : {bill['customer_name']}",
        f"Date     : {bill['timestamp']}",
        "-" * 50,
    ]

    if bill["bill_type"] == "electricity":
        lines.append(f"Total Units Consumed: {bill['total_units']} kWh")
        lines.append("Slab Breakdown:")
        for idx, slab in enumerate(bill["slab_breakdown"], start=1):
            lines.append(f"  Tier {idx}: {slab['units']:>6} units x Rs.{slab['rate']:<4.2f} = Rs.{slab['amount']:>8.2f}")
        lines.extend([
            "-" * 50,
            f"Energy Charge              : Rs.{bill['energy_charge']:>10.2f}",
            f"Fixed Meter Charge         : Rs.{bill['fixed_charge']:>10.2f}",
            f"Electricity Tax ({bill['tax_rate_pct']}%)       : Rs.{bill['tax_amount']:>10.2f}",
        ])
    else:
        lines.append(f"{'Item':<20}{'Qty':>5}{'Price':>10}{'Disc%':>7}{'Net':>8}")
        lines.append("-" * 50)
        for item in bill["items"]:
            lines.append(
                f"{item['name'][:19]:<20}{item['qty']:>5}{item['unit_price']:>10.2f}"
                f"{item['discount_pct']:>6.1f}%{item['net_total']:>8.2f}"
            )
        lines.extend([
            "-" * 50,
            f"Subtotal                   : Rs.{bill['subtotal']:>10.2f}",
            f"GST ({bill['gst_rate_pct']}%)                  : Rs.{bill['gst_amount']:>10.2f}",
        ])

    lines.extend([
        "=" * 50,
        f"GRAND TOTAL                : Rs.{bill['grand_total']:>10.2f}",
        "=" * 50,
    ])
    return "\n".join(lines)


def save_bill(bill: dict, output_dir: Path = Path("generated_bills")) -> tuple[Path, Path]:
    '''Export bill as both a readable text receipt and structured JSON.'''
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    prefix = f"{bill['bill_type']}_{stamp}"
    txt_path = output_dir / f"{prefix}.txt"
    json_path = output_dir / f"{prefix}.json"

    txt_path.write_text(format_receipt(bill) + "\n", encoding="utf-8")
    json_path.write_text(json.dumps(bill, indent=2), encoding="utf-8")
    return txt_path, json_path


def run_demo() -> None:
    elec = calculate_electricity_bill("Aarav Sharma", 245)
    print(format_receipt(elec))
    print()
    prod = calculate_product_bill(
        "Aarav Sharma",
        [
            {"name": "Mechanical Keyboard", "qty": 1, "unit_price": 2400.0, "discount_pct": 10},
            {"name": "USB-C Hub", "qty": 2, "unit_price": 850.0, "discount_pct": 5},
        ],
    )
    print(format_receipt(prod))
    txt_path, json_path = save_bill(prod)
    print(f"\nSaved sample invoice to {txt_path} and {json_path}")


def main() -> None:
    while True:
        print("\n--- Utility Bill Generator ---")
        print("1. Generate Electricity Bill")
        print("2. Generate Product Invoice")
        print("3. Run Demo Bills")
        print("4. Exit")
        choice = input("Choose an option (1-4): ").strip()

        try:
            if choice == "1":
                name = input("Customer name: ")
                units = float(input("Units consumed (kWh): "))
                bill = calculate_electricity_bill(name, units)
                print("\n" + format_receipt(bill))
                save_bill(bill)
            elif choice == "2":
                name = input("Customer name: ")
                count = int(input("Number of distinct products: "))
                items = []
                for i in range(count):
                    print(f"Item {i + 1}:")
                    items.append({
                        "name": input("  Name: "),
                        "qty": int(input("  Quantity: ")),
                        "unit_price": float(input("  Unit price (Rs.): ")),
                        "discount_pct": float(input("  Discount % (0 if none): ") or 0),
                    })
                bill = calculate_product_bill(name, items)
                print("\n" + format_receipt(bill))
                save_bill(bill)
            elif choice == "3":
                run_demo()
            elif choice == "4":
                break
            else:
                print("Please enter a number from 1 to 4.")
        except ValueError as err:
            print(f"Input error: {err}")


if __name__ == "__main__":
    main()

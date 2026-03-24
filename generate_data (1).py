"""
generate_data.py
Generates realistic procurement dataset extending the NALCO lead-time project.
Saves to procurement_data.csv
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

random.seed(99)
np.random.seed(99)

SUPPLIERS = [
    ("S001", "Tata Chemicals", "Raw Material"),
    ("S002", "IOCL Petrochemicals", "Raw Material"),
    ("S003", "Hindustan Zinc", "Metal"),
    ("S004", "JSW Steel", "Metal"),
    ("S005", "Siemens India", "Equipment"),
    ("S006", "ABB India", "Equipment"),
    ("S007", "3M India", "Consumables"),
    ("S008", "Saint-Gobain", "Consumables"),
]

MATERIALS = [
    ("M001", "Aluminium Fluoride", "Raw Material", 45000),
    ("M002", "Caustic Soda", "Raw Material", 18000),
    ("M003", "Calcined Petroleum Coke", "Raw Material", 22000),
    ("M004", "Steel Plates", "Metal", 75000),
    ("M005", "Copper Cables", "Metal", 120000),
    ("M006", "Hydraulic Pump", "Equipment", 380000),
    ("M007", "Safety Gloves", "Consumables", 850),
    ("M008", "Welding Electrodes", "Consumables", 3200),
]

PLANTS = ["Angul", "Nalconagar", "Damanjodi", "Vizag"]

def random_date(start_days=365, end_days=0):
    days = random.randint(end_days, start_days)
    return datetime.today() - timedelta(days=days)

def generate_procurement(n=200):
    rows = []
    for i in range(1, n + 1):
        mat_id, mat_name, mat_cat, unit_price = random.choice(MATERIALS)
        sup_id, sup_name, sup_cat = random.choice(SUPPLIERS)
        plant = random.choice(PLANTS)

        order_date = random_date(365, 10)
        # Lead time depends on category (with noise)
        base_lead = {"Raw Material": 18, "Metal": 25, "Equipment": 45, "Consumables": 8}[mat_cat]
        actual_lead = max(1, int(np.random.normal(base_lead, base_lead * 0.25)))
        delivery_date = order_date + timedelta(days=actual_lead)

        quantity = random.randint(10, 500)
        total_cost = round(quantity * unit_price * random.uniform(0.9, 1.15), 2)
        on_time = actual_lead <= base_lead * 1.1

        rows.append({
            "po_id": f"PO-{i:04d}",
            "material_id": mat_id,
            "material_name": mat_name,
            "material_category": mat_cat,
            "supplier_id": sup_id,
            "supplier_name": sup_name,
            "plant": plant,
            "order_date": order_date.strftime("%Y-%m-%d"),
            "delivery_date": delivery_date.strftime("%Y-%m-%d"),
            "actual_lead_days": actual_lead,
            "expected_lead_days": base_lead,
            "quantity": quantity,
            "unit_price": unit_price,
            "total_cost": total_cost,
            "on_time_delivery": on_time,
        })
    return pd.DataFrame(rows)

if __name__ == "__main__":
    df = generate_procurement(200)
    df.to_csv("procurement_data.csv", index=False)
    print(f"✅ Generated {len(df)} procurement records → procurement_data.csv")
    print(df.head())

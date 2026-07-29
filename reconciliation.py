import pandas as pd

file_path = "data/BharatTrip_Refund_Data.xlsx"

support = pd.read_excel(file_path, sheet_name="Support_Tracker")
finance = pd.read_excel(file_path, sheet_name="Finance_Tracker")
escalations = pd.read_excel(file_path, sheet_name="Escalations")

# Clean IDs
support["Ticket ID"] = support["Ticket ID"].astype(str).str.strip().str.replace(" ", "-", regex=False)
finance["Ref No"] = finance["Ref No"].astype(str).str.strip().str.replace(" ", "-", regex=False)

# Merge
merged = pd.merge(
    support,
    finance,
    left_on="Ticket ID",
    right_on="Ref No",
    how="outer",
    indicator=True
)

# KPIs
total_support = len(support)
total_finance = len(finance)
matched = (merged["_merge"] == "both").sum()
support_only = (merged["_merge"] == "left_only").sum()
finance_only = (merged["_merge"] == "right_only").sum()

accuracy = round((matched / len(merged)) * 100, 2)

pending = merged[
    (merged["Status"] == "Closed") &
    (merged["Payout Status"] == "Pending Payout")
]

open_escalations = escalations[escalations["Status"] != "Resolved"]

print("=" * 60)
print("REFUND RECONCILIATION DASHBOARD")
print("=" * 60)

print(f"Total Support Records      : {total_support}")
print(f"Total Finance Records      : {total_finance}")
print(f"Matched Records            : {matched}")
print(f"Support Only Records       : {support_only}")
print(f"Finance Only Records       : {finance_only}")
print(f"Reconciliation Accuracy    : {accuracy}%")
print(f"Pending Refunds            : {len(pending)}")
print(f"Open Escalations           : {len(open_escalations)}")
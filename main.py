"""Clean fictional expense data and perform exploratory analysis."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

DATA_FILE = Path(__file__).with_name("expenses.csv")
OUTPUT_DIR = Path(__file__).parent

def clean_expenses(df: pd.DataFrame) -> pd.DataFrame:
    """Return cleaned data: remove duplicates, repair missing values, reject invalid amounts."""
    required = {"date", "category", "amount", "description"}
    missing_cols = required - set(df.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns: {sorted(missing_cols)}")

    cleaned = df.copy()
    cleaned["date"] = pd.to_datetime(cleaned["date"], errors="coerce")
    cleaned["category"] = cleaned["category"].astype("string").str.strip()
    cleaned["description"] = cleaned["description"].astype("string").str.strip()
    cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce")

    # Remove exact duplicate rows before imputing values.
    cleaned = cleaned.drop_duplicates()
    # Rows without a valid date, category, or positive amount cannot be analysed reliably.
    cleaned = cleaned.dropna(subset=["date", "category", "amount"])
    cleaned = cleaned[cleaned["category"].ne("") & cleaned["amount"].gt(0)]
    cleaned["description"] = cleaned["description"].fillna("Not provided")
    cleaned["amount"] = cleaned["amount"].round(2)
    cleaned = cleaned.sort_values("date").reset_index(drop=True)
    return cleaned

def analyse(df: pd.DataFrame):
    """Return category totals and save a labelled bar chart."""
    if df.empty:
        raise ValueError("No valid expense records available for analysis.")
    totals = (df.groupby("category", as_index=False)["amount"]
                .sum()
                .sort_values("amount", ascending=False))
    totals["amount"] = totals["amount"].round(2)

    ax = totals.plot(kind="bar", x="category", y="amount", legend=False,
                     color="steelblue", figsize=(9, 5))
    ax.set_title("Total Expenses by Category")
    ax.set_xlabel("Expense Category")
    ax.set_ylabel("Total Amount")
    ax.bar_label(ax.containers[0], fmt="%.2f", padding=3)
    plt.xticks(rotation=35, ha="right")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "category_expenses.png", dpi=150)
    plt.close()
    return totals

def main():
    raw = pd.read_csv(DATA_FILE)
    cleaned = clean_expenses(raw)
    cleaned.to_csv(OUTPUT_DIR / "clean.csv", index=False, date_format="%Y-%m-%d")
    totals = analyse(cleaned)
    print(f"Original records: {len(raw)}")
    print(f"Cleaned records: {len(cleaned)}")
    print("\nCategory-wise totals:")
    print(totals.to_string(index=False))
    print("\nSaved clean.csv and category_expenses.png")

if __name__ == "__main__":
    main()

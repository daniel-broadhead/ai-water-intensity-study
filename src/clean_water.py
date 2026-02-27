from __future__ import annotations

from pathlib import Path
import pandas as pd

GAL_TO_L = 3.78541


def _clean_cols(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = (
        df.columns.astype(str)
        .str.replace("\n", " ", regex=False)
        .str.replace("  ", " ", regex=False)
        .str.strip()
    )
    return df


def build_water_annual(
    year: int,
    raw_root: str | Path,
    workbook_name: str | None = None,
    sheet_name: str = "8D Cooling System Information",
    skiprows: int = 4,
) -> pd.DataFrame:
    """
    Returns plant-year cooling water totals in SI units (m^3, ML).
    Output columns:
      Year, Plant ID, cooling_type, withdrawal_m3, consumption_m3, withdrawal_ML, consumption_ML
    """
    raw_root = Path(raw_root)

    if workbook_name is None:
        workbook_name = f"EIA923_Schedule_8_Annual_Envir_Infor_{year}_Final.xlsx"

    file_path = raw_root / "form_923" / str(year) / workbook_name
    if not file_path.exists():
        raise FileNotFoundError(f"Water workbook not found: {file_path}")

  
    header_probe = pd.read_excel(
        file_path,
        sheet_name=sheet_name,
        skiprows=skiprows,
        nrows=0,  
    )
    raw_cols = list(header_probe.columns)

    def find_col(keyword: str) -> str:
        key = keyword.lower()
        for c in raw_cols:
            if key in str(c).replace("\n", " ").lower():
                return c
        raise KeyError(f"Could not find column containing '{keyword}'. Columns: {raw_cols}")

    year_col = find_col("Year")
    month_col = find_col("Month")
    plant_col = find_col("Plant ID")
    cooling_col = find_col("Type of Cooling System")
    withdraw_col = find_col("Withdrawal Volume")
    consump_col = find_col("Consumption Volume")

    df = pd.read_excel(
        file_path,
        sheet_name=sheet_name,
        skiprows=skiprows,
        usecols=[year_col, month_col, plant_col, cooling_col, withdraw_col, consump_col],
    )

    df = _clean_cols(df)

    # Keep required columns (after cleaning, names should match)
    needed = [
        "Year",
        "Month",
        "Plant ID",
        "Type of Cooling System",
        "Withdrawal Volume (million gallons)",
        "Consumption Volume (million gallons)",
    ]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise KeyError(
            "Missing expected columns in water sheet after cleaning. Missing: "
            f"{missing}\nFound columns: {df.columns.tolist()}"
        )

    df = df[needed].copy()

    # Numeric conversion
    df["Withdrawal Volume (million gallons)"] = pd.to_numeric(
        df["Withdrawal Volume (million gallons)"], errors="coerce"
    )
    df["Consumption Volume (million gallons)"] = pd.to_numeric(
        df["Consumption Volume (million gallons)"], errors="coerce"
    )

    # Aggregate monthly -> annual per plant
    annual = (
        df.groupby(["Year", "Plant ID"], as_index=False)
          .agg(
              cooling_type=("Type of Cooling System", "first"),
              withdrawal_mg=("Withdrawal Volume (million gallons)", "sum"),
              consumption_mg=("Consumption Volume (million gallons)", "sum"),
          )
    )

    # Convert million gallons -> liters -> m^3 and ML
    annual["withdrawal_liters"] = annual["withdrawal_mg"] * 1_000_000 * GAL_TO_L
    annual["consumption_liters"] = annual["consumption_mg"] * 1_000_000 * GAL_TO_L

    annual["withdrawal_m3"] = annual["withdrawal_liters"] / 1000
    annual["consumption_m3"] = annual["consumption_liters"] / 1000

    annual["withdrawal_ML"] = annual["withdrawal_liters"] / 1_000_000
    annual["consumption_ML"] = annual["consumption_liters"] / 1_000_000

    # Drop imperial + intermediate liters
    annual = annual.drop(
        columns=["withdrawal_mg", "consumption_mg", "withdrawal_liters", "consumption_liters"]
    )

    # Merge-friendly dtypes
    annual["Year"] = annual["Year"].astype("Int64")
    annual["Plant ID"] = annual["Plant ID"].astype("Int64")

    return annual
from __future__ import annotations

from pathlib import Path
import pandas as pd


def _clean_cols(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = (
        df.columns.astype(str)
        .str.replace("\n", " ", regex=False)
        .str.replace("  ", " ", regex=False)
        .str.strip()
    )
    return df


def build_gen_annual(
    year: int,
    raw_root: str | Path,
    workbook_name: str | None = None,
    sheet_name: str = "Page 1 Generation and Fuel Data",
    skiprows: int = 5,
) -> pd.DataFrame:
    """
    Returns annual generation totals per plant (MWh).
    Output columns:
      Year, Plant ID, State, total_mwh
    """
    raw_root = Path(raw_root)

    if workbook_name is None:
        workbook_name = f"EIA923_Schedules_2_3_4_5_M_12_{year}_Final_Revision.xlsx"

    file_path = raw_root / "form_923" / str(year) / workbook_name
    if not file_path.exists():
        raise FileNotFoundError(f"Generation workbook not found: {file_path}")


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

    year_col = find_col("YEAR")         
    plant_col = find_col("Plant Id")    
    state_col = find_col("Plant State") 
    netgen_col = find_col("Net Generation")  

    df = pd.read_excel(
        file_path,
        sheet_name=sheet_name,
        skiprows=skiprows,
        usecols=[year_col, plant_col, state_col, netgen_col],
    )

    df = _clean_cols(df)

   
    df = df.rename(
        columns={
            year_col: "YEAR",
            plant_col: "Plant Id",
            state_col: "Plant State",
            netgen_col: "Net Generation (Megawatthours)",
        }
    )

    needed = ["YEAR", "Plant Id", "Plant State", "Net Generation (Megawatthours)"]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise KeyError(
            "Missing expected columns in generation sheet after cleaning/rename. Missing: "
            f"{missing}\nFound columns: {df.columns.tolist()}"
        )

    gen = df[needed].copy()

    # Convert generation numeric
    gen["Net Generation (Megawatthours)"] = pd.to_numeric(
        gen["Net Generation (Megawatthours)"], errors="coerce"
    )

    # Rename to consistent schema
    gen = gen.rename(
        columns={
            "YEAR": "Year",
            "Plant Id": "Plant ID",
            "Plant State": "State",
            "Net Generation (Megawatthours)": "total_mwh",
        }
    )

   
    gen["Year"] = pd.to_numeric(gen["Year"], errors="coerce")
    gen["Plant ID"] = pd.to_numeric(gen["Plant ID"], errors="coerce")

    gen = gen.dropna(subset=["Year", "Plant ID"])

    gen["Year"] = gen["Year"].astype("Int64")
    gen["Plant ID"] = gen["Plant ID"].astype("Int64")

   
    gen_annual = (
        gen.groupby(["Year", "Plant ID", "State"], as_index=False)
           .agg(total_mwh=("total_mwh", "sum"))
    )

    # Keep only positive generation
    gen_annual = gen_annual[gen_annual["total_mwh"] > 0].copy()

    return gen_annual
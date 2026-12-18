
from pathlib import Path
import pandas as pd

DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "owid_energy.csv"
)


def load_dataset():
    if not DATA_FILE.exists():
        raise FileNotFoundError("Energy dataset not found.")

    df = pd.read_csv(DATA_FILE)

    if df.empty:
        raise ValueError("Energy dataset is empty.")

    return df


def get_dataset_info():
    df = load_dataset()

    return {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "columns": df.columns.tolist(),
        "country_column": "country",
        "year_column": "year"
    }


def get_country_data(df):
    country_mask = (
        df["iso_code"]
        .fillna("")
        .astype(str)
        .str.fullmatch(r"[A-Z]{3}")
    )

    return df[country_mask].copy()


def get_countries():
    df = get_country_data(load_dataset())

    return sorted(
        df["country"].dropna().unique().tolist()
    )


def get_preview():
    df = load_dataset()

    preview = df.head(5).astype(object)
    preview = preview.where(pd.notna(preview), None)

    return preview.to_dict(orient="records")


def get_renewable_rankings(year=None, limit=10):

    df = get_country_data(load_dataset())

    indicator = "renewables_electricity_share_pct"

    required = [
        "country",
        "year",
        indicator,
        "electricity_generation_twh"
    ]

    for column in required:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    df["year"] = pd.to_numeric(
        df["year"], errors="coerce"
    )

    df[indicator] = pd.to_numeric(
        df[indicator], errors="coerce"
    )

    df["electricity_generation_twh"] = pd.to_numeric(
        df["electricity_generation_twh"], errors="coerce"
    )

    df = df.dropna(
        subset=[
            "country",
            "year",
            indicator,
            "electricity_generation_twh"
        ]
    )

    df = df[
        (df[indicator] >= 0) &
        (df[indicator] <= 100) &
        (df["electricity_generation_twh"] > 0)
    ]

    if df.empty:
        raise ValueError("No valid renewable electricity data found.")

    if year is None:
        selected_year = int(df["year"].max())
    else:
        selected_year = int(year)

    df = df[df["year"] == selected_year].copy()

    if df.empty:
        raise ValueError(f"No data available for {selected_year}.")

    df = df.sort_values(
        by=indicator,
        ascending=False
    ).head(limit)

    results = df[
        [
            "country",
            "iso_code",
            "year",
            indicator,
            "electricity_generation_twh"
        ]
    ]

    return {
        "year": selected_year,
        "total_results": len(results),
        "ranking": results.to_dict(orient="records")
    }
def get_country_history(country):
    df = get_country_data(load_dataset())

    required_columns = [
        "country",
        "year",
        "renewables_electricity_share_pct",
        "electricity_generation_twh"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    # Find the selected country
    country_data = df[
        df["country"].str.casefold() == country.strip().casefold()
    ].copy()

    if country_data.empty:
        raise ValueError(f"Country not found: {country}")

    # Convert values into numbers
    country_data["year"] = pd.to_numeric(
        country_data["year"], errors="coerce"
    )

    country_data["renewables_electricity_share_pct"] = pd.to_numeric(
        country_data["renewables_electricity_share_pct"],
        errors="coerce"
    )

    country_data["electricity_generation_twh"] = pd.to_numeric(
        country_data["electricity_generation_twh"],
        errors="coerce"
    )

    # Remove rows with missing values
    country_data = country_data.dropna(
        subset=[
            "year",
            "renewables_electricity_share_pct",
            "electricity_generation_twh"
        ]
    )

    country_data = country_data.sort_values("year")

    history = country_data[
        [
            "year",
            "renewables_electricity_share_pct",
            "electricity_generation_twh"
        ]
    ].to_dict(orient="records")

    return {
        "country": country.strip(),
        "total_results": len(history),
        "history": history
    }
def get_country_comparison(country1, country2):
    df = get_country_data(load_dataset())

    indicator = "renewables_electricity_share_pct"

    def get_country_records(country):
        country_df = df[
            df["country"].str.casefold()
            == country.strip().casefold()
        ].copy()

        if country_df.empty:
            raise ValueError(f"Country not found: {country}")

        country_df["year"] = pd.to_numeric(
            country_df["year"], errors="coerce"
        )

        country_df[indicator] = pd.to_numeric(
            country_df[indicator], errors="coerce"
        )

        country_df = country_df.dropna(
            subset=["year", indicator]
        )

        country_df = country_df[
            (country_df[indicator] >= 0)
            & (country_df[indicator] <= 100)
        ]

        return country_df[["year", indicator]].rename(
            columns={indicator: "share"}
        )

    first = get_country_records(country1)
    second = get_country_records(country2)

    first = first.rename(
        columns={"share": "country1_share"}
    )

    second = second.rename(
        columns={"share": "country2_share"}
    )

    comparison = pd.merge(
        first,
        second,
        on="year",
        how="outer"
    ).sort_values("year")

    comparison["year"] = comparison["year"].astype(int)

    comparison = comparison.astype(object)
    comparison = comparison.where(
        pd.notna(comparison), None
    )
    return {
        "country1": country1.strip(),
        "country2": country2.strip(),
        "total_results": len(comparison),
        "history": comparison.to_dict(orient="records")
    }
def get_electricity_mix(country):
    df = get_country_data(load_dataset())

    country_data = df[
        df["country"].str.casefold()
        == country.strip().casefold()
    ].copy()

    if country_data.empty:
        raise ValueError(f"Country not found: {country}")

    generation_column = "electricity_generation_twh"

    country_data["year"] = pd.to_numeric(
        country_data["year"], errors="coerce"
    )

    country_data[generation_column] = pd.to_numeric(
        country_data[generation_column], errors="coerce"
    )

    country_data = country_data.dropna(
        subset=["year", generation_column]
    )

    if country_data.empty:
        raise ValueError("No electricity generation data available.")

    # Find the latest year with total generation data
    latest_year = int(country_data["year"].max())

    latest_data = country_data[
        country_data["year"] == latest_year
    ].iloc[0]

    # Electricity sources and their dataset columns
    sources = {
        "Coal": "coal",
        "Gas": "gas",
        "Oil": "oil",
        "Nuclear": "nuclear",
        "Hydro": "hydro",
        "Wind": "wind",
        "Solar": "solar",
        "Bioenergy": "bioenergy",
        "Other renewables": "other_renewables_excluding_bioenergy"
    }

    mix = []

    for source_name, prefix in sources.items():
        generation_column = f"{prefix}_electricity_twh"
        share_column = f"{prefix}_electricity_share_pct"

        generation = latest_data.get(generation_column)
        share = latest_data.get(share_column)

        mix.append({
            "source": source_name,
            "generation_twh": (
                float(generation)
                if pd.notna(generation) else None
            ),
            "share_pct": (
                float(share)
                if pd.notna(share) else None
            )
        })

    return {
        "country": country.strip(),
        "year": latest_year,
        "total_generation_twh": float(
            latest_data["electricity_generation_twh"]
        ),
        "mix": mix
    }

  
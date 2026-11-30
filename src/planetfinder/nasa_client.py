
import requests
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone

NASA_TAP_URL = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"

BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "data" / "raw"
METADATA_DIR = BASE_DIR / "data" / "metadata"

RAW_DIR.mkdir(parents=True, exist_ok=True)
METADATA_DIR.mkdir(parents=True, exist_ok=True)


def fetch_confirmed_planets():

    query = """
    SELECT
        pl_name,
        hostname,
        sy_dist,
        pl_rade,
        pl_bmasse,
        pl_orbper,
        pl_eqt,
        st_teff,
        disc_year,
        discoverymethod
    FROM pscomppars
    """

    params = {
        "query": query,
        "format": "csv"
    }

    print("Connecting to NASA Exoplanet Archive...")

    response = requests.get(
        NASA_TAP_URL,
        params=params,
        timeout=120
    )

    response.raise_for_status()

    from io import StringIO

    df = pd.read_csv(StringIO(response.text))

    if df.empty:
        raise ValueError("NASA returned an empty dataset.")

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    output_file = RAW_DIR / f"confirmed_planets_{timestamp}.csv"

    df.to_csv(output_file, index=False)

    metadata = {
        "source": "NASA Exoplanet Archive",
        "table": "pscomppars",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "records": len(df),
        "columns": list(df.columns),
        "file": output_file.name
    }

    import json

    metadata_file = METADATA_DIR / f"metadata_{timestamp}.json"

    with open(metadata_file, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    print("\nNASA DATA SUCCESSFULLY RETRIEVED!")
    print("--------------------------------")
    print("Total planets:", len(df))
    print("Total columns:", len(df.columns))
    print("Saved to:", output_file)

    return df


if __name__ == "__main__":

    planets = fetch_confirmed_planets()

    print("\nFIRST 10 EXOPLANETS")
    print("--------------------------------")

    print(planets.head(10).to_string(index=False))

    print("\nDATASET INFORMATION")
    print("--------------------------------")

    print(planets.info())

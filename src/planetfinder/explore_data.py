
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]
RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_dataset():

    files = list(RAW_DIR.glob("confirmed_planets_*.csv"))

    if not files:
        raise FileNotFoundError("No NASA dataset found!")

    latest_file = max(files, key=lambda f: f.stat().st_mtime)

    print("Loading:", latest_file.name)

    df = pd.read_csv(latest_file)

    return df


def explore_data(df):

    print("\n========== DATASET OVERVIEW ==========")

    print("Shape:", df.shape)
    print("\nColumns:")
    print(df.columns.tolist())

    print("\n========== DATA TYPES ==========")
    print(df.dtypes)

    print("\n========== MISSING VALUES ==========")

    missing = pd.DataFrame({
        "Missing Count": df.isnull().sum(),
        "Missing Percentage": (df.isnull().mean() * 100).round(2)
    })

    print(missing)

    missing.to_csv(OUTPUT_DIR / "missing_values.csv")

    print("\n========== DUPLICATE RECORDS ==========")

    print("Duplicate rows:", df.duplicated().sum())
    print("Duplicate planet names:", df["pl_name"].duplicated().sum())

    print("\n========== STATISTICAL SUMMARY ==========")

    print(df.describe().round(2))

    df.describe().to_csv(OUTPUT_DIR / "statistical_summary.csv")

    print("\n========== DISCOVERY METHODS ==========")

    methods = df["discoverymethod"].value_counts()

    print(methods)

    print("\n========== DISCOVERIES BY YEAR ==========")

    years = df["disc_year"].value_counts().sort_index()

    print(years.tail(15))

    # Plot 1: Discovery methods
    plt.figure(figsize=(10, 6))

    methods.plot(kind="bar")

    plt.title("Exoplanets by Discovery Method")
    plt.xlabel("Discovery Method")
    plt.ylabel("Number of Planets")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    plt.savefig(OUTPUT_DIR / "discovery_methods.png")
    plt.close()

    # Plot 2: Discovery timeline
    plt.figure(figsize=(12, 6))

    years.plot(kind="line", marker="o")

    plt.title("Exoplanet Discoveries by Year")
    plt.xlabel("Discovery Year")
    plt.ylabel("Number of Planets")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    plt.savefig(OUTPUT_DIR / "discovery_timeline.png")
    plt.close()

    # Plot 3: Planet radius distribution
    plt.figure(figsize=(10, 6))

    df["pl_rade"].dropna().plot(
        kind="hist",
        bins=40,
        edgecolor="black"
    )

    plt.title("Distribution of Exoplanet Radii")
    plt.xlabel("Planet Radius (Earth Radii)")
    plt.ylabel("Frequency")
    plt.tight_layout()

    plt.savefig(OUTPUT_DIR / "planet_radius_distribution.png")
    plt.close()

    # Plot 4: Planet mass distribution
    plt.figure(figsize=(10, 6))

    df["pl_bmasse"].dropna().plot(
        kind="hist",
        bins=40,
        edgecolor="black"
    )

    plt.title("Distribution of Exoplanet Masses")
    plt.xlabel("Planet Mass (Earth Masses)")
    plt.ylabel("Frequency")
    plt.tight_layout()

    plt.savefig(OUTPUT_DIR / "planet_mass_distribution.png")
    plt.close()

    # Plot 5: Distance vs planet radius
    plt.figure(figsize=(10, 6))

    plt.scatter(
        df["sy_dist"],
        df["pl_rade"],
        alpha=0.5
    )

    plt.title("Planet Radius vs Distance from Earth")
    plt.xlabel("Distance (Parsecs)")
    plt.ylabel("Planet Radius (Earth Radii)")
    plt.tight_layout()

    plt.savefig(OUTPUT_DIR / "distance_vs_radius.png")
    plt.close()

    print("\n========== EXPLORATION COMPLETE ==========")

    print("Reports and plots saved to:", OUTPUT_DIR)


if __name__ == "__main__":

    planets = load_dataset()

    explore_data(planets)

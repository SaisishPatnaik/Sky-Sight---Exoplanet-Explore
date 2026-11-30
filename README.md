# 🪐 Sky Sight - Exoplanet Explorer

An interactive exoplanet exploration platform powered by real data from the **NASA Exoplanet Archive**.

Explore thousands of confirmed exoplanets, investigate their discovery methods, compare planetary characteristics, and visualize planetary systems in interactive 3D.

Live Link : https://sky-sight---exoplanet-explore-xycr47x7wnj8ig73ujkda5.streamlit.app/


## ✨ Features

- **NASA Data Integration** – Explore confirmed exoplanets using NASA archive data.
- **Interactive Dashboard** – Visualize discovery trends, planetary distributions and statistics.
- **Planet Explorer** – Search and filter planets by name, discovery method, year and physical properties.
- **Habitability Screening** – Identify preliminary candidates using radius and temperature ranges.
- **Compare Worlds** – Compare planetary characteristics side by side.
- **Planet Profiles** – Inspect individual exoplanet properties and host stars.
- **3D Universe** – Explore illustrative orbital systems in an interactive 3D environment.
- **Discovery Methods Guide** – Learn how astronomers detect planets beyond our Solar System.

## 🛠️ Tech Stack

- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- NASA Exoplanet Archive

## 📊 Data Source

NASA Exoplanet Archive  
https://exoplanetarchive.ipac.caltech.edu/

## 🚀 Run Locally

Clone the repository:

```bash
git clone https://github.com/SaisishPatnaik/PlanetFinder.git
cd PlanetFinder
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Launch the application:

```bash
streamlit run app.py
```

## 📁 Project Structure

```text
PlanetFinder/
├── app.py
├── visualization_3d.py
├── requirements.txt
├── pyproject.toml
├── data/
│   └── raw/
├── notebooks/
└── src/
    └── planetfinder/
        ├── nasa_client.py
        └── explore_data.py
```

## 🌌 Project Purpose

Sky Sight - Exoplanet Explorer aims to make exoplanet research and astronomical data more accessible through interactive visualization and educational exploration.

**Note:** Habitability screening is preliminary and does not establish whether a planet can support life. 3D orbital visualizations use illustrative spacing rather than physically accurate orbital scales.

---

Developed by **Saisish Patnaik**

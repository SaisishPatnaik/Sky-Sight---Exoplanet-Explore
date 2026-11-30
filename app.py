
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from visualization_3d import render_3d_universe


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Sky Sight | NASA Exoplanet Explorer",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM STYLING
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Orbitron:wght@500;600;700;800&display=swap');

.stApp {
    background: linear-gradient(135deg, #050816 0%, #0b1025 55%, #10172f 100%);
    color: #E6ECFF;
    font-family: 'Inter', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

h1, h2, h3 {
    font-family: 'Orbitron', sans-serif !important;
    color: #EAF0FF !important;
}

p, label, span, div {
    font-family: 'Inter', sans-serif;
}

[data-testid="stSidebar"] {
    background: #080D1B;
    border-right: 1px solid #1B2A4A;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #111C38, #0B142A);
    border: 1px solid #243B68;
    padding: 20px;
    border-radius: 14px;
    box-shadow: 0 0 18px rgba(44, 113, 255, 0.08);
}

[data-testid="stMetricValue"] {
    color: #67B7FF !important;
    font-weight: 800;
}

[data-testid="stMetricLabel"] {
    color: #A8B8D8 !important;
}

.stButton > button {
    background: linear-gradient(90deg, #1769FF, #6C63FF);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

.stButton > button:hover {
    box-shadow: 0 0 18px rgba(70, 130, 255, 0.5);
    border: none;
}

[data-testid="stTabs"] button {
    color: #AFC4EA;
}

[data-testid="stTabs"] button[aria-selected="true"] {
    color: #67B7FF;
    border-bottom-color: #67B7FF;
}

hr {
    border-color: #26385C;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #26385C;
    border-radius: 10px;
}

.hero {
    padding: 28px;
    border-radius: 18px;
    background: linear-gradient(120deg, #101D3D, #11132C, #17234A);
    border: 1px solid #2C4778;
    margin-bottom: 25px;
    box-shadow: 0 0 35px rgba(43, 111, 255, 0.10);
}

.hero-title {
    font-family: 'Orbitron', sans-serif;
    font-size: 35px;
    font-weight: 800;
    color: #FFFFFF;
}

.hero-subtitle {
    color: #A9BCE0;
    font-size: 15px;
    margin-top: 8px;
}

.info-card {
    background: #101B35;
    border: 1px solid #263D69;
    border-radius: 12px;
    padding: 18px;
    margin-bottom: 12px;
}

.small-note {
    color: #91A6CC;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# LOAD NASA DATA
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "raw"


@st.cache_data
def load_data(file_path, modified_time):
    data = pd.read_csv(file_path)

    numeric_columns = [
        "sy_dist",
        "pl_rade",
        "pl_bmasse",
        "pl_orbper",
        "pl_eqt",
        "st_teff",
        "disc_year"
    ]

    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(
                data[column],
                errors="coerce"
            )

    return data


def get_latest_dataset():
    files = list(DATA_DIR.glob("confirmed_planets_*.csv"))

    if not files:
        return None

    latest_file = max(files, key=lambda file: file.stat().st_mtime)

    return latest_file


dataset_file = get_latest_dataset()

if dataset_file is None:
    st.error(
        "No NASA dataset found. Please place your confirmed_planets CSV "
        "inside data/raw/."
    )
    st.stop()

df = load_data(
    str(dataset_file),
    dataset_file.stat().st_mtime
)

required_columns = [
    "pl_name",
    "hostname",
    "disc_year",
    "discoverymethod"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(f"Dataset is missing columns: {missing_columns}")
    st.stop()


# ============================================================
# HEADER
# ============================================================

st.markdown("""
<div class="hero">
    <div class="hero-title">🪐 Sky Sight - Exoplanet Explorer</div>
    <div class="hero-subtitle">
        Explore the universe through real NASA exoplanet data.
        Discover distant worlds, compare planetary systems,
        and investigate potential habitable candidates.
    </div>
</div>
""", unsafe_allow_html=True)

st.caption(
    f"Data source: NASA Exoplanet Archive | "
    f"Dataset: {dataset_file.name}"
)


# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.markdown("## 🌌 Custom Search & Filters")
st.sidebar.caption("Customize your universe exploration.")

search_query = st.sidebar.text_input(
    "🔍 Search planet or host star",
    placeholder="Example: Kepler-22 b"
)

methods = sorted(
    df["discoverymethod"].dropna().astype(str).unique()
)

selected_methods = st.sidebar.multiselect(
    "Discovery method",
    methods,
    default=methods
)

valid_years = df["disc_year"].dropna()

if not valid_years.empty:
    min_year = int(valid_years.min())
    max_year = int(valid_years.max())

    year_range = st.sidebar.slider(
        "Discovery year",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year)
    )
else:
    year_range = None


def get_numeric_range(data, column):
    values = data[column].dropna()

    if values.empty:
        return None

    low = float(values.min())
    high = float(values.max())

    if low == high:
        high = low + 1

    return low, high


radius_range = get_numeric_range(df, "pl_rade")
temperature_range = get_numeric_range(df, "pl_eqt")


if radius_range:
    selected_radius = st.sidebar.slider(
        "Planet radius (Earth radii)",
        min_value=radius_range[0],
        max_value=radius_range[1],
        value=radius_range,
        step=max((radius_range[1] - radius_range[0]) / 100, 0.01)
    )
else:
    selected_radius = None


if temperature_range:
    selected_temperature = st.sidebar.slider(
        "Equilibrium temperature (K)",
        min_value=temperature_range[0],
        max_value=temperature_range[1],
        value=temperature_range,
        step=max((temperature_range[1] - temperature_range[0]) / 100, 0.1)
    )
else:
    selected_temperature = None


# ============================================================
# APPLY FILTERS
# ============================================================

filtered_df = df.copy()

if search_query:
    search_mask = (
        filtered_df["pl_name"].astype(str).str.contains(
            search_query, case=False, na=False
        )
        |
        filtered_df["hostname"].astype(str).str.contains(
            search_query, case=False, na=False
        )
    )

    filtered_df = filtered_df[search_mask]


filtered_df = filtered_df[
    filtered_df["discoverymethod"].astype(str).isin(selected_methods)
]

if year_range:
    filtered_df = filtered_df[
        filtered_df["disc_year"].between(
            year_range[0],
            year_range[1]
        )
    ]

if selected_radius:
    filtered_df = filtered_df[
        filtered_df["pl_rade"].isna()
        |
        filtered_df["pl_rade"].between(
            selected_radius[0],
            selected_radius[1]
        )
    ]

if selected_temperature:
    filtered_df = filtered_df[
        filtered_df["pl_eqt"].isna()
        |
        filtered_df["pl_eqt"].between(
            selected_temperature[0],
            selected_temperature[1]
        )
    ]


# ============================================================
# METRIC CARDS
# ============================================================

st.markdown("### Search Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Confirmed Planets",
        f"{len(df):,}"
    )

with col2:
    st.metric(
        "Matching Results",
        f"{len(filtered_df):,}"
    )

with col3:
    st.metric(
        "Discovery Methods",
        f"{filtered_df['discoverymethod'].nunique():,}"
    )

with col4:
    years = filtered_df["disc_year"].dropna()

    year_display = (
        f"{int(years.min())}–{int(years.max())}"
        if not years.empty else "N/A"
    )

    st.metric(
        "Discovery Period",
        year_display
    )


st.divider()


# ============================================================
# MAIN TABS
# ============================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🌌 Overview",
    "🔭 Planet Explorer",
    "🌱 Habitability",
    "⚖️ Compare Worlds",
    "🪐 Planet Profile",
    "🌠 3D Interface"
])


# ============================================================
# TAB 1: OVERVIEW
# ============================================================

with tab1:

    st.markdown("### Cosmic Discovery Overview")

    if filtered_df.empty:
        st.warning("No planets match your current filters.")
    else:

        col1, col2 = st.columns(2)

        with col1:
            method_counts = (
                filtered_df["discoverymethod"]
                .value_counts()
                .reset_index()
            )

            method_counts.columns = [
                "Discovery Method",
                "Planets"
            ]

            fig = px.pie(
                method_counts,
                names="Discovery Method",
                values="Planets",
                hole=0.55,
                title="Planets by Discovery Method",
                color_discrete_sequence=px.colors.sequential.Plasma
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:
            year_counts = (
                filtered_df["disc_year"]
                .dropna()
                .astype(int)
                .value_counts()
                .sort_index()
                .reset_index()
            )

            year_counts.columns = ["Year", "Discoveries"]

            fig = px.bar(
                year_counts,
                x="Year",
                y="Discoveries",
                title="Exoplanet Discoveries Over Time",
                color="Discoveries",
                color_continuous_scale="Plasma"
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )

            st.plotly_chart(fig, use_container_width=True)

        col3, col4 = st.columns(2)

        with col3:
            radius_data = filtered_df.dropna(subset=["pl_rade"])

            fig = px.histogram(
                radius_data,
                x="pl_rade",
                nbins=40,
                title="Planet Radius Distribution",
                labels={"pl_rade": "Radius (Earth radii)"},
                color_discrete_sequence=["#6C63FF"]
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col4:
            scatter_data = filtered_df.dropna(
                subset=["pl_rade", "sy_dist"]
            )

            fig = px.scatter(
                scatter_data,
                x="sy_dist",
                y="pl_rade",
                hover_name="pl_name",
                color="pl_eqt",
                color_continuous_scale="Plasma",
                title="Planet Radius vs Distance",
                labels={
                    "sy_dist": "Distance (parsecs)",
                    "pl_rade": "Radius (Earth radii)",
                    "pl_eqt": "Temperature (K)"
                }
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )

            st.plotly_chart(fig, use_container_width=True)


# ============================================================
# TAB 2: PLANET EXPLORER
# ============================================================

with tab2:

    st.markdown("### Explore Confirmed Exoplanets")

    st.caption(
        "Browse the NASA dataset using your selected filters."
    )

    if filtered_df.empty:
        st.warning("No matching planets found.")
    else:

        display_columns = [
            column for column in [
                "pl_name",
                "hostname",
                "sy_dist",
                "pl_rade",
                "pl_bmasse",
                "pl_orbper",
                "pl_eqt",
                "disc_year",
                "discoverymethod"
            ]
            if column in filtered_df.columns
        ]

        st.dataframe(
            filtered_df[display_columns],
            use_container_width=True,
            hide_index=True
        )

        csv = filtered_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download filtered planets",
            data=csv,
            file_name="planet_finder_results.csv",
            mime="text/csv"
        )


# ============================================================
# TAB 3: HABITABILITY SCREENING
# ============================================================

with tab3:

    st.markdown("### Preliminary Habitability Screening")

    st.info(
        "This is a simple parameter-based screening tool. "
        "It does not establish habitability or detect life. "
        "Atmosphere, stellar activity, orbital conditions and "
        "many other factors are not included."
    )

    radius_min = st.number_input(
        "Minimum planet radius (Earth radii)",
        min_value=0.0,
        value=0.5,
        step=0.1
    )

    radius_max = st.number_input(
        "Maximum planet radius (Earth radii)",
        min_value=0.1,
        value=1.8,
        step=0.1
    )

    temp_min = st.number_input(
        "Minimum equilibrium temperature (K)",
        min_value=0.0,
        value=180.0,
        step=10.0
    )

    temp_max = st.number_input(
        "Maximum equilibrium temperature (K)",
        min_value=1.0,
        value=310.0,
        step=10.0
    )

    if radius_min >= radius_max or temp_min >= temp_max:
        st.error("Maximum values must be greater than minimum values.")

    else:

        candidates = filtered_df.dropna(
            subset=["pl_rade", "pl_eqt"]
        ).copy()

        candidates = candidates[
            candidates["pl_rade"].between(
                radius_min,
                radius_max
            )
            &
            candidates["pl_eqt"].between(
                temp_min,
                temp_max
            )
        ]

        st.metric(
            "Potential Screening Matches",
            len(candidates)
        )

        if not candidates.empty:

            # A heuristic ranking, NOT an ML prediction.
            radius_mid = (radius_min + radius_max) / 2
            temp_mid = (temp_min + temp_max) / 2

            radius_scale = max((radius_max - radius_min) / 2, 0.01)
            temp_scale = max((temp_max - temp_min) / 2, 0.01)

            radius_score = (
                1 - (
                    (candidates["pl_rade"] - radius_mid)
                    .abs() / radius_scale
                )
            ).clip(0, 1)

            temp_score = (
                1 - (
                    (candidates["pl_eqt"] - temp_mid)
                    .abs() / temp_scale
                )
            ).clip(0, 1)

            candidates["Screening Score"] = (
                (radius_score + temp_score) / 2 * 100
            ).round(1)

            candidates = candidates.sort_values(
                "Screening Score",
                ascending=False
            )

            st.dataframe(
                candidates[[
                    "pl_name",
                    "hostname",
                    "pl_rade",
                    "pl_eqt",
                    "Screening Score"
                ]],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.warning(
                "No planets match these screening parameters."
            )


# ============================================================
# TAB 4: COMPARE WORLDS
# ============================================================

with tab4:

    st.markdown("### Compare Exoplanets")

    available_planets = filtered_df["pl_name"].dropna().unique().tolist()

    selected_planets = st.multiselect(
        "Select up to 5 planets",
        available_planets,
        max_selections=5,
        placeholder="Search and select planets..."
    )

    if len(selected_planets) >= 2:

        comparison = filtered_df[
            filtered_df["pl_name"].isin(selected_planets)
        ].copy()

        comparison_columns = [
            column for column in [
                "pl_name",
                "hostname",
                "pl_rade",
                "pl_bmasse",
                "pl_orbper",
                "pl_eqt",
                "sy_dist"
            ]
            if column in comparison.columns
        ]

        st.dataframe(
            comparison[comparison_columns],
            use_container_width=True,
            hide_index=True
        )

        numeric_metrics = [
            column for column in [
                "pl_rade",
                "pl_bmasse",
                "pl_orbper",
                "pl_eqt"
            ]
            if column in comparison.columns
        ]

        metric_labels = {
            "pl_rade": "Radius (Earth radii)",
            "pl_bmasse": "Mass (Earth masses)",
            "pl_orbper": "Orbital Period (days)",
            "pl_eqt": "Equilibrium Temperature (K)"
        }

        selected_metric = st.selectbox(
            "Choose comparison parameter",
            numeric_metrics,
            format_func=lambda x: metric_labels.get(x, x)
        )

        chart_data = comparison.dropna(
            subset=[selected_metric]
        )

        if not chart_data.empty:

            fig = px.bar(
                chart_data,
                x="pl_name",
                y=selected_metric,
                color="pl_name",
                title=f"Planet Comparison: {metric_labels[selected_metric]}",
                labels={
                    selected_metric: metric_labels[selected_metric],
                    "pl_name": "Planet"
                },
                color_discrete_sequence=px.colors.sequential.Plasma
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False
            )

            st.plotly_chart(fig, use_container_width=True)

    elif len(selected_planets) == 1:
        st.info("Select at least one more planet to compare.")

    else:
        st.info("Select planets from the list above.")


# ============================================================
# TAB 5: PLANET PROFILE
# ============================================================

with tab5:

    st.markdown("### Individual Planet Profile")

    profile_planets = filtered_df["pl_name"].dropna().unique().tolist()

    if not profile_planets:
        st.warning("No planets available for the current filters.")

    else:

        selected_profile = st.selectbox(
            "Select a planet",
            profile_planets
        )

        planet = filtered_df[
            filtered_df["pl_name"] == selected_profile
        ].iloc[0]

        st.markdown(f"## 🪐 {planet['pl_name']}")

        col1, col2, col3 = st.columns(3)

        with col1:
            value = planet.get("pl_rade")
            st.metric(
                "Planet Radius",
                f"{value:.2f} Earth radii"
                if pd.notna(value) else "Unknown"
            )

        with col2:
            value = planet.get("pl_bmasse")
            st.metric(
                "Planet Mass",
                f"{value:.2f} Earth masses"
                if pd.notna(value) else "Unknown"
            )

        with col3:
            value = planet.get("pl_orbper")
            st.metric(
                "Orbital Period",
                f"{value:.2f} days"
                if pd.notna(value) else "Unknown"
            )

        st.divider()

        col4, col5, col6 = st.columns(3)

        with col4:
            value = planet.get("pl_eqt")
            st.metric(
                "Equilibrium Temperature",
                f"{value:.1f} K"
                if pd.notna(value) else "Unknown"
            )

        with col5:
            value = planet.get("sy_dist")
            st.metric(
                "Distance from Earth",
                f"{value:.2f} pc"
                if pd.notna(value) else "Unknown"
            )

        with col6:
            value = planet.get("disc_year")
            st.metric(
                "Discovery Year",
                str(int(value))
                if pd.notna(value) else "Unknown"
            )

        st.markdown("### Host Star Information")

        st.markdown(
            f"""
            <div class="info-card">
                <b>Host Star:</b> {planet['hostname']}<br><br>
                <b>Discovery Method:</b> {planet['discoverymethod']}<br><br>
                <b>Discovery Year:</b> {planet['disc_year']}
            </div>
            """,
            unsafe_allow_html=True
        )

        if "st_teff" in planet.index:
            star_temp = planet["st_teff"]

            st.metric(
                "Host Star Effective Temperature",
                f"{star_temp:.1f} K"
                if pd.notna(star_temp) else "Unknown"
            )


# ============================================================
# TAB 6: 3D UNIVERSE
# ============================================================

with tab6:

    st.markdown("### 🌠 Interactive 3D Universe")

    st.caption(
        "Explore planetary systems discovered by NASA. "
        "Select a host star and watch its planets orbit."
    )

    render_3d_universe(df)
    
    
# ============================================================
# TAB 7: DISCOVERY METHODS EDUCATION
# ============================================================

st.divider()

st.markdown("## 🔬 How Are Exoplanets Discovered?")

st.markdown("""
<div class="hero">
    <div class="hero-title" style="font-size:25px;">
        HOW DO WE FIND WORLDS BEYOND OUR SOLAR SYSTEM?
    </div>
    <div class="hero-subtitle">
        Scientists use different techniques to detect planets
        orbiting stars far beyond our own Solar System.
        Explore the methods astronomers use to discover these distant worlds.
    </div>
</div>
""", unsafe_allow_html=True)

discovery_methods = {
    "Transit": {
        "emoji": "🌑",
        "title": "Transit Method",
        "description": """
        When a planet passes in front of its host star, it blocks
        a tiny fraction of the star's light.

        Telescopes detect this small, repeated dip in brightness.
        By measuring how much light disappears and how often it happens,
        scientists can estimate the planet's size and orbital period.
        """,
        "analogy": "Imagine a tiny object passing in front of a bright flashlight.",
        "fact": "One of the most successful methods for discovering exoplanets."
    },

    "Radial Velocity": {
        "emoji": "🌟",
        "title": "Radial Velocity Method",
        "description": """
        A planet's gravity causes its host star to move slightly.
        The star appears to wobble as the planet orbits it.

        Scientists detect this motion by observing tiny changes
        in the wavelengths of the star's light, known as the Doppler effect.
        """,
        "analogy": "Imagine a person and a child holding hands while spinning around each other.",
        "fact": "This method can help scientists estimate a planet's minimum mass."
    },

    "Microlensing": {
        "emoji": "🔭",
        "title": "Gravitational Microlensing",
        "description": """
        Gravity bends light. When a foreground star passes in front
        of a distant background star, it can magnify the background light.

        If the foreground star has a planet, the planet can create
        an additional distortion in the light curve.
        """,
        "analogy": "Think of gravity acting like a magnifying glass in space.",
        "fact": "Can help detect planets extremely far from Earth."
    },

    "Imaging": {
        "emoji": "📸",
        "title": "Direct Imaging",
        "description": """
        Instead of indirectly detecting a planet, astronomers attempt
        to capture light coming directly from the planet itself.

        This is extremely difficult because stars are much brighter
        than the planets orbiting them. Special instruments help
        block the star's glare.
        """,
        "analogy": "Like trying to photograph a firefly next to a powerful spotlight.",
        "fact": "Particularly useful for studying young, hot planets far from their stars."
    },

    "Transit Timing Variations": {
        "emoji": "⏱️",
        "title": "Transit Timing Variations (TTV)",
        "description": """
        Planets in the same system can gravitationally influence
        one another.

        These interactions can cause a planet to transit slightly
        earlier or later than expected. Measuring these timing
        differences can reveal the presence of other planets.
        """,
        "analogy": "Imagine runners whose timings change because they influence each other's movement.",
        "fact": "Can reveal additional planets in systems where they are not directly observed."
    },

    "Eclipse Timing Variations": {
        "emoji": "🌘",
        "title": "Eclipse Timing Variations",
        "description": """
        Some stars exist in binary systems, where two stars orbit
        around each other and periodically eclipse one another.

        A planet can gravitationally disturb their motion,
        changing the predicted timing of these eclipses.
        """,
        "analogy": "Like noticing that a regularly scheduled event keeps happening slightly earlier or later.",
        "fact": "Useful for investigating planets around eclipsing binary star systems."
    },

    "Orbital Brightness Modulation": {
        "emoji": "💫",
        "title": "Orbital Brightness Modulation",
        "description": """
        A planet can cause small brightness changes as it orbits
        its host star.

        These variations may be caused by reflected starlight,
        thermal emission, or gravitational effects on the star.
        """,
        "analogy": "Like watching a rotating object become brighter or dimmer from different viewing angles.",
        "fact": "Can reveal information about the planet and its orbit."
    },

    "Astrometry": {
        "emoji": "📐",
        "title": "Astrometry",
        "description": """
        A planet's gravity makes its host star move around the
        system's center of mass.

        Astrometry detects tiny changes in the star's position
        against distant background stars.
        """,
        "analogy": "Like tracking a tiny wobble in the position of a distant light.",
        "fact": "Can help determine a planet's orbit and true mass."
    },

    "Pulsar Timing": {
        "emoji": "📡",
        "title": "Pulsar Timing",
        "description": """
        Pulsars are rapidly rotating neutron stars that emit
        extremely regular pulses of radiation.

        A planet orbiting a pulsar can change the arrival times
        of these pulses. Scientists measure these tiny differences
        to detect planets.
        """,
        "analogy": "Imagine a very precise cosmic clock whose ticks arrive slightly earlier or later.",
        "fact": "Some of the first confirmed exoplanets were discovered using this technique."
    },

    "Pulsation Timing Variations": {
        "emoji": "〰️",
        "title": "Pulsation Timing Variations",
        "description": """
        Some stars naturally pulsate, producing regular changes
        in their brightness.

        A planet can influence the timing of these pulsations
        through the movement of the star around the system's
        center of mass.
        """,
        "analogy": "Like detecting a tiny timing shift in a regularly repeating heartbeat.",
        "fact": "A specialized technique used for certain pulsating stars."
    },

    "Disk Kinematics": {
        "emoji": "🌀",
        "title": "Disk Kinematics",
        "description": """
        Young stars are often surrounded by disks of gas and dust.

        A forming planet can disturb the movement of material
        within the disk. Astronomers study these motion patterns
        to identify possible planets.
        """,
        "analogy": "Like noticing ripples and gaps created by an object moving through water.",
        "fact": "Can provide clues about planets that are still forming."
    }
}

# Actual discovery methods in the selected NASA dataset
observed_methods = (
    df["discoverymethod"]
    .dropna()
    .astype(str)
    .value_counts()
)

st.markdown("### Explore the discovery techniques")

for method, info in discovery_methods.items():

    count = int(observed_methods.get(method, 0))

    with st.expander(
        f"{info['emoji']}  {info['title']}  —  {count:,} planets in this dataset"
    ):

        st.markdown(f"### {info['title']}")

        st.write(info["description"])

        st.markdown("**Simple analogy**")
        st.info(info["analogy"])

        st.markdown("**Why it matters**")
        st.success(info["fact"])

st.markdown("### Discovery method distribution")

method_chart = (
    observed_methods
    .rename_axis("Discovery Method")
    .reset_index(name="Confirmed Planets")
)

fig = px.bar(
    method_chart,
    x="Confirmed Planets",
    y="Discovery Method",
    orientation="h",
    color="Confirmed Planets",
    color_continuous_scale="Plasma",
    title="How NASA's confirmed planets were discovered"
)

fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(fig, use_container_width=True)

st.caption(
    "Counts represent the discovery methods recorded in the "
    "currently loaded NASA dataset. Methods may overlap in "
    "scientific follow-up, but each catalogued planet has a "
    "recorded discovery method."
)



# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown("""
<div style="text-align:center; padding:20px; color:#8297BD;">
    <div style="font-family:Orbitron; font-size:17px; color:#67B7FF;">
        Sky Sight | NASA Exoplanet Explorer
    </div>
    <p>Powered by NASA Exoplanet Archive</p>
    <p class="small-note">
        An educational exoplanet exploration project.
        Planetary visualizations are illustrative and not to scale.
    </p>
</div>
""", unsafe_allow_html=True)

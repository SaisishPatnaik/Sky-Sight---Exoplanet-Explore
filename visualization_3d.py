
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def render_3d_universe(df):
    st.subheader("Explore a planetary system")
    st.caption(
        "Interactive 3D orbital model. Orbit spacing is illustrative, "
        "not a measurement of actual astronomical distance."
    )

    required = {"hostname", "pl_name", "pl_orbper", "pl_rade", "pl_eqt"}
    missing = required - set(df.columns)

    if missing:
        st.error(f"Missing required dataset columns: {', '.join(sorted(missing))}")
        return

    systems = (
        df.groupby("hostname")
        .size()
        .sort_values(ascending=False)
    )

    hosts = systems.index.astype(str).tolist()

    selected_host = st.selectbox(
        "Select a host star",
        hosts,
        format_func=lambda host: f"{host} ({systems.loc[host]} planets)"
    )

    planets = df[df["hostname"].astype(str) == selected_host].copy()
    planets = planets.dropna(subset=["pl_orbper"])
    planets = planets[planets["pl_orbper"] > 0]
    planets = planets.sort_values("pl_orbper")

    if planets.empty:
        st.warning("No valid orbital-period data is available for this system.")
        return

    max_days = min(
        3650,
        max(30, int(planets["pl_orbper"].max() * 2))
    )

    elapsed_days = st.slider(
        "Advance time (days)",
        min_value=0,
        max_value=max_days,
        value=0,
        step=max(1, max_days // 500)
    )

    fig = go.Figure()

    # Central host star
    fig.add_trace(go.Scatter3d(
        x=[0], y=[0], z=[0],
        mode="markers",
        name=selected_host,
        marker=dict(size=13, color="#FFD166", symbol="circle"),
        hovertemplate=f"<b>{selected_host}</b><br>Host star<extra></extra>"
    ))

    max_period = float(planets["pl_orbper"].max())

    for index, (_, planet) in enumerate(planets.iterrows()):
        period = float(planet["pl_orbper"])

        # Logarithmic spacing keeps systems with very different periods visible.
        orbit_radius = 2 + 8 * (
            np.log1p(period) / np.log1p(max_period)
        )

        angles = np.linspace(0, 2 * np.pi, 180)
        orbit_x = orbit_radius * np.cos(angles)
        orbit_y = orbit_radius * np.sin(angles)
        orbit_z = np.zeros_like(angles)

        fig.add_trace(go.Scatter3d(
            x=orbit_x,
            y=orbit_y,
            z=orbit_z,
            mode="lines",
            line=dict(color="rgba(100,150,220,0.35)", width=2),
            name=f"{planet['pl_name']} orbit",
            hoverinfo="skip",
            showlegend=False
        ))

        # Orbital phase advances according to the planet's period.
        phase = 2 * np.pi * (elapsed_days / period) + index * 0.7

        x = orbit_radius * np.cos(phase)
        y = orbit_radius * np.sin(phase)
        z = 0.0

        radius = planet["pl_rade"]
        temperature = planet["pl_eqt"]

        marker_size = (
            7 if pd.isna(radius)
            else float(np.clip(5 + np.sqrt(radius) * 3, 6, 22))
        )

        color_value = (
            float(temperature)
            if pd.notna(temperature)
            else 0
        )

        fig.add_trace(go.Scatter3d(
            x=[x], y=[y], z=[z],
            mode="markers",
            name=str(planet["pl_name"]),
            marker=dict(
                size=marker_size,
                color=[color_value],
                colorscale="Plasma",
                cmin=0,
                cmax=2000,
                showscale=(index == 0),
                colorbar=dict(title="Temp (K)") if index == 0 else None,
                line=dict(color="white", width=0.5)
            ),
            customdata=[[
                planet["pl_name"],
                period,
                radius if pd.notna(radius) else "Unknown",
                temperature if pd.notna(temperature) else "Unknown"
            ]],
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Orbital period: %{customdata[1]:.3f} days<br>"
                "Radius: %{customdata[2]} Earth radii<br>"
                "Equilibrium temperature: %{customdata[3]} K"
                "<extra></extra>"
            )
        ))

    fig.update_layout(
        height=650,
        template="plotly_dark",
        paper_bgcolor="#080D1B",
        plot_bgcolor="#080D1B",
        title=f"3D Orbital System — {selected_host}",
        scene=dict(
            bgcolor="#080D1B",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(visible=False),
            aspectmode="cube",
            camera=dict(eye=dict(x=1.6, y=1.6, z=1.1))
        ),
        margin=dict(l=0, r=0, t=55, b=0),
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Planets in this system")

    display = planets[[
        "pl_name", "pl_orbper", "pl_rade", "pl_eqt"
    ]].rename(columns={
        "pl_name": "Planet",
        "pl_orbper": "Orbital period (days)",
        "pl_rade": "Radius (Earth radii)",
        "pl_eqt": "Temperature (K)"
    })

    st.dataframe(display, use_container_width=True, hide_index=True)

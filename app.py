"""
Launch Calculator - Streamlit Web Version
Interactive 3D orbital mechanics visualization tool for analyzing launch trajectories 
and calculating delta-V requirements for orbital insertions.
"""

import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd
from orbital_mechanics import OrbitalMechanics
from earth_model import EarthModel


# Page config
st.set_page_config(
    page_title="Launch Calculator",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
    <style>
    .main-title {
        text-align: center;
        color: #1f77b4;
    }
    .metric-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'earth_model' not in st.session_state:
    st.session_state.earth_model = EarthModel()
if 'orbital_mechanics' not in st.session_state:
    st.session_state.orbital_mechanics = OrbitalMechanics()


# ============ HELPER FUNCTIONS (Define before use) ============
@st.cache_data
def create_orbit_visualization(lat, lon, alt, target_alt_m, inclination):
    """Create 3D visualization of Earth and orbit using Plotly."""
    
    # Earth surface
    u = np.linspace(0, 2 * np.pi, 50)
    v = np.linspace(0, np.pi, 25)
    
    earth_radius = EarthModel.EARTH_RADIUS
    x_earth = earth_radius * np.outer(np.cos(u), np.sin(v))
    y_earth = earth_radius * np.outer(np.sin(u), np.sin(v))
    z_earth = earth_radius * np.outer(np.ones(np.size(u)), np.cos(v))
    
    fig = go.Figure()
    
    # Add Earth surface
    fig.add_surface(
        x=x_earth, y=y_earth, z=z_earth,
        colorscale='Blues',
        showscale=False,
        opacity=0.7,
        name='Earth'
    )
    
    # Add target orbit
    orbit_radius = earth_radius + target_alt_m
    inclination_rad = np.radians(inclination)
    
    true_anomalies = np.linspace(0, 2*np.pi, 360)
    orbit_points = []
    
    for nu in true_anomalies:
        x_orb = orbit_radius * np.cos(nu)
        y_orb = orbit_radius * np.sin(nu) * np.cos(inclination_rad)
        z_orb = orbit_radius * np.sin(nu) * np.sin(inclination_rad)
        orbit_points.append([x_orb, y_orb, z_orb])
    
    orbit_points = np.array(orbit_points)
    
    fig.add_scatter3d(
        x=orbit_points[:, 0],
        y=orbit_points[:, 1],
        z=orbit_points[:, 2],
        mode='lines',
        name='Target Orbit',
        line=dict(color='yellow', width=3)
    )
    
    # Add launch site marker
    x_site, y_site, z_site = EarthModel.lat_lon_to_cartesian(lat, lon, alt)
    
    # Offset marker outward
    r_site = np.sqrt(x_site**2 + y_site**2 + z_site**2)
    marker_offset = earth_radius * 0.15
    
    x_marker = x_site * (1 + marker_offset / r_site)
    y_marker = y_site * (1 + marker_offset / r_site)
    z_marker = z_site * (1 + marker_offset / r_site)
    
    fig.add_scatter3d(
        x=[x_marker],
        y=[y_marker],
        z=[z_marker],
        mode='markers',
        name='Launch Site',
        marker=dict(size=8, color='red')
    )
    
    # Update layout
    fig.update_layout(
        title='Earth with Target Orbit',
        scene=dict(
            xaxis_title='X (m)',
            yaxis_title='Y (m)',
            zaxis_title='Z (m)',
            aspectmode='data',
            camera=dict(
                eye=dict(x=1.5, y=1.5, z=1.5)
            )
        ),
        height=600,
        showlegend=True
    )
    
    return fig


# Main title
st.markdown("# 🚀 Launch Calculator - Orbital Mechanics")
st.markdown("Calculate delta-V requirements and visualize orbits around Earth")

# Create two-column layout
col1, col2 = st.columns([1, 2], gap="medium")

# ============ LEFT COLUMN: CONTROLS ============
with col1:
    st.subheader("⚙️ Launch Parameters")
    
    # Tabs for organization
    tab1, tab2, tab3 = st.tabs(["Launch Site", "Orbit", "Transfer"])
    
    with tab1:
        st.markdown("### Launch Site")
        
        # Predefined sites dropdown
        predefined_sites = st.session_state.earth_model.get_predefined_sites()
        site_names = ["Custom"] + list(predefined_sites.keys())
        selected_site = st.selectbox("Select Launch Site", site_names)
        
        if selected_site != "Custom":
            site_data = predefined_sites[selected_site]
            latitude = site_data['latitude']
            longitude = site_data['longitude']
            altitude = site_data['altitude']
        else:
            # Custom coordinates
            latitude = st.number_input(
                "Latitude (°)",
                min_value=-90.0,
                max_value=90.0,
                value=28.5721,
                step=0.1,
                help="Latitude of launch site (-90 to 90)"
            )
            longitude = st.number_input(
                "Longitude (°)",
                min_value=-180.0,
                max_value=180.0,
                value=-80.6465,
                step=0.1,
                help="Longitude of launch site (-180 to 180)"
            )
            altitude = st.number_input(
                "Altitude (m)",
                min_value=0.0,
                max_value=10000.0,
                value=0.0,
                step=1.0,
                help="Launch site altitude above sea level"
            )
        
        st.session_state.earth_model.set_launch_site(latitude, longitude, altitude)
        
        # Launch azimuth
        azimuth = st.slider(
            "Launch Azimuth (°)",
            min_value=0,
            max_value=360,
            value=90,
            step=1,
            help="0° = North, 90° = East (maximizes delta-V benefit), 180° = South, 270° = West"
        )
        
        # Display site info
        st.info(
            f"📍 **Launch Site**\n"
            f"Latitude: {latitude:.4f}°\n"
            f"Longitude: {longitude:.4f}°\n"
            f"Altitude: {altitude:.1f} m"
        )
    
    with tab2:
        st.markdown("### Target Orbit")
        
        # Target altitude
        target_altitude_km = st.slider(
            "Target Altitude (km)",
            min_value=100,
            max_value=40000,
            value=400,
            step=10,
            help="Altitude of target circular orbit"
        )
        
        # Target inclination
        target_inclination = st.slider(
            "Target Inclination (°)",
            min_value=0.0,
            max_value=180.0,
            value=51.6,
            step=0.1,
            help="Orbital inclination (ISS = 51.6°, GEO = 0°)"
        )
        
        # Display orbital parameters
        target_altitude_m = target_altitude_km * 1000
        radius = OrbitalMechanics.altitude_to_radius(target_altitude_m)
        period_seconds = OrbitalMechanics.orbital_period(radius)
        v_orbit = OrbitalMechanics.circular_orbit_velocity(target_altitude_m)
        
        st.info(
            f"🛰️ **Target Orbit**\n"
            f"Semi-Major Axis: {radius/1e6:.3f}M km\n"
            f"Orbital Velocity: {v_orbit/1000:.2f} km/s\n"
            f"Period: {period_seconds/60:.2f} minutes"
        )
    
    with tab3:
        st.markdown("### Hohmann Transfer")
        
        transfer_from_km = st.number_input(
            "Transfer From Altitude (km)",
            min_value=100,
            max_value=40000,
            value=200,
            step=10
        )
        
        transfer_to_km = st.number_input(
            "Transfer To Altitude (km)",
            min_value=100,
            max_value=40000,
            value=400,
            step=10
        )
        
        if transfer_from_km != transfer_to_km:
            r1 = OrbitalMechanics.altitude_to_radius(transfer_from_km * 1000)
            r2 = OrbitalMechanics.altitude_to_radius(transfer_to_km * 1000)
            dv1, dv2, total_dv = OrbitalMechanics.hohmann_transfer_delta_v(r1, r2)
            
            st.success(
                f"**Hohmann Transfer Analysis**\n"
                f"ΔV₁ (Periapsis Burn): {abs(dv1)/1000:.2f} km/s\n"
                f"ΔV₂ (Apoapsis Burn): {abs(dv2)/1000:.2f} km/s\n"
                f"Total ΔV: {total_dv/1000:.2f} km/s"
            )

# ============ RIGHT COLUMN: VISUALIZATIONS & RESULTS ============
with col2:
    # Calculate delta-V
    dv_results = st.session_state.orbital_mechanics.required_delta_v_to_orbit(
        target_altitude_m,
        target_inclination,
        latitude,
        altitude,
        azimuth
    )
    
    # Results summary
    st.subheader("📊 Delta-V Analysis")
    
    # Key metrics
    metric_col1, metric_col2, metric_col3 = st.columns(3)
    
    with metric_col1:
        st.metric(
            "Total ΔV",
            f"{dv_results['total_delta_v']/1000:.2f} km/s",
            help="Total delta-V required for orbital insertion"
        )
    
    with metric_col2:
        st.metric(
            "Orbit Velocity",
            f"{dv_results['orbital_velocity']/1000:.2f} km/s",
            help="Velocity required at target altitude for circular orbit"
        )
    
    with metric_col3:
        st.metric(
            "Gravity Losses",
            f"{dv_results['gravity_losses']/1000:.2f} km/s",
            help="Energy lost fighting Earth's gravity"
        )
    
    # Detailed breakdown
    st.markdown("### Delta-V Breakdown")
    
    breakdown_data = {
        'Component': [
            'Orbital Velocity',
            'Inclination Change',
            'Gravity Losses',
            'Rotation Benefit'
        ],
        'ΔV (km/s)': [
            dv_results['orbital_velocity'] / 1000,
            dv_results['inclination_penalty'] / 1000,
            dv_results['gravity_losses'] / 1000,
            -dv_results['rotation_benefit'] / 1000
        ]
    }
    
    df_breakdown = pd.DataFrame(breakdown_data)
    st.dataframe(df_breakdown, use_container_width=True, hide_index=True)
    
    # Create 3D visualization
    st.markdown("### 3D Orbit Visualization")
    
    fig = create_orbit_visualization(
        latitude, longitude, altitude,
        target_altitude_m, target_inclination
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Additional info
    st.markdown("### ℹ️ Notes")
    
    note_text = f"""
    - **Actual Inclination**: {dv_results['actual_inclination']:.1f}° 
      (minimum possible from launch site at {latitude:.1f}°N)
    - **Earth Rotation Benefit**: {dv_results['rotation_benefit']/1000:.2f} km/s 
      (maximized with eastward launches at the equator)
    - **Atmospheric Drag**: Not included (typically 1-2 km/s)
    - **This calculation**: Assumes simplified delta-V model
    """
    
    st.info(note_text)


# ============ SIDEBAR ============
with st.sidebar:
    st.markdown("## 📚 About")
    st.markdown("""
    **Launch Calculator** is an interactive tool for orbital mechanics analysis.
    
    ### Features:
    - 📍 Launch site selection with coordinates
    - 🛰️ Orbital parameter configuration
    - 📊 Real-time delta-V calculations
    - 📈 3D orbit visualization
    - 🔄 Hohmann transfer analysis
    
    ### Key Physics:
    - Earth rotation effects
    - Latitude-based inclination constraints
    - Gravity losses
    - Orbital mechanics (Kepler's laws)
    
    ### Resources:
    - [GitHub Repository](https://github.com)
    - [Orbital Mechanics Basics](https://en.wikipedia.org/wiki/Orbital_mechanics)
    """)
    
    st.divider()
    
    st.markdown("## ⚡ Quick Facts")
    st.info(f"""
    **ISS Orbit (from KSC)**
    - Altitude: 400 km
    - Inclination: 51.6°
    - ΔV Required: ~9.3 km/s
    """)
    
    st.markdown("## 🔧 Settings")
    show_advanced = st.checkbox("Show Advanced Options", value=False)
    
    if show_advanced:
        st.markdown("### Advanced Physics")
        atmospheric_drag = st.slider(
            "Atmospheric Drag (km/s)",
            0.0, 2.0, 1.2,
            help="Energy lost to atmospheric drag during ascent"
        )
        st.info(f"Total ΔV with Drag: {(dv_results['total_delta_v']/1000 + atmospheric_drag):.2f} km/s")

"""
SplatTax AI (APCRDA Edition) - Unified 3D Geospatial Revenue & Property Intelligence Platform
Cleaned up warnings; Times New Roman Italic typography for Directional Legal Boundaries.
"""

import json
import math
import re
from pathlib import Path

import streamlit as st
import geopandas as gpd
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import folium
from folium import plugins as folium_plugins

ROOT_DIR = Path(__file__).resolve().parent
ICON_CONFIG_FILE = ROOT_DIR / "app_icon.json"

DEFAULT_APP_CONFIG = {
    "app_name": "SplatTax AI",
    "page_title": "SplatTax AI | APCRDA 3D Geospatial Revenue Platform",
    "subtitle": "APCRDA Unit-18 (Nelapadu), Amaravati",
    "main_icon": {
        "name": "penguin",
        "emoji": "🐧",
        "svg": "",
    },
    "directions_theme": {
        "background_css": "linear-gradient(135deg, #3B0764 0%, #581C87 100%)",
        "solid_background": "#4C1D95",
        "border_accent": "#C084FC",
        "border_outer": "#7E22CE",
        "title_color": "#E9D5FF",
        "text_color": "#FFFFFF",
        "badge_background": "rgba(76, 29, 149, 0.92)",
        "badge_border": "#C084FC",
    },
}


def load_app_config() -> dict:
    """Load main penguin icon and directions theme settings from app_icon.json."""
    if ICON_CONFIG_FILE.exists():
        try:
            with open(ICON_CONFIG_FILE, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            return {
                **DEFAULT_APP_CONFIG,
                **cfg,
                "main_icon": {**DEFAULT_APP_CONFIG["main_icon"], **cfg.get("main_icon", {})},
                "directions_theme": {**DEFAULT_APP_CONFIG["directions_theme"], **cfg.get("directions_theme", {})},
            }
        except Exception:
            pass
    return DEFAULT_APP_CONFIG


def strip_direction_prefix(value: str) -> str:
    """Remove redundant cardinal direction prefixes already stored in GeoJSON fields."""
    return re.sub(
        r"^(North|South|East|West)(\s+Direction)?\s*(\[[NSEW]\s*\d+°\])?\s*:\s*",
        "",
        str(value),
        flags=re.IGNORECASE,
    )


APP_CONFIG = load_app_config()
MAIN_ICON_EMOJI = APP_CONFIG["main_icon"]["emoji"]
MAIN_ICON_SVG = APP_CONFIG["main_icon"].get("svg", "")
DIR_THEME = APP_CONFIG["directions_theme"]

st.set_page_config(
    page_title=f"{MAIN_ICON_EMOJI} {APP_CONFIG['page_title']}",
    page_icon=MAIN_ICON_EMOJI,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling with Times New Roman Italic and Purple Theme for Legal Boundaries
st.markdown(f"""
<style>
    .main-title {{ font-size: 26px; font-weight: 800; color: #60A5FA; margin-bottom: 2px; }}
    .sub-title {{ font-size: 13px; color: #94A3B8; margin-bottom: 16px; }}
    .kpi-card {{ background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 12px; text-align: center; }}
    .kpi-val {{ font-size: 24px; font-weight: bold; color: #0F172A; }}
    .kpi-lbl {{ font-size: 11px; color: #64748B; text-transform: uppercase; font-weight: 600; }}
    
    /* Bold, High-Contrast Multi-Color Typography for Boundary & Direction Cards */
    .boundary-box {{
        font-family: "Times New Roman", Times, serif;
        font-style: normal;
        font-weight: 600;
        font-size: 15px;
        line-height: 1.75;
        color: {DIR_THEME['text_color']};
        background: {DIR_THEME['background_css']};
        border: 1px solid {DIR_THEME['border_outer']};
        border-left: 5px solid {DIR_THEME['border_accent']};
        border-radius: 8px;
        padding: 14px 18px;
        margin-top: 10px;
        margin-bottom: 12px;
        box-shadow: 0 3px 10px rgba(2, 132, 199, 0.15);
    }}
    .boundary-box b {{
        font-weight: 800;
    }}
    .dir-n {{ color: {DIR_THEME.get('north_color', '#0369A1')}; }}
    .dir-s {{ color: {DIR_THEME.get('south_color', '#BE123C')}; }}
    .dir-e {{ color: {DIR_THEME.get('east_color', '#047857')}; }}
    .dir-w {{ color: {DIR_THEME.get('west_color', '#B45309')}; }}
    .direction-title {{
        font-family: "Times New Roman", Times, serif;
        font-style: normal;
        font-weight: 800;
        color: {DIR_THEME['title_color']};
        text-decoration: underline;
    }}
</style>
""", unsafe_allow_html=True)

DATA_DIR = ROOT_DIR / "data" / "extracted_features"
MASTER_FILE = DATA_DIR / "apcrda_tax_assessment_master.geojson"
BLDS_FILE = DATA_DIR / "real_building_footprints.geojson"
FORECAST_FILE = DATA_DIR / "revenue_forecast_2026_2030.csv"

EPSG_WGS84 = "EPSG:4326"
EPSG_UTM44N = "EPSG:32644"


@st.cache_data(ttl=3600)
def load_all_data():
    if not MASTER_FILE.exists():
        from splattax_ai.official_cadastre_and_hadulu import build_unified_splattax_dataset
        build_unified_splattax_dataset()

    parcels_gdf = gpd.read_file(MASTER_FILE)

    # Ensure all required columns exist with safe defaults
    defaults = {
        "vertical_violation_flag": False,
        "region_node": "Nelapadu (LPS Unit-18)",
        "mandal": "Thullur Mandal",
        "unauthorized_builtup_sqft": 0.0,
        "penalty_surcharge_inr": 0.0,
        "total_tax_demand_inr": 0.0,
        "base_tax_inr": 0.0,
        "compliance_tier": "GREEN_COMPLIANT",
        "north_boundary": "N/A",
        "south_boundary": "N/A",
        "east_boundary": "N/A",
        "west_boundary": "N/A",
        "fencing_status": "N/A",
    }
    for col, default in defaults.items():
        if col not in parcels_gdf.columns:
            parcels_gdf[col] = default

    # Compute UTM metrics and centroids once inside cache instead of every rerun
    parcels_utm = parcels_gdf.to_crs(EPSG_UTM44N)
    parcels_gdf["computed_sqyds"] = (parcels_utm.geometry.area * 1.19599).round(1)
    parcels_gdf["perimeter_ft"] = (parcels_utm.geometry.length * 3.28084).round(1)
    centroids_wgs84 = parcels_utm.geometry.centroid.to_crs(EPSG_WGS84)
    parcels_gdf["centroid_lat"] = centroids_wgs84.y
    parcels_gdf["centroid_lon"] = centroids_wgs84.x

    # Precompute edge midpoints and lengths in feet for fast map rendering
    edge_labels_map = {}
    for idx, row in parcels_gdf.iterrows():
        geom = row["geometry"]
        utm_geom = parcels_utm.loc[idx, "geometry"]
        if geom.geom_type == "Polygon":
            coords = list(geom.exterior.coords)
            utm_c = list(utm_geom.exterior.coords)
            edges = []
            for e_i in range(len(coords) - 1):
                mid_x = (coords[e_i][0] + coords[e_i + 1][0]) / 2.0
                mid_y = (coords[e_i][1] + coords[e_i + 1][1]) / 2.0
                edge_ft = math.dist(utm_c[e_i], utm_c[e_i + 1]) * 3.28084
                edges.append((mid_y, mid_x, round(edge_ft, 1)))
            edge_labels_map[row["parcel_id"]] = edges

    blds_gdf = gpd.read_file(BLDS_FILE) if BLDS_FILE.exists() else None
    forecast_df = pd.read_csv(FORECAST_FILE) if FORECAST_FILE.exists() else None
    return parcels_gdf, blds_gdf, forecast_df, edge_labels_map


parcels_gdf, blds_gdf, forecast_df, EDGE_LABELS_MAP = load_all_data()

# Initialize map maximize/minimize state
if "map_maximized" not in st.session_state:
    st.session_state.map_maximized = False

# ==============================================================================
# SIDEBAR CONTROLS
# ==============================================================================
with st.sidebar:
    if MAIN_ICON_SVG:
        st.image(MAIN_ICON_SVG, width=78, alt="SplatTax AI Penguin Main Icon")
    st.title(f"{MAIN_ICON_EMOJI} {APP_CONFIG['app_name']}")
    st.caption(APP_CONFIG["subtitle"])
    st.markdown("---")

    st.subheader("🔍 Search & Region Filter")
    region_options = sorted(parcels_gdf["region_node"].dropna().unique().tolist()) + ["All APCRDA Region"]
    default_region_idx = region_options.index("Nelapadu (LPS Unit-18)") if "Nelapadu (LPS Unit-18)" in region_options else 0
    region_filter = st.selectbox(
        "APCRDA Region / LPS Node:",
        options=region_options,
        index=default_region_idx,
        help="Focus on Nelapadu or any APCRDA LPS node to view plots and distances, or choose 'All APCRDA Region'."
    )

    search_q = st.text_input(
        "Search Plot No, Survey No, or Owner:",
        value="",
        placeholder="e.g. U18-C2-101, VEL-U17, MNG, 448, Muvva",
        help="Try: U18-C2-101, VEL-U17-101, VJA-HUB-101, GNT-HUB-101, or Muvva"
    )

    compliance_filter = st.multiselect(
        "Compliance Status",
        options=["RED_CRITICAL_DEVIATION", "YELLOW_MODERATE_DEVIATION", "GREEN_COMPLIANT"],
        default=["RED_CRITICAL_DEVIATION", "YELLOW_MODERATE_DEVIATION", "GREEN_COMPLIANT"]
    )

    zone_filter = st.multiselect(
        "APCRDA Master Plan Zones",
        options=list(parcels_gdf["zone"].unique()),
        default=list(parcels_gdf["zone"].unique())
    )

    st.markdown("---")
    st.markdown("### 🗺️ Live Satellite & GIS Layers")
    basemap_choice = st.selectbox(
        "Live Satellite Source (Free / No-GEE):",
        options=[
            "Google Satellite Hybrid (Live)",
            "Live Sentinel-2 L2A (Latest Pass)",
            "Esri World Imagery (Live)",
            "OpenStreetMap (Live)",
        ],
        index=0,
        help="Switch between live high-res Google/Esri aerial imagery and the latest live ESA Sentinel-2 pass (no GEE payment needed)."
    )
    show_boundary_labels = st.checkbox("Show Boundary Lengths in Feet (ft)", value=True)
    show_parcels = st.checkbox("Show APCRDA Cadastral Boundaries", value=True)
    show_buildings = st.checkbox("Show 3D Assessed Buildings (3DGS)", value=True)

    st.info("📜 **Legal Foundations**:\n• APCRDA Act 2014 (Sec 102/103)\n• APCRDA LPS Layouts (Unit 10–23)\n• MeeBhoomi Revenue Records")

# Filtered set
filtered_parcels = parcels_gdf[
    (parcels_gdf["compliance_tier"].isin(compliance_filter)) &
    (parcels_gdf["zone"].isin(zone_filter))
]
if region_filter != "All APCRDA Region":
    filtered_parcels = filtered_parcels[filtered_parcels["region_node"] == region_filter]

if search_q.strip():
    selected = filtered_parcels[
        filtered_parcels["plot_no"].str.contains(search_q, case=False, na=False) |
        filtered_parcels["survey_no"].str.contains(search_q, case=False, na=False) |
        filtered_parcels["owner_name"].str.contains(search_q, case=False, na=False) |
        filtered_parcels["region_node"].str.contains(search_q, case=False, na=False)
    ]
else:
    selected = filtered_parcels.iloc[0:0]

# ==============================================================================
# MAIN PAGE HEADER & KPI SUMMARY
# ==============================================================================
st.markdown('<div class="main-title">SplatTax AI — 3D Geospatial Revenue & Property Intelligence Platform</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Coverage: <b>Whole APCRDA Capital Region (Amaravati • Vijayawada • Guntur)</b> | Fusing 3D Gaussian Splatting, MeeBhoomi Records, and Cadastral Boundaries</div>', unsafe_allow_html=True)

k1, k2, k3, k4 = st.columns(4)
total_demand = filtered_parcels["total_tax_demand_inr"].sum()
penalties = filtered_parcels["penalty_surcharge_inr"].sum()
red_count = len(filtered_parcels[filtered_parcels["compliance_tier"] == "RED_CRITICAL_DEVIATION"])
comp_rate = (len(filtered_parcels[filtered_parcels["compliance_tier"] == "GREEN_COMPLIANT"]) / max(1, len(filtered_parcels))) * 100

with k1:
    st.markdown(f'<div class="kpi-card"><div class="kpi-val">₹{total_demand/1e5:.2f} L</div><div class="kpi-lbl">Total Assessed Demand</div></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="kpi-card"><div class="kpi-val" style="color:#DC2626;">₹{penalties/1e5:.2f} L</div><div class="kpi-lbl">Recoverable Surcharges (25%)</div></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="kpi-card"><div class="kpi-val" style="color:#DC2626;">{red_count}</div><div class="kpi-lbl">Critical Violations</div></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="kpi-card"><div class="kpi-val" style="color:#16A34A;">{comp_rate:.1f}%</div><div class="kpi-lbl">Cadastral Compliance Rate</div></div>', unsafe_allow_html=True)

# ==============================================================================
# TABS: MAP, INSPECTOR, REVENUE FORECAST, BLUEPRINT MATRIX
# ==============================================================================
tab_map, tab_inspector, tab_forecast, tab_blueprint = st.tabs([
    "🛰️ Google Satellite WebGIS & Boundaries Map",
    "🔍 APCRDA & MeeBhoomi Plot Inspector",
    "📈 5-Year Revenue Forecast (2026-2030)",
    "📜 Official Blueprint & Survey Matrix"
])

# ------------------------------------------------------------------------------
# TAB 1: SATELLITE WEBGIS & BOUNDARIES MAP
# ------------------------------------------------------------------------------
with tab_map:
    # Determine map center & active coordinates display
    if not selected.empty:
        c_lat = float(selected.iloc[0]["centroid_lat"])
        c_lon = float(selected.iloc[0]["centroid_lon"])
        zoom = 18
        fit_target = None
    elif not filtered_parcels.empty:
        c_lat = float(filtered_parcels["centroid_lat"].mean())
        c_lon = float(filtered_parcels["centroid_lon"].mean())
        zoom = 16 if region_filter != "All APCRDA Region" else 11
        minx, miny, maxx, maxy = filtered_parcels.total_bounds
        fit_target = [[miny, minx], [maxy, maxx]]
    else:
        c_lat, c_lon, zoom = 16.4750, 80.5150, 11
        fit_target = None

    @st.cache_data(ttl=3600, show_spinner=False)
    def get_live_s2(lat_r: float, lon_r: float):
        from splattax_ai.live_map_fetcher import fetch_latest_sentinel2_scene
        return fetch_latest_sentinel2_scene(lat_r, lon_r)

    s2_info = get_live_s2(round(c_lat, 2), round(c_lon, 2))
    s2_badge = (
        f"&nbsp;|&nbsp; <b style='color:#047857;'>🛰️ Live Sentinel-2:</b> <b>{s2_info['date']}</b> ({s2_info['cloud_cover_pct']}% cloud)"
        if s2_info else "&nbsp;|&nbsp; <b style='color:#0369A1;'>🛰️ Live Satellite:</b> <b>Active</b>"
    )
    s2_tile_url = s2_info["tile_url"] if s2_info else ""

    ctrl_l, ctrl_r = st.columns([3.3, 1.0], vertical_alignment="center")
    with ctrl_l:
        st.markdown(
            f"""
            <div style="background:{DIR_THEME['background_css']}; color:{DIR_THEME['text_color']}; border:1px solid {DIR_THEME['border_outer']}; border-left:4px solid {DIR_THEME['border_accent']}; padding:8px 14px; border-radius:8px; font-family:'Times New Roman', Times, serif; font-size:14px;">
                <b style="color:{DIR_THEME['title_color']};">🧭 Active View:</b> <b>{region_filter}</b> &nbsp;|&nbsp;
                <b style="color:{DIR_THEME['title_color']};">Parcels:</b> <b>{len(filtered_parcels)}</b> &nbsp;|&nbsp;
                <b style="color:{DIR_THEME['title_color']};">Center:</b> <b>{c_lat:.4f}° N, {c_lon:.4f}° E</b>{s2_badge}
            </div>
            """,
            unsafe_allow_html=True,
        )
    with ctrl_r:
        btn_label = "🗗 Minimize Map" if st.session_state.map_maximized else "⛶ Maximize Map"
        if st.button(btn_label, key="toggle_map_size", width="stretch"):
            st.session_state.map_maximized = not st.session_state.map_maximized
            st.rerun()

    @st.cache_data(max_entries=16, show_spinner=False)
    def build_apcrda_map_html(
        _region_filter: str,
        _search_q: str,
        _compliance_key: tuple,
        _zone_key: tuple,
        _basemap_choice: str,
        _s2_tile_url: str,
        _show_boundary_labels: bool,
        _show_parcels: bool,
        _show_buildings: bool,
    ) -> str:
        m = folium.Map(location=[c_lat, c_lon], zoom_start=zoom, max_zoom=21, tiles=None)

        # Native Leaflet Fullscreen Maximize / Minimize control inside map
        folium_plugins.Fullscreen(
            position="topleft",
            title="Maximize Map (Fullscreen)",
            title_cancel="Minimize Map (Exit Fullscreen)",
            force_separate_button=True,
        ).add_to(m)

        # Free, live satellite & street basemaps (zero GEE payment needed)
        folium.TileLayer(
            tiles="https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}",
            attr="Google Satellite Hybrid",
            name="Google Satellite Hybrid (Live)",
            overlay=False,
            control=True,
            show=(_basemap_choice == "Google Satellite Hybrid (Live)"),
            max_zoom=21
        ).add_to(m)

        if _s2_tile_url:
            folium.TileLayer(
                tiles=_s2_tile_url,
                attr="Microsoft Planetary Computer / ESA Sentinel-2 L2A",
                name="Live Sentinel-2 L2A (Latest Pass)",
                overlay=False,
                control=True,
                show=(_basemap_choice == "Live Sentinel-2 L2A (Latest Pass)"),
                max_zoom=18
            ).add_to(m)

        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Esri World Imagery",
            name="Esri World Imagery (Live)",
            overlay=False,
            control=True,
            show=(_basemap_choice == "Esri World Imagery (Live)"),
            max_zoom=20
        ).add_to(m)

        folium.TileLayer(
            "OpenStreetMap",
            name="OpenStreetMap (Live)",
            overlay=False,
            control=True,
            show=(_basemap_choice == "OpenStreetMap (Live)"),
        ).add_to(m)

        # Regional Overview Hubs when viewing All APCRDA Region
        if not filtered_parcels.empty and _region_filter == "All APCRDA Region" and not _search_q.strip():
            hub_group = folium.FeatureGroup(name="APCRDA Regional Hubs & LPS Nodes", show=True)
            for reg_name, grp in filtered_parcels.groupby("region_node"):
                h_lat = float(grp["centroid_lat"].mean())
                h_lon = float(grp["centroid_lon"].mean())
                h_demand = grp["total_tax_demand_inr"].sum()
                h_red = int((grp["compliance_tier"] == "RED_CRITICAL_DEVIATION").sum())
                hub_popup = (
                    f"<div style='font-family:\"Times New Roman\", Times, serif; background:{DIR_THEME['solid_background']}; "
                    f"color:{DIR_THEME['text_color']}; padding:8px 10px; border-radius:6px; border-left:4px solid {DIR_THEME['border_accent']}; width:230px;'>"
                    f"<b style='color:{DIR_THEME['title_color']};'>{reg_name}</b><br/>"
                    f"<i><b>Coordinates:</b> {h_lat:.4f}° N, {h_lon:.4f}° E</i><br/>"
                    f"<i><b>Assessed Parcels:</b> {len(grp)} | <b>Violations:</b> {h_red}</i><br/>"
                    f"<i><b>Tax Demand:</b> ₹{h_demand/1e5:.2f} L</i>"
                    f"</div>"
                )
                folium.CircleMarker(
                    location=[h_lat, h_lon],
                    radius=10,
                    color=DIR_THEME["border_accent"],
                    weight=2.5,
                    fill=True,
                    fill_color=DIR_THEME["solid_background"],
                    fill_opacity=0.85,
                    tooltip=f"{reg_name} ({len(grp)} parcels | {h_lat:.4f}°N, {h_lon:.4f}°E)",
                    popup=folium.Popup(hub_popup, max_width=260),
                ).add_to(hub_group)
            hub_group.add_to(m)

        if _show_parcels:
            for _, row in filtered_parcels.iterrows():
                if row["parcel_id"] == "APCRDA-NEL-WB-1049":
                    folium.GeoJson(
                        row["geometry"],
                        name="Lake 1049 (P3 Waterbody)",
                        style_function=lambda x: {'fillColor': '#0284C7', 'color': '#0369A1', 'weight': 2, 'fillOpacity': 0.65},
                        tooltip="Protected Waterbody: Lake 1049"
                    ).add_to(m)
                    continue

                is_sel = not selected.empty and row["plot_no"] == selected.iloc[0]["plot_no"]
                tier = row["compliance_tier"]
                c = "#00F5D4" if is_sel else ("#EF4444" if tier == "RED_CRITICAL_DEVIATION" else ("#F59E0B" if tier == "YELLOW_MODERATE_DEVIATION" else "#10B981"))

                n_b = strip_direction_prefix(row.get("north_boundary", row.get("north_hadulu", "N/A")))
                s_b = strip_direction_prefix(row.get("south_boundary", row.get("south_hadulu", "N/A")))
                e_b = strip_direction_prefix(row.get("east_boundary", row.get("east_hadulu", "N/A")))
                w_b = strip_direction_prefix(row.get("west_boundary", row.get("west_hadulu", "N/A")))

                popup_content = f"""
                <div style="font-family:'Times New Roman', Times, serif; font-style:normal; width:295px; font-size:13px; line-height:1.5; color:#0F172A;">
                    <h4 style="margin:0; font-family:'Times New Roman', Times, serif; color:#0369A1; font-weight:800;">Plot: {row['plot_no']} ({row.get('region_node', '')})</h4>
                    <span><b>Revenue Sy.No:</b> <b>{row['survey_no']}</b> | <b>Khata No:</b> <b>{row['khata_no']}</b></span><br/>
                    <span><b>Owner:</b> {row['owner_name']}</span><br/>
                    <span><b>Zoning:</b> {row['zone']}</span><br/>
                    <hr style="margin:4px 0; border:0.5px solid #CBD5E1;"/>
                    <span><b>GIS Measured Area:</b> <b>{row['computed_sqyds']} Sq.Yds</b> (<b>{row['perimeter_ft']} ft</b> perimeter)</span><br/>
                    <span><b>Sanctioned:</b> <b>{row['sanctioned_floors']}</b> | <b>Actual (3DGS):</b> <b>{row['actual_floors']}</b></span><br/>
                    <span><b>Total Tax Demand:</b> <b>₹{row['total_tax_demand_inr']:,.2f}</b></span><br/>
                    <div style="margin-top:6px; padding:8px 10px; background:{DIR_THEME['solid_background']}; color:{DIR_THEME['text_color']}; border:1px solid {DIR_THEME['border_outer']}; border-left:4px solid {DIR_THEME['border_accent']}; border-radius:6px; font-weight:600;">
                        <b style="color:{DIR_THEME['title_color']};">🧭 Four-Side Legal Boundaries & Directions:</b><br/>
                        <span style="color:{DIR_THEME.get('north_color', '#0369A1')};">• <b>North Direction [N 0°]:</b></span> <b>{n_b}</b><br/>
                        <span style="color:{DIR_THEME.get('south_color', '#BE123C')};">• <b>South Direction [S 180°]:</b></span> <b>{s_b}</b><br/>
                        <span style="color:{DIR_THEME.get('east_color', '#047857')};">• <b>East Direction [E 90°]:</b></span> <b>{e_b}</b><br/>
                        <span style="color:{DIR_THEME.get('west_color', '#B45309')};">• <b>West Direction [W 270°]:</b></span> <b>{w_b}</b>
                    </div>
                </div>
                """

                folium.GeoJson(
                    row["geometry"],
                    name=f"Plot {row['plot_no']}",
                    style_function=lambda x, colr=c, sel=is_sel: {
                        'fillColor': colr,
                        'color': colr,
                        'weight': 3.5 if sel else 1.8,
                        'dashArray': '4, 4',
                        'fillOpacity': 0.25 if sel else 0.12
                    },
                    popup=folium.Popup(popup_content, max_width=340),
                    tooltip=f"{row['plot_no']} | {row.get('region_node', '')} | {row['computed_sqyds']} Sq.Yds"
                ).add_to(m)

                # Always show bold, color-coded boundary foot edge distances using precomputed coordinates
                if _show_boundary_labels:
                    if is_sel:
                        b_bg, b_fg, b_bd = "#E0F2FE", "#0C4A6E", "#0284C7"
                    elif tier == "RED_CRITICAL_DEVIATION":
                        b_bg, b_fg, b_bd = "#FEE2E2", "#991B1B", "#EF4444"
                    elif tier == "YELLOW_MODERATE_DEVIATION":
                        b_bg, b_fg, b_bd = "#FEF3C7", "#92400E", "#F59E0B"
                    else:
                        b_bg, b_fg, b_bd = "#DCFCE7", "#14532D", "#16A34A"

                    for mid_y, mid_x, edge_ft in EDGE_LABELS_MAP.get(row["parcel_id"], []):
                        folium.Marker(
                            [mid_y, mid_x],
                            icon=folium.DivIcon(
                                html=f'<div style="font-family:\'Times New Roman\', Times, serif; font-style:normal; font-size:11px; font-weight:800; color:{b_fg}; background:{b_bg}; padding:1px 6px; border-radius:4px; border:1px solid {b_bd}; box-shadow:0 1px 3px rgba(0,0,0,0.25); white-space:nowrap;">{edge_ft:.1f} ft</div>'
                            )
                        ).add_to(m)

        if _show_buildings and blds_gdf is not None:
            def b_style(f):
                t = f["properties"].get("compliance_tier", "")
                c = "#EF4444" if t == "RED_CRITICAL_DEVIATION" else ("#F59E0B" if t == "YELLOW_MODERATE_DEVIATION" else "#10B981")
                return {'fillColor': c, 'color': '#FFFFFF', 'weight': 1.2, 'fillOpacity': 0.85}

            folium.GeoJson(
                blds_gdf[blds_gdf["parcel_id"].isin(filtered_parcels["parcel_id"])].__geo_interface__,
                name="3D Building Footprints (3DGS)",
                style_function=b_style
            ).add_to(m)

        if fit_target is not None:
            m.fit_bounds(fit_target, padding=(30, 30), max_zoom=17 if _region_filter != "All APCRDA Region" else 12)

        folium.LayerControl().add_to(m)
        return m._repr_html_()

    def render_apcrda_map(map_height: int):
        map_html = build_apcrda_map_html(
            region_filter,
            search_q.strip(),
            tuple(sorted(compliance_filter)),
            tuple(sorted(zone_filter)),
            basemap_choice,
            s2_tile_url,
            show_boundary_labels,
            show_parcels,
            show_buildings,
        )
        st.iframe(map_html, height=map_height, alt="SplatTax AI APCRDA Cadastral Satellite Map")

    legend_markdown = """
    * 🔴 **Red (Critical Violation):**
      * Constructed additional floors (e.g., G+4 vs permitted G+2).
      * Physical compound wall encroaches onto road/boundary.
    * 🟡 **Yellow (Moderate Deviation):**
      * Rear or side setback encroachment (excess plinth).
    * 🟢 **Green (Compliant):**
      * Fully conforms to APCRDA bye-laws and registered boundaries.
    * 🔷 **Blue (Lake 1049):**
      * Natural waterbody buffer from official blueprint.
    * 🟣 **Lavender Hub Circles:**
      * APCRDA LPS villages & urban growth nodes across Amaravati–Vijayawada–Guntur.
    """

    if st.session_state.map_maximized:
        render_apcrda_map(map_height=820)
        with st.expander("Legend & APCRDA Regional Cadastral Guide", expanded=False):
            st.markdown(legend_markdown)
            st.markdown("**Coverage:** Whole APCRDA Region (Amaravati, Vijayawada, Guntur)")
            st.markdown("**CRS:** EPSG:4326 (WGS84) & EPSG:32644 (UTM 44N)")
    else:
        col_map_l, col_map_r = st.columns([2.8, 1.2])
        with col_map_l:
            render_apcrda_map(map_height=600)
        with col_map_r:
            st.subheader("Legend & Cadastral Guide")
            st.markdown(legend_markdown)
            st.markdown("---")
            st.markdown(f"**Active Region:** {region_filter}")
            st.markdown("**Jurisdiction:** APCRDA Capital Region (Guntur & NTR/Krishna)")
            st.markdown("**CRS:** EPSG:4326 (WGS84) & EPSG:32644 (UTM 44N)")

# ------------------------------------------------------------------------------
# TAB 2: PLOT INSPECTOR
# ------------------------------------------------------------------------------
with tab_inspector:
    st.subheader("📋 APCRDA & MeeBhoomi Plot Inspector")

    if filtered_parcels.empty:
        st.warning("No parcels match the current filters. Adjust Compliance Status or APCRDA Region in the sidebar.")
    else:
        sel_plot_no = st.selectbox("Select Plot to Audit:", options=filtered_parcels["plot_no"].tolist())
        rec = filtered_parcels[filtered_parcels["plot_no"] == sel_plot_no].iloc[0]

        c_i1, c_i2, c_i3 = st.columns(3)

        with c_i1:
            st.markdown("##### 🏛️ Official Land Record")
            st.write(f"**Plot Number:** `{rec['plot_no']}`")
            st.write(f"**APCRDA Region / Node:** {rec.get('region_node', 'Nelapadu (LPS Unit-18)')}")
            st.write(f"**Revenue Survey No:** `{rec['survey_no']}` ({rec.get('mandal', 'Thullur Mandal')})")
            st.write(f"**MeeBhoomi Khata No:** `{rec['khata_no']}`")
            st.write(f"**Pattadar / Owner:** **{rec['owner_name']}**")
            st.write(f"**Master Plan Zone:** {rec['zone']}")

        with c_i2:
            st.markdown("##### 🛰️ 2D & 3D Volumetric Metrology")
            st.write(f"**Sanctioned Floors:** {rec['sanctioned_floors']}")
            is_violation = bool(rec.get('vertical_violation_flag', False))
            st.write(f"**Actual Floors (3DGS):** :red[{rec['actual_floors']}]" if is_violation else f"**Actual Floors (3DGS):** {rec['actual_floors']}")
            st.write(f"**Detected Roof Height:** {rec['estimated_height_m']} meters")
            st.write(f"**Permitted Built-up:** {rec['sanctioned_builtup_sqft']:,.1f} sq ft")
            st.write(f"**Actual Built-up:** {rec['actual_builtup_sqft']:,.1f} sq ft")
            st.write(f"**Unauthorized Built-up:** :red[{rec['unauthorized_builtup_sqft']:,.1f} sq ft]")

        with c_i3:
            st.markdown("##### 💰 Statutory Tax & 25% Surcharge")
            st.write(f"**Base Unit Rate:** ₹{rec['base_rate_sqft_inr']} / sq ft")
            st.write(f"**Standard Property Tax:** ₹{rec['base_tax_inr']:,.2f}")
            st.write(f"**25% Violation Surcharge:** :red[₹{rec['penalty_surcharge_inr']:,.2f}]")
            st.write(f"**Total Demand Payable:** :red[**₹{rec['total_tax_demand_inr']:,.2f}**]")
            st.write(f"**Audit Compliance Tier:** `{rec['compliance_tier']}`")

        st.markdown("---")
        st.markdown("##### 🧭 Official Four-Side Legal Boundaries & Directions")
        n_bound = strip_direction_prefix(rec.get("north_boundary", rec.get("north_hadulu", "N/A")))
        s_bound = strip_direction_prefix(rec.get("south_boundary", rec.get("south_hadulu", "N/A")))
        e_bound = strip_direction_prefix(rec.get("east_boundary", rec.get("east_hadulu", "N/A")))
        w_bound = strip_direction_prefix(rec.get("west_boundary", rec.get("west_hadulu", "N/A")))

        st.markdown(f"""
        <div class="boundary-box">
            <span class="direction-title">Compass Directional Boundaries:</span><br/>
            <b class="dir-n">⬆️ North Direction [N 0°]:</b> <b>{n_bound}</b><br/>
            <b class="dir-s">⬇️ South Direction [S 180°]:</b> <b>{s_bound}</b><br/>
            <b class="dir-e">➡️ East Direction [E 90°]:</b> <b>{e_bound}</b><br/>
            <b class="dir-w">⬅️ West Direction [W 270°]:</b> <b>{w_bound}</b>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(f"**Fencing / Boundary Status:** `{rec['fencing_status']}`")

        st.markdown("---")
        btn1, btn2, btn3 = st.columns(3)
        with btn1:
            st.link_button("🌐 Open MeeBhoomi Land Records", "https://meebhoomi.ap.gov.in/VAdangal/Index")
        with btn2:
            st.link_button("🗺️ Open APCRDA LPS GIS Portal", "https://gis.apcrda.org/lps/index.html")
        with btn3:
            pdf_path = ROOT_DIR / "data" / "audit_notices" / f"Notice_{rec['parcel_id']}.pdf"
            if not pdf_path.exists():
                from splattax_ai.tax_engine_and_forecaster import DemandNoticePDFGenerator
                DemandNoticePDFGenerator.generate_notice_pdf(rec.to_dict(), pdf_path)
            if pdf_path.exists():
                with open(pdf_path, "rb") as f:
                    st.download_button(
                        label=f"📥 Download Audit Demand Notice PDF ({rec['plot_no']})",
                        data=f,
                        file_name=f"APCRDA_TaxNotice_{rec['plot_no']}.pdf",
                        mime="application/pdf"
                    )

# ------------------------------------------------------------------------------
# TAB 3: 5-YEAR REVENUE FORECAST (2026-2030)
# ------------------------------------------------------------------------------
with tab_forecast:
    st.subheader("📈 APCRDA Municipal Revenue Forecast (2026–2030)")
    st.caption("Powered by XGBoost Machine Learning trained across APCRDA zoning codes, built-up areas, and compliance enforcement rates.")

    if forecast_df is not None:
        c_f1, c_f2 = st.columns(2)
        with c_f1:
            fig_bar = px.bar(
                forecast_df, x="Year",
                y=["Residential_Revenue_INR", "Commercial_Revenue_INR", "Institutional_Revenue_INR"],
                title="Sector-Wise Revenue Projections (INR)",
                labels={"value": "Projected Collection (₹)", "variable": "Sector"},
                barmode="stack",
                color_discrete_sequence=["#3B82F6", "#F59E0B", "#10B981"]
            )
            st.plotly_chart(fig_bar)

        with c_f2:
            fig_line = go.Figure()
            fig_line.add_trace(go.Scatter(x=forecast_df["Year"], y=forecast_df["Total_Municipal_Revenue_INR"], mode="lines+markers", name="Total Demand", line=dict(color="#1E3A8A", width=3)))
            fig_line.add_trace(go.Scatter(x=forecast_df["Year"], y=forecast_df["Recoverable_Penalties_INR"], mode="lines+markers", name="Recoverable 25% Surcharges", line=dict(color="#DC2626", width=2, dash="dot")))
            fig_line.update_layout(title="Total Revenue vs. Recoverable Surcharges", xaxis_title="Year", yaxis_title="INR (₹)")
            st.plotly_chart(fig_line)

        st.dataframe(forecast_df)

# ------------------------------------------------------------------------------
# TAB 4: OFFICIAL BLUEPRINT MATRIX
# ------------------------------------------------------------------------------
with tab_blueprint:
    st.subheader("📜 Official APCRDA Blueprint & Survey Matrix")
    st.markdown("Mapping reconstituted LPS plots & regional corridors across the **APCRDA Capital Region** to **MeeBhoomi Revenue Survey Numbers**:")

    matrix_df = filtered_parcels[[
        "plot_no", "region_node", "mandal", "survey_no", "khata_no", "block_no", "owner_name", "zone",
        "registered_sqyds", "computed_sqyds", "sanctioned_floors", "actual_floors", "compliance_tier"
    ]].copy()
    st.dataframe(matrix_df)

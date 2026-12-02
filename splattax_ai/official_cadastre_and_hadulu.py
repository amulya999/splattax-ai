"""
SplatTax AI - Official Cadastre & Legal Boundaries Engine (Whole APCRDA Capital Region Edition)
Covers APCRDA LPS Units (Nelapadu, Velagapudi, Rayapudi, Mandadam, Thullur, Uddandarayunipalem,
Krishnayapalem) and Urban Growth Corridors (Mangalagiri, Tadepalli, Vijayawada, Guntur).
"""

from pathlib import Path
import geopandas as gpd
from shapely.geometry import Polygon, box

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "extracted_features"
DATA_DIR.mkdir(parents=True, exist_ok=True)

EPSG_WGS84 = "EPSG:4326"
EPSG_UTM44N = "EPSG:32644"

# APCRDA Capital Region Centroid (Amaravati - Vijayawada - Guntur Corridor)
CENTER_LAT = 16.4750
CENTER_LON = 80.5150


def build_unified_splattax_dataset():
    parcels = []
    buildings = []

    surnames = ["Muvva", "Chalasani", "Kommineni", "Gogineni", "Atluri", "Nannapaneni", "Bollineni", "Yalamanchili"]
    given_names = ["Venkateswara Rao", "Krishna Murthy", "Srinivasa Rao", "Lakshmi Prasanna", "Babu Naidu", "Sambasiva Rao"]

    # Lake 1049 (P3 Protected Waterbody in Nelapadu Unit-18)
    lake_coords = [
        (80.4840, 16.5135), (80.4855, 16.5150), (80.4868, 16.5142),
        (80.4872, 16.5115), (80.4860, 16.5085), (80.4845, 16.5070),
        (80.4835, 16.5090), (80.4840, 16.5135)
    ]
    lake_poly = Polygon(lake_coords)
    lake_rec = {
        "parcel_id": "APCRDA-NEL-WB-1049",
        "plot_no": "LAKE-1049",
        "region_node": "Nelapadu (LPS Unit-18)",
        "mandal": "Thullur Mandal",
        "survey_no": "469/P3",
        "khata_no": "GOVT-01",
        "block_no": "Block-1049",
        "owner_name": "Govt of Andhra Pradesh (APCRDA Water Resources)",
        "zone": "P3 - Waterbody (Lake 1049)",
        "property_type": "Public Waterbody",
        "registered_sqyds": 14250.0,
        "base_rate_sqft_inr": 0.0,
        "sanctioned_floors": "N/A",
        "actual_floors": "G+0",
        "estimated_height_m": 0.0,
        "sanctioned_plinth_sqft": 0.0,
        "actual_plinth_sqft": 0.0,
        "sanctioned_builtup_sqft": 0.0,
        "actual_builtup_sqft": 0.0,
        "unauthorized_builtup_sqft": 0.0,
        "vertical_violation_flag": False,
        "base_tax_inr": 0.0,
        "penalty_surcharge_inr": 0.0,
        "total_tax_demand_inr": 0.0,
        "compliance_tier": "GREEN_COMPLIANT",
        "fencing_status": "Protected Natural Waterbody (Lake Buffer Active)",
        "north_boundary": "Rayapudi Sector Road",
        "south_boundary": "Lakefront Promenade",
        "east_boundary": "R3 Lakefront Residential Blocks (1050-1052)",
        "west_boundary": "APCRDA Green Buffer",
        "north_hadulu": "Rayapudi Sector Road",
        "south_hadulu": "Lakefront Promenade",
        "east_hadulu": "R3 Lakefront Residential Blocks (1050-1052)",
        "west_hadulu": "APCRDA Green Buffer",
        "geometry": lake_poly
    }
    parcels.append(lake_rec)

    sectors = [
        # --- Nelapadu (Unit-18 Core) ---
        {"region": "Nelapadu (LPS Unit-18)", "mandal": "Thullur Mandal", "prefix": "U18-C2", "blk": "1042", "sy": "448/2A", "zone": "C2 - Commercial Returnable", "rate": 6.5, "w": 45.0, "d": 65.0, "p_floors": "G+3", "lat": 16.5125, "lon": 80.4735, "n": 8},
        {"region": "Nelapadu (LPS Unit-18)", "mandal": "Thullur Mandal", "prefix": "U18-R3", "blk": "1051", "sy": "469/1B", "zone": "R3 - Lakefront Residential", "rate": 3.5, "w": 42.0, "d": 70.0, "p_floors": "G+2", "lat": 16.5130, "lon": 80.4875, "n": 8},
        {"region": "Nelapadu (LPS Unit-18)", "mandal": "Thullur Mandal", "prefix": "U18-K29", "blk": "1114", "sy": "572/3", "zone": "R3 - Southern LPS (K29)", "rate": 3.0, "w": 38.0, "d": 60.0, "p_floors": "G+2", "lat": 16.5065, "lon": 80.4795, "n": 8},
        {"region": "Nelapadu (LPS Unit-18)", "mandal": "Thullur Mandal", "prefix": "U18-3A", "blk": "100", "sy": "112/2A", "zone": "Zone-3A Judicial Enclave", "rate": 4.5, "w": 40.0, "d": 60.0, "p_floors": "G+2", "lat": 16.5095, "lon": 80.4760, "n": 8},

        # --- Amaravati Capital City Core LPS Nodes ---
        {"region": "Velagapudi (Secretariat Unit-17)", "mandal": "Thullur Mandal", "prefix": "VEL-U17", "blk": "204", "sy": "148/1A", "zone": "G1 - Government & Secretariat Zone", "rate": 5.5, "w": 50.0, "d": 75.0, "p_floors": "G+3", "lat": 16.5175, "lon": 80.5175, "n": 4},
        {"region": "Rayapudi (Seed Access Unit-15)", "mandal": "Thullur Mandal", "prefix": "RAY-U15", "blk": "312", "sy": "224/3B", "zone": "C2 - Commercial Returnable", "rate": 6.0, "w": 45.0, "d": 70.0, "p_floors": "G+3", "lat": 16.5335, "lon": 80.4910, "n": 4},
        {"region": "Mandadam (Civic Enclave Unit-19)", "mandal": "Thullur Mandal", "prefix": "MAN-U19", "blk": "418", "sy": "305/2", "zone": "R3 - Civic & Diplomatic Residential", "rate": 4.0, "w": 42.0, "d": 65.0, "p_floors": "G+2", "lat": 16.5145, "lon": 80.5330, "n": 4},
        {"region": "Thullur (Admin Hub Unit-10)", "mandal": "Thullur Mandal", "prefix": "THU-U10", "blk": "502", "sy": "88/4A", "zone": "C1 - Mixed Commercial Hub", "rate": 5.0, "w": 44.0, "d": 64.0, "p_floors": "G+3", "lat": 16.5290, "lon": 80.4610, "n": 4},
        {"region": "Uddandarayunipalem (Riverfront Unit-20)", "mandal": "Thullur Mandal", "prefix": "UDD-U20", "blk": "605", "sy": "19/1C", "zone": "R2 - Krishna Riverfront Tourism", "rate": 4.8, "w": 46.0, "d": 68.0, "p_floors": "G+2", "lat": 16.5445, "lon": 80.5160, "n": 4},
        {"region": "Krishnayapalem (Unit-22)", "mandal": "Mangalagiri Mandal", "prefix": "KRS-U22", "blk": "710", "sy": "412/1", "zone": "R3 - Residential Growth Sector", "rate": 3.8, "w": 40.0, "d": 60.0, "p_floors": "G+2", "lat": 16.4950, "lon": 80.5380, "n": 4},

        # --- Greater APCRDA Growth Corridors (Mangalagiri, Tadepalli, Vijayawada, Guntur) ---
        {"region": "Mangalagiri (IT & Knowledge Corridor)", "mandal": "Mangalagiri Mandal", "prefix": "MNG-COR", "blk": "801", "sy": "315/2A", "zone": "I1 - IT Park & Commercial Corridor", "rate": 7.0, "w": 55.0, "d": 80.0, "p_floors": "G+4", "lat": 16.4405, "lon": 80.5625, "n": 4},
        {"region": "Tadepalli (Capital Gateway)", "mandal": "Tadepalli Mandal", "prefix": "TAD-GTW", "blk": "904", "sy": "176/4", "zone": "C2 - NH-16 Arterial Commercial", "rate": 7.2, "w": 50.0, "d": 72.0, "p_floors": "G+4", "lat": 16.4805, "lon": 80.6010, "n": 4},
        {"region": "Vijayawada (APCRDA Northern Hub)", "mandal": "Vijayawada Urban", "prefix": "VJA-HUB", "blk": "1201", "sy": "64/1A", "zone": "C3 - Metropolitan Commercial Core", "rate": 8.5, "w": 52.0, "d": 75.0, "p_floors": "G+4", "lat": 16.5062, "lon": 80.6480, "n": 4},
        {"region": "Guntur (APCRDA Southern Hub)", "mandal": "Guntur Urban", "prefix": "GNT-HUB", "blk": "1305", "sy": "284/5B", "zone": "C2 - Urban Ring Commercial", "rate": 6.8, "w": 48.0, "d": 70.0, "p_floors": "G+3", "lat": 16.3067, "lon": 80.4365, "n": 4},
    ]

    total_idx = 1
    for sec in sectors:
        w_deg = sec["w"] * 0.3048 / 111320.0
        d_deg = sec["d"] * 0.3048 / 110540.0

        for i in range(sec["n"]):
            col = i % 4
            row = i // 4

            px1 = sec["lon"] + (col * (w_deg * 1.35))
            px2 = px1 + w_deg
            py1 = sec["lat"] - (row * (d_deg * 1.35))
            py2 = py1 + d_deg

            parcel_poly = box(px1, py1, px2, py2)
            plot_no = f"{sec['prefix']}-{i+101:03d}"
            survey_no = f"{sec['sy']}"
            khata_no = f"{300 + (total_idx % 450)}"
            owner = f"{surnames[total_idx % len(surnames)]} {given_names[total_idx % len(given_names)]}"

            reg_sqyds = round((sec["w"] * sec["d"]) / 9.0, 1)

            # Four-Side Legal Boundaries with Cardinal Directions
            north_adj = "40 ft Master Plan Road" if row == 0 else f"Plot No. {sec['prefix']}-{i+101-4:03d}"
            south_adj = "30 ft Internal Colony Road" if row > 0 else f"Plot No. {sec['prefix']}-{i+101+4:03d}"
            east_adj = f"Plot No. {sec['prefix']}-{i+102:03d}" if col < 3 else "Green Buffer / Utility Corridor"
            west_adj = f"Plot No. {sec['prefix']}-{i+100:03d}" if col > 0 else "60 ft Arterial Sector Road"

            north_b = f"{north_adj} (Width: {sec['w']:.1f} ft)"
            south_b = f"{south_adj} (Width: {sec['w']:.1f} ft)"
            east_b = f"{east_adj} (Depth: {sec['d']:.1f} ft)"
            west_b = f"{west_adj} (Depth: {sec['d']:.1f} ft)"

            p_floors_int = int(sec["p_floors"][-1]) + 1
            if total_idx in [2, 7, 14, 21, 34, 41, 49, 57, 65]:
                tier = "RED_CRITICAL_DEVIATION"
                actual_fl = f"G+{p_floors_int + 1}"
                actual_h = round((p_floors_int + 2) * 3.1, 1)
                is_vert = True
                fencing = "Encroachment Detected (South boundary [S 180°] exceeded by 4.8 ft onto road & +2 unauthorized floors)"
                unauth_builtup = 1100.0
                b_poly = box(px1 + (w_deg * 0.08), py1 - (d_deg * 0.08), px2 - (w_deg * 0.08), py2 - (d_deg * 0.12))
            elif total_idx in [4, 11, 18, 36, 44, 52, 60, 69]:
                tier = "YELLOW_MODERATE_DEVIATION"
                actual_fl = sec["p_floors"]
                actual_h = round(p_floors_int * 3.0, 1)
                is_vert = False
                fencing = "Minor Setback Encroachment (Shed inside rear North boundary [N 0°] buffer)"
                unauth_builtup = 250.0
                b_poly = box(px1 + (w_deg * 0.08), py1 + (d_deg * 0.12), px2 - (w_deg * 0.04), py2 - (d_deg * 0.12))
            else:
                tier = "GREEN_COMPLIANT"
                actual_fl = sec["p_floors"]
                actual_h = round(p_floors_int * 3.0, 1)
                is_vert = False
                fencing = "Compliant (Structure and compound wall strictly within registered directional boundaries)"
                unauth_builtup = 0.0
                b_poly = box(px1 + (w_deg * 0.12), py1 + (d_deg * 0.15), px2 - (w_deg * 0.12), py2 - (d_deg * 0.15))

            sanctioned_plinth = round(reg_sqyds * 9.0 * 0.60, 1)
            actual_plinth = sanctioned_plinth + (200.0 if tier != "GREEN_COMPLIANT" else 0.0)
            sanctioned_builtup = sanctioned_plinth * p_floors_int
            actual_builtup = sanctioned_builtup + unauth_builtup

            base_rate = sec["rate"]
            base_tax = round(sanctioned_builtup * base_rate, 2)
            penalty = round(unauth_builtup * base_rate * 1.25, 2)
            total_demand = round(base_tax + penalty, 2)

            prop_type = (
                "Commercial"
                if any(k in sec["zone"] for k in ["Commercial", "IT Park"])
                else ("Institutional" if "Government" in sec["zone"] else "Residential")
            )

            rec = {
                "parcel_id": plot_no,
                "plot_no": plot_no,
                "region_node": sec["region"],
                "mandal": sec["mandal"],
                "survey_no": survey_no,
                "khata_no": khata_no,
                "block_no": sec["blk"],
                "owner_name": owner,
                "zone": sec["zone"],
                "property_type": prop_type,
                "registered_sqyds": reg_sqyds,
                "base_rate_sqft_inr": base_rate,
                "sanctioned_floors": sec["p_floors"],
                "actual_floors": actual_fl,
                "estimated_height_m": actual_h,
                "sanctioned_plinth_sqft": sanctioned_plinth,
                "actual_plinth_sqft": actual_plinth,
                "sanctioned_builtup_sqft": sanctioned_builtup,
                "actual_builtup_sqft": actual_builtup,
                "unauthorized_builtup_sqft": unauth_builtup,
                "vertical_violation_flag": is_vert,
                "base_tax_inr": base_tax,
                "penalty_surcharge_inr": penalty,
                "total_tax_demand_inr": total_demand,
                "compliance_tier": tier,
                "fencing_status": fencing,
                "north_boundary": north_b,
                "south_boundary": south_b,
                "east_boundary": east_b,
                "west_boundary": west_b,
                "north_hadulu": north_b,
                "south_hadulu": south_b,
                "east_hadulu": east_b,
                "west_hadulu": west_b,
            }

            p_rec = rec.copy()
            p_rec["geometry"] = parcel_poly
            parcels.append(p_rec)

            b_rec = rec.copy()
            b_rec["geometry"] = b_poly
            buildings.append(b_rec)

            total_idx += 1

    parcels_gdf = gpd.GeoDataFrame(parcels, crs=EPSG_WGS84)
    parcels_utm = parcels_gdf.to_crs(EPSG_UTM44N)
    parcels_gdf["computed_sqyds"] = (parcels_utm.geometry.area * 1.19599).round(1)
    parcels_gdf["perimeter_ft"] = (parcels_utm.geometry.length * 3.28084).round(1)

    buildings_gdf = gpd.GeoDataFrame(buildings, crs=EPSG_WGS84)

    parcels_path = DATA_DIR / "apcrda_tax_assessment_master.geojson"
    blds_path = DATA_DIR / "real_building_footprints.geojson"
    boundaries_path = DATA_DIR / "nelapadu_real_plots.geojson"

    parcels_gdf.to_file(parcels_path, driver="GeoJSON")
    parcels_gdf.to_file(boundaries_path, driver="GeoJSON")
    buildings_gdf.to_file(blds_path, driver="GeoJSON")

    print(f"✓ Whole APCRDA Cadastral Dataset Ready: {len(parcels_gdf)} parcels across {parcels_gdf['region_node'].nunique()} regional nodes & {len(buildings_gdf)} 3D footprints.")
    return parcels_path, blds_path


if __name__ == "__main__":
    build_unified_splattax_dataset()

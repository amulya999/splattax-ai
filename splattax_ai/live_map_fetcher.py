"""
SplatTax AI - Live Free Satellite & Map Fetcher (Zero GEE / Zero Paid Keys)
Uses Microsoft Planetary Computer STAC + TiTiler API to stream the latest
low-cloud Sentinel-2 L2A satellite imagery directly onto the WebGIS map.
"""

import json
import urllib.request
from typing import Dict, Any, Optional


def fetch_latest_sentinel2_scene(lat: float, lon: float, timeout: int = 8) -> Optional[Dict[str, Any]]:
    """Query free Microsoft Planetary Computer STAC API for latest Sentinel-2 L2A pass & live tile URL."""
    delta = 0.02
    body = {
        "collections": ["sentinel-2-l2a"],
        "bbox": [lon - delta, lat - delta, lon + delta, lat + delta],
        "query": {"eo:cloud_cover": {"lt": 30}},
        "sortby": [{"field": "properties.datetime", "direction": "desc"}],
        "limit": 1,
    }
    req = urllib.request.Request(
        "https://planetarycomputer.microsoft.com/api/stac/v1/search",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "SplatTax-AI-APCRDA/1.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        feats = payload.get("features", [])
        if not feats:
            return None
        scene_id = feats[0].get("id", "S2-L2A")
        props = feats[0].get("properties", {})
        dt = str(props.get("datetime", ""))[:10]
        cloud = props.get("eo:cloud_cover", None)
        tile_url = (
            "https://planetarycomputer.microsoft.com/api/data/v1/item/tiles/WebMercatorQuad/"
            f"{{z}}/{{x}}/{{y}}@1x?collection=sentinel-2-l2a&item={scene_id}&assets=visual"
        )
        return {
            "scene_id": scene_id,
            "date": dt,
            "cloud_cover_pct": round(float(cloud), 1) if cloud is not None else None,
            "tile_url": tile_url,
        }
    except Exception:
        return None

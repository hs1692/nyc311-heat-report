"""Bounded NYC 311 HPD heat/hot-water extraction.

Offset pagination is not a snapshot: duplicate detection catches overlap, but
cannot prove that rows were not skipped while the source changed.
"""
from dataclasses import dataclass
from typing import Any

API_URL = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"
FIELDS = (
    "unique_key", "created_date", "closed_date", "agency", "agency_name",
    "complaint_type", "descriptor", "descriptor_2", "location_type",
    "incident_zip", "incident_address", "street_name", "status", "due_date",
    "resolution_description", "resolution_action_updated_date", "borough",
    "community_board", "council_district", "bbl", "open_data_channel_type",
    "latitude", "longitude",
)


@dataclass
class Extraction:
    records: list[dict[str, Any]]
    pages_requested: int
    exhausted: bool


def fetch_heat_requests(*, page_size=100, max_pages=10, get=None) -> Extraction:
    """Fetch at most max_pages, marking exhaustion only on a short page.

    Pass a requests-compatible get callable to test without network access.
    Duplicate/missing IDs, unexpected scope, and HTTP errors fail the run.
    Missing optional fields are normalized to None, preserving column order.
    """
    for name, value in (("page_size", page_size), ("max_pages", max_pages)):
        if type(value) is not int or value < 1:
            raise ValueError(f"{name} must be a positive integer")
    if get is None:
        import requests
        get = requests.get

    seen = set()
    records = []
    for page in range(max_pages):
        params = {
            "$select": ",".join(FIELDS),
            "$where": "agency = 'HPD' AND complaint_type = 'HEAT/HOT WATER'",
            "$order": "created_date DESC, unique_key DESC",
            "$limit": page_size,
            "$offset": page * page_size,
        }
        response = get(API_URL, params=params, timeout=30)
        response.raise_for_status()
        batch = response.json()
        if not isinstance(batch, list) or len(batch) > page_size:
            raise ValueError("Invalid page response")
        for row in batch:
            if not isinstance(row, dict):
                raise ValueError("Invalid complaint record")
            key = row.get("unique_key")
            if not isinstance(key, str) or not key.strip():
                raise ValueError("Missing or invalid complaint ID")
            if key in seen:
                raise ValueError(f"Duplicate complaint ID: {key}")
            if row.get("agency") != "HPD" or row.get("complaint_type") != "HEAT/HOT WATER":
                raise ValueError("Unexpected complaint scope")
            seen.add(key)
            records.append({field: row.get(field) for field in FIELDS})
        if len(batch) < page_size:
            return Extraction(records, page + 1, True)
    return Extraction(records, max_pages, False)

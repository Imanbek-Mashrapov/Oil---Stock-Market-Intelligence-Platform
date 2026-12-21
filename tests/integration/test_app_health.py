"""Extra check: the health address that Streamlit offers (FR-040, D-17)."""

import requests


def test_extra_health_endpoint(app_url):
    response = requests.get(f"{app_url}/_stcore/health", timeout=5)
    assert response.status_code == 200
    assert response.text == "ok"

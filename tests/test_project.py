import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))
import app as mod

def test_disaster_warning():
    cli = mod.app.test_client()
    assert cli.get("/").status_code == 200
    flood = cli.post("/api/simulate", json={"scenario": "flood"}).get_json()
    assert flood["flood_status"] == "EVACUATE" and flood["overall"] == "CRITICAL"


import pandas as pd
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def setup_module():
    subprocess.run(
        [sys.executable, "src/pipeline.py"],
        cwd=ROOT,
        check=True
    )


def test_email_cleaning():
    db = sqlite3.connect(ROOT / "output/crm_warehouse.db")

    data = pd.read_sql("SELECT email FROM leads", db)

    db.close()

    assert data["email"].notna().all()
    assert data["email"].str.strip().eq(data["email"]).all()
    assert data["email"].str.match(
        r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    ).all()
    assert data["email"].is_unique


def test_routing():
    db = sqlite3.connect(ROOT / "output/crm_warehouse.db")

    leads = pd.read_sql("SELECT * FROM leads", db)
    tickets = pd.read_sql("SELECT * FROM tickets", db)

    db.close()

    # Every lead must have one stage and one team
    assert leads["lifecycle_stage"].notna().all()
    assert leads["team"].notna().all()

    # High severity open tickets must go to Service
    high_tickets = tickets[
        (tickets["severity"] == "High")
        & (tickets["status"].isin(
            ["Open", "Pending", "Escalated"]
        ))
    ]

    service_ids = leads[
        leads["team"] == "Service"
    ]["lead_id"].tolist()

    for lead_id in high_tickets["lead_id"].unique():
        assert lead_id in service_ids


def test_unique_lead_ids():
    db = sqlite3.connect(ROOT / "output/crm_warehouse.db")

    leads = pd.read_sql("SELECT lead_id FROM leads", db)

    db.close()

    assert leads["lead_id"].is_unique


def test_output_files():
    assert (ROOT / "output/crm_warehouse.db").exists()
    assert (ROOT / "output/rejects.csv").exists()
    assert (ROOT / "output/queues").exists()
    assert len(list((ROOT / "output/queues").glob("*.csv"))) > 0

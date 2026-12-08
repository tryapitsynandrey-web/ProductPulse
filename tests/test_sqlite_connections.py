import sqlite3
from contextlib import closing

import pandas as pd
import pytest

from adapters.sqlite_reader import SQLiteReader
from adapters.sqlite_writer import SQLiteWriter


class TrackingConnection(sqlite3.Connection):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.closed = False

    def close(self):
        self.closed = True
        super().close()


def track_connections(monkeypatch):
    original_connect = sqlite3.connect
    connections = []

    def connect(*args, **kwargs):
        conn = original_connect(*args, factory=TrackingConnection, **kwargs)
        connections.append(conn)
        return conn

    monkeypatch.setattr(sqlite3, "connect", connect)
    return connections


def test_writer_closes_every_connection(monkeypatch, tmp_path):
    connections = track_connections(monkeypatch)
    writer = SQLiteWriter(tmp_path / "writer.db")
    frame = pd.DataFrame({"value": [1]})

    writer.write_dataframe("sample", frame)
    writer.list_tables()
    writer.read_table("sample")
    with pytest.raises(ValueError, match="already exists"):
        writer.write_dataframe("sample", frame, if_exists="fail")

    assert len(connections) == 5
    assert all(conn.closed for conn in connections)


def test_reader_closes_each_query_connection(monkeypatch, tmp_path):
    db_path = tmp_path / "reader.db"
    writer = SQLiteWriter(db_path)
    writer.write_dataframe("kpi_summary", pd.DataFrame({"metric_name": ["MRR"], "value": [1]}))
    writer.write_dataframe("health_scores", pd.DataFrame({"status": ["Critical"]}))
    writer.write_dataframe(
        "churn_risk_profiles", pd.DataFrame({"risk_band": ["High"], "risk_score": [0.9]})
    )
    writer.write_dataframe("recommendations", pd.DataFrame({"priority_score": [1]}))

    connections = track_connections(monkeypatch)
    reader = SQLiteReader(db_path)

    for query in (
        reader.list_tables,
        lambda: reader.get_table_row_count("kpi_summary"),
        lambda: reader.read_table("kpi_summary"),
        lambda: reader.read_columns("kpi_summary", ["metric_name"]),
        lambda: reader.read_top("kpi_summary", 1),
        reader.get_high_risk_customers,
        reader.get_top_recommendations,
        reader.get_critical_health_scores,
    ):
        before = len(connections)
        query()
        assert len(connections) > before
        assert all(conn.closed for conn in connections)

    with pytest.raises(ValueError, match="Failed to read columns"):
        reader.read_columns("kpi_summary", ["missing_column"])
    assert all(conn.closed for conn in connections)


def test_reader_opens_special_character_path_read_only(tmp_path):
    db_path = tmp_path / "product #1.db"
    writer = SQLiteWriter(db_path)
    writer.write_dataframe("kpi_summary", pd.DataFrame({"metric_name": ["MRR"]}))

    reader = SQLiteReader(db_path)
    assert reader.read_table("kpi_summary")["metric_name"].tolist() == ["MRR"]
    with closing(reader._get_connection()) as conn:
        with pytest.raises(sqlite3.OperationalError, match="readonly database"):
            conn.execute("CREATE TABLE forbidden (value INTEGER)")

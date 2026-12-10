"""Read-only BigQuery MCP server with a query cost cap."""
import json
import os

from google.cloud import bigquery
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("bigquery-readonly")

PROJECT_ID = os.getenv("GCP_PROJECT_ID")
MAX_BYTES = int(os.getenv("BQ_MAX_BYTES_BILLED", 1_000_000_000))
MAX_ROWS = int(os.getenv("BQ_MAX_ROWS", 100))

_client = None


def _adc_file_credentials():
    # Load the gcloud login file directly. This stops google-auth from running
    # "gcloud" as a subprocess, which hangs when this server runs over stdio on Windows.
    path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if not path:
        base = os.getenv("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
        path = os.path.join(base, "gcloud", "application_default_credentials.json")
    if not os.path.isfile(path):
        return None
    try:
        import google.auth
        creds, _ = google.auth.load_credentials_from_file(
            path, scopes=["https://www.googleapis.com/auth/cloud-platform"]
        )
        return creds
    except Exception:
        return None


def get_client() -> bigquery.Client:
    global _client
    if _client is None:
        if not PROJECT_ID:
            raise RuntimeError("GCP_PROJECT_ID is not set")
        _client = bigquery.Client(project=PROJECT_ID, credentials=_adc_file_credentials())
    return _client


@mcp.tool()
def list_datasets(project: str = "bigquery-public-data", limit: int = 50) -> str:
    """List dataset IDs in a GCP project (defaults to the public datasets)."""
    try:
        datasets = []
        for ds in get_client().list_datasets(project=project):
            datasets.append(ds.dataset_id)
            if len(datasets) >= limit:
                break
        return json.dumps(datasets)
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def list_tables(dataset: str, limit: int = 50) -> str:
    """List tables in a dataset. Use the format 'project.dataset'."""
    try:
        tables = []
        for t in get_client().list_tables(dataset):
            tables.append(t.table_id)
            if len(tables) >= limit:
                break
        return json.dumps(tables)
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def describe_table(table: str) -> str:
    """Show schema and row count. Use the format 'project.dataset.table'."""
    try:
        t = get_client().get_table(table)
        return json.dumps(
            {
                "table": table,
                "rows": t.num_rows,
                "size_bytes": t.num_bytes,
                "schema": [
                    {"name": f.name, "type": f.field_type, "mode": f.mode}
                    for f in t.schema
                ],
            },
            default=str,
        )
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def run_query(sql: str) -> str:
    """Run a read-only SELECT query. Capped by bytes billed and row count."""
    try:
        words = sql.strip().split(None, 1)
        first = words[0].upper() if words else ""
        if first not in ("SELECT", "WITH"):
            return f"Blocked: only SELECT queries are allowed (got {first or 'empty'})."

        client = get_client()

        dry = client.query(
            sql,
            job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False),
        )
        if dry.statement_type != "SELECT":
            return f"Blocked: only SELECT is allowed (got {dry.statement_type})."
        if dry.total_bytes_processed > MAX_BYTES:
            return (
                f"Blocked: query would scan {dry.total_bytes_processed:,} bytes, "
                f"above the cap of {MAX_BYTES:,}."
            )

        job = client.query(
            sql,
            job_config=bigquery.QueryJobConfig(maximum_bytes_billed=MAX_BYTES),
        )
        rows = [dict(r) for r in job.result(max_results=MAX_ROWS)]
        return json.dumps(
            {"row_count": len(rows), "rows": rows}, default=str, indent=2
        )
    except Exception as e:
        return f"Error: {e}"


if __name__ == "__main__":
    mcp.run()

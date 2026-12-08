# BigQuery MCP Server (read-only)

An MCP server that lets an LLM explore and query BigQuery safely.

## Tools
- `list_datasets`: list datasets (defaults to `bigquery-public-data`)
- `list_tables`: list tables in a dataset
- `describe_table`: schema, row count, size
- `run_query`: SELECT only, with dry-run cost check, byte cap, and row limit

## Safety
- A dry run rejects anything that is not a SELECT
- Queries above the byte cap (default 1 GB) are blocked before running
- Hard `maximum_bytes_billed` on the real job
- No credentials stored in the repo

## Setup
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
gcloud auth application-default login
export GCP_PROJECT_ID=your-project-id
python test_client.py
```

## Config
| Variable | Default | Meaning |
|---|---|---|
| `GCP_PROJECT_ID` | none | Project used to run jobs |
| `BQ_MAX_BYTES_BILLED` | 1000000000 | Max bytes per query |
| `BQ_MAX_ROWS` | 100 | Max rows returned |

## Use case
Lets analysts query a warehouse through an LLM without risking cost overruns or data changes.

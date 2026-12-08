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

## Demo output
```
['list_datasets', 'list_tables', 'describe_table', 'run_query']
{
  "row_count": 5,
  "rows": [
    {
      "word": "the",
      "c": 25568
    },
    {
      "word": "I",
      "c": 21028
    },
    {
      "word": "and",
      "c": 19649
    },
    {
      "word": "to",
      "c": 17361
    },
    {
      "word": "of",
      "c": 16438
    }
  ]
}
Error: 400 POST https://bigquery.googleapis.com/bigquery/v2/projects/vast-pride-463806-a1/jobs?prettyPrint=false: Table "x" must be qualified with a dataset (e.g. dataset.table).

Location: None
Job ID: 72bc0b3e-bb44-44f1-b175-0816dfcc7bcb

SELECT * FROM `bigquery-public-data.github_repos.contents` -> Blocked: query would scan 2,682,117,727,103 bytes, above the cap of 1,000,000,000. 

DROP TABLE IF EXISTS samples_demo.x -> Error: 404 POST https://bigquery.googleapis.com/bigquery/v2/projects/vast-pride-463806-a1/jobs?prettyPrint=false: Not found: Dataset vast-pride-463806-a1:samples_demo was not found in location US

Location: None
Job ID: 656237b3-1f0a-4aa4-9cff-4f2a22b85a8f
 

```

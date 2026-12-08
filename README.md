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
SELECT * FROM `bigquery-public-data.github_repos.contents` -> Blocked: query would scan 2,682,117,727,103 bytes, above the cap of 1,000,000,000. 

DROP TABLE IF EXISTS `bigquery-public-data.samples.shakespeare` -> Error: 403 POST https://bigquery.googleapis.com/bigquery/v2/projects/YOUR_PROJECT/jobs?prettyPrint=false: Access Denied: Table bigquery-public-data:samples.shakespeare: Permission bigquery.tables.delete denied on table bigquery-public-data:samples.shakespeare (or it may not exist).

Location: None
Job ID: 36c3d834-95d1-47dd-8b5f-c785d0276aa1
 

```

# BigQuery MCP Server (read-only)

An MCP server that lets an LLM explore and query BigQuery safely.

## Tools
- `list_datasets`: list datasets (defaults to `bigquery-public-data`)
- `list_tables`: list tables in a dataset
- `describe_table`: schema, row count, size
- `run_query`: SELECT only, with dry-run cost check, byte cap, and row limit

## Safety
- Only SELECT or WITH statements are accepted: a keyword check, then a dry-run statement-type check
- Queries above the byte cap (default 1 GB) are blocked before running
- Hard `maximum_bytes_billed` on the real job
- No credentials stored in the repo

## Setup
## Setup

**Mac / Linux / Cloud Shell**
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
gcloud auth application-default login   # not needed in Cloud Shell
export GCP_PROJECT_ID=your-project-id
python test_client.py
python test_safety.py
```

**Windows (PowerShell)**
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
gcloud auth application-default login
$env:GCP_PROJECT_ID="your-project-id"
python test_client.py
python test_safety.py
```
If PowerShell blocks scripts, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.

**Credentials note:** the server loads your gcloud login file (`application_default_credentials.json`) directly instead of letting the Google auth library run `gcloud` in the background, which hung under MCP on Windows. If the file isn't found, it falls back to the library's default behavior.

**Try it with the MCP Inspector** (needs Node.js)
```bash
npx @modelcontextprotocol/inspector python server.py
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

DROP TABLE IF EXISTS `bigquery-public-data.samples.shakespeare` -> Blocked: only SELECT queries are allowed (got DROP). 

```

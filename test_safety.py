import asyncio
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params = StdioServerParameters(
        command="python", args=["server.py"], env=dict(os.environ)
    )
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            for sql in [
                "SELECT * FROM `bigquery-public-data.github_repos.contents`",
                "DROP TABLE IF EXISTS `bigquery-public-data.samples.shakespeare`",
            ]:
                res = await s.call_tool("run_query", {"sql": sql})
                print(sql, "->", res.content[0].text, "\n")
asyncio.run(main())

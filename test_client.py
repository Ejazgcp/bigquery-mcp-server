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
            print([t.name for t in (await s.list_tools()).tools])
            q = "SELECT word, SUM(word_count) c FROM `bigquery-public-data.samples.shakespeare` GROUP BY word ORDER BY c DESC LIMIT 5"
            print((await s.call_tool("run_query", {"sql": q})).content[0].text)
            print((await s.call_tool("run_query", {"sql": "DROP TABLE x"})).content[0].text)
asyncio.run(main())

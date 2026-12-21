#With AsyncClient and asyncio.gather()
import asyncio

import httpx


async def main():

    async with httpx.AsyncClient() as client: #httpx.AsyncClient() allows you to send HTTP requests asynchronously.

        results = await asyncio.gather(
            client.get("https://httpbin.org/delay/2"),
            client.get("https://httpbin.org/delay/2"),
            client.get("https://api.github.com"),
        )

        for response in results:
            print(response.status_code)
            print(response.json())

asyncio.run(main())
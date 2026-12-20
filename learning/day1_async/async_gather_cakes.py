import asyncio
import time


async def bake_cake(n):
    print(f"Cake {n} is baking")
    await asyncio.sleep(2)
    print(f"Cake {n} is ready")
    await asyncio.sleep(2)
    print(f"Cake {n} is going to the table")


async def main():
    start = time.perf_counter()
    await asyncio.gather(
        bake_cake(1),
        bake_cake(2)
    )
    
    print(f"All together: {time.perf_counter() - start:.1f} seconds")
asyncio.run(main())    
import asyncio
import time
import httpx

BASE = "http://127.0.0.1:8000"
N = 20
REPEATS = 3
ENDPOINTS = ["async-direct", "sync-def", "async-threadpool", "async-process"]


async def hit(client, url):
    start = time.perf_counter()
    await client.get(url)
    return time.perf_counter() - start


async def health_probe(client, results):
    while True:
        start = time.perf_counter()
        await client.get(f"{BASE}/health")
        results.append(time.perf_counter() - start)
        await asyncio.sleep(0.01)


async def measure_endpoint(client, endpoint):
    url = f"{BASE}/{endpoint}"
    health_times = []
    probe = asyncio.create_task(health_probe(client, health_times))

    start = time.perf_counter()
    tasks = [hit(client, url) for _ in range(N)]
    times = await asyncio.gather(*tasks)
    total = time.perf_counter() - start

    probe.cancel()
    times_sorted = sorted(times)
    health_sorted = sorted(health_times)

    return {
        "total": total,
        "rps": N / total,
        "p50": times_sorted[len(times_sorted) // 2],
        "max": max(times),
        "health_p50": health_sorted[len(health_sorted) // 2] if health_sorted else float("nan"),
        "health_max": max(health_times) if health_times else float("nan"),
    }


async def main():
    async with httpx.AsyncClient(timeout=60) as client:
        # прогрев: по одному запросу на каждый эндпоинт
        print("Прогрев...")
        for endpoint in ENDPOINTS:
            await client.get(f"{BASE}/{endpoint}")
            await client.get(f"{BASE}/health")
        print("Прогрев завершён.\n")

        for endpoint in ENDPOINTS:
            runs = []
            for _ in range(REPEATS):
                runs.append(await measure_endpoint(client, endpoint))

            avg = {k: sum(r[k] for r in runs) / len(runs) for k in runs[0]}

            print(f"=== {endpoint} (avg of {REPEATS}) ===")
            print(f"total     : {avg['total']:.2f} s")
            print(f"RPS       : {avg['rps']:.1f}")
            print(f"p50       : {avg['p50']:.2f} s")
            print(f"max       : {avg['max']:.2f} s")
            print(f"health p50: {avg['health_p50']:.2f} s")
            print(f"health max: {avg['health_max']:.2f} s")
            print()


if __name__ == "__main__":
    asyncio.run(main())
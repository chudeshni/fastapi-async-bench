import hashlib
import asyncio
from concurrent.futures import ProcessPoolExecutor

from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool

app = FastAPI()
pool = ProcessPoolExecutor(max_workers=4)


def cpu_work():
    hashlib.pbkdf2_hmac("sha256", b"password", b"salt", 600_000)
    return {"ok": True}


@app.get("/health")
async def health():
    return {"status": "alive"}


@app.get("/async-direct")
async def async_direct():
    return cpu_work()


@app.get("/sync-def")
def sync_def():
    return cpu_work()


@app.get("/async-process")
async def async_process():
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(pool, cpu_work)

@app.get("/async-threadpool")
async def async_threadpool():
    return await run_in_threadpool(cpu_work)
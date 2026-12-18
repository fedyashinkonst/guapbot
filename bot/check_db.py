"""Non-destructive startup/connection check; creates missing tables."""
import asyncio

from sqlalchemy import text

from bot.db import close_db, describe_backend, engine, init_db


async def check() -> None:
    try:
        await init_db(retries=1)
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
            for table in ("users", "assignments"):
                result = await conn.execute(text(f"SELECT count(*) FROM {table}"))
                print(f"{table}: {result.scalar_one()}")
        print(f"OK: {describe_backend()}")
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(check())

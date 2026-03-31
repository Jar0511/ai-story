from sqlalchemy import text

from app.db.session import engine


async def check_database_connection() -> dict[str, str]:
    async with engine.connect() as connection:
        result = await connection.execute(text("SELECT 1"))
        value = result.scalar_one()

    return {
        "status": "ok" if value == 1 else "error",
        "database": "postgresql",
    }

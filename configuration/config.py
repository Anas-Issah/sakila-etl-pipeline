import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from psycopg_pool import AsyncConnectionPool

from exceptions.database_exception import (
    DatabaseInitializationError,
    WrongEnvironmentVariableName,
)

load_dotenv()


class DatabaseManager:
    def __init__(self, db_name):
        self.pool: AsyncConnectionPool | None = None
        self.db_name = db_name
        self.env_variables = {}

    async def init_database(self):

        DB_HOST = os.getenv("DB_HOST", None)
        DB_PASSWORD = os.getenv("DB_PASSWORD", None)
        DB_USER = os.getenv("DB_USER", None)
        DB_PORT = os.getenv("DB_PORT", None)

        self.env_variables = {
            "DB_HOST": DB_HOST,
            "DB_PASSWORD": DB_PASSWORD,
            "DB_USER": DB_USER,
            "DB_PORT": DB_PORT,
            "DB_NAME": self.db_name,
        }

        if None in self.env_variables.values():
            for key in self.env_variables:
                if self.env_variables[key] == None:
                    raise WrongEnvironmentVariableName(
                        f"Wrong environment variable name:{key}"
                    )

        self.pool = AsyncConnectionPool(
            f"dbname={self.db_name} user={DB_USER} host={DB_HOST} password={DB_PASSWORD} port={DB_PORT}",
            min_size=5,
            max_size=10,
            open=False,
        )

        await self.pool.open()

    async def close_database(self):
        if self.pool:
            await self.pool.close()

    @asynccontextmanager
    async def get_db(self):
        if self.pool is None:
            raise DatabaseInitializationError("Database pool is not initialized")

        async with self.pool.connection() as conn:
            yield conn

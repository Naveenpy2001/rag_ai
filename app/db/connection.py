import asyncpg

from pgvector.asyncpg import register_vector


async def create_db_pool(
    database_url: str,
) -> asyncpg.Pool:

    async def init_connection(
        connection: asyncpg.Connection,
    ) -> None:

        await register_vector(connection)

    return await asyncpg.create_pool(
        dsn=database_url,
        min_size=2,
        max_size=10,
        init=init_connection,
        command_timeout=60,
    )
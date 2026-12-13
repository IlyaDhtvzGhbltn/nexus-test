import logging

from tortoise import Tortoise

logger = logging.getLogger(__name__)

# generate_schemas создаёт только отсутствующие таблицы и не меняет существующие.
# Новые колонки перечисляются здесь и добавляются при старте, если их ещё нет.
_COLUMN_PATCHES = [
    ("users", "phone", "VARCHAR(32)"),
]


async def apply_schema_patches() -> None:
    conn = Tortoise.get_connection("default")
    for table, column, ddl_type in _COLUMN_PATCHES:
        if conn.capabilities.dialect == "postgres":
            rows = await conn.execute_query_dict(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_name = $1 AND column_name = $2",
                [table, column],
            )
        else:
            rows = [
                r for r in await conn.execute_query_dict(f"PRAGMA table_info({table})")
                if r["name"] == column
            ]
        if rows:
            continue
        await conn.execute_script(f"ALTER TABLE {table} ADD COLUMN {column} {ddl_type}")
        logger.info("Schema patch applied: %s.%s", table, column)

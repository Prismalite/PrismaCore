import asyncio
import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

async def query(table, filters, columns):
    """Supabase query matching the abstraction layer — returns a list of dicts."""
    def _blocking():
        col_str = ", ".join(columns) if columns else "*"

        q = supabase.table(table).select(col_str)

        if filters:
            for column, value in filters.items():
                q = q.eq(column, value)

        result = q.execute()
        return result.data  # list of dicts
    return await asyncio.to_thread(_blocking)

async def upsert(table, data):
    """Supabase upsert — Supabase handles PK conflict resolution automatically."""
    def _blocking(): return (
        supabase.table(table)
        .upsert(data)
        .execute()
    )
    return await asyncio.to_thread(_blocking)
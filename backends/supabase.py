import asyncio
import os
from supabase import create_client, Client

_client: Client | None = None

def connect():
    """Create the Supabase client from the environment."""
    global _client
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError("Set SUPABASE_URL and SUPABASE_KEY to use Supabase")
    _client = create_client(url, key)

async def query(table, filters, columns, order = None, limit = None):
    """Supabase query matching the abstraction layer — returns a list of dicts."""
    def _blocking():
        col_str = ", ".join(columns) if columns else "*"

        q = _client.table(table).select(col_str)

        if filters:
            for column, value in filters.items():
                q = q.eq(column, value)
        if order:
            _oc, _od = order
            q.order(_oc,desc=_od)
        if limit is not None:
            q = q.limit(limit)
        result = q.execute()
        return result.data  # list of dicts
    return await asyncio.to_thread(_blocking)

async def upsert(table, data):
    """Supabase upsert — Supabase handles PK conflict resolution automatically."""
    def _blocking(): return (
        _client.table(table)
        .upsert(data)
        .execute()
    )
    return await asyncio.to_thread(_blocking)
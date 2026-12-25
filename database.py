import os
import importlib
from dotenv import load_dotenv, find_dotenv

_db = None

def connect():
    """Dynamically imports a 'backends.sqlite' or 'backends.supabase' style module on connect."""
    global _db
    if _db is None:
        load_dotenv(find_dotenv(usecwd=True))  # the app's .env, not the core's
        name = os.getenv("DB_BACKEND")
        if not name:
            raise RuntimeError("DB_BACKEND is not set")
        module = importlib.import_module(f".backends.{name}", package=__package__)
        module.connect()
        _db = module
    return _db

def fetch(table: str):
    """Retrieve a list of dicts from your set database."""
    class QueryBuilder:
        """A translator/command chainer for the fetch function."""
        def __init__(self):
            # QueryBuilder contains;
            self._table = table # a table inherited from the outer scope
            self._columns = None # a column/columns- the SELECT
            self._filters = {} # filters to exclude cells- the WHERE
            self._order = None # Order of the query returned
            self._limit = None # The maximum rows returned

        def select(self, *columns: str): # *columns means multiple (strings in this case) can be passed as a tuple
            self._columns = list(columns) # converts the passed args to a list
            return self # returns an updated version of QueryBuilder with the columns

        def where(self, **kwargs): # **kwargs means multiple args can be passed as a dict
            self._filters.update(kwargs) # update works just like it does in a database, but for python dicts
            return self # returns an updated version of QueryBuilder with the columns

        def order(self, column, desc= False): # the column to order and if its descending or not
            self._order = column, desc
            return self

        def limit(self, n): # the amount of rows to return 
            self._limit = n
            return self

        async def execute(self):
            return await _db.query(self._table, self._filters, self._columns, self._order, self._limit) # sends the translated args to the database- query() MUST exist in the backend chosen.
    return QueryBuilder()

def write(table: str):
    """Insert or update a row in your set database."""
    class UpsertBuilder:
        """A translator/command chainer for the write function."""
        def __init__(self):
            self._table = table  # the table to upsert to e.g. "user_data", inherited from outer scope.
            self._data = {}  # the data to insert/update

        def data(self, **kwargs):  # **kwargs converts keyword args to a dict
            self._data = kwargs # does not need the update() in QueryBuilder as it is not
            return self  # returns self so .execute() can be chained

        async def execute(self):
            return await _db.upsert(self._table, self._data)  # upsert() MUST exist in the backend chosen
    return UpsertBuilder()
import aiohttp

class GeoguessrClient:
    def __init__(self, ncfa: str):
        self._ncfa = ncfa
        self._session: aiohttp.ClientSession | None = None

    async def start(self):
        self._session = aiohttp.ClientSession(
            headers={"Cookie": f"_ncfa={self._ncfa}"}
        )

    async def close(self):
        if self._session:
            await self._session.close()
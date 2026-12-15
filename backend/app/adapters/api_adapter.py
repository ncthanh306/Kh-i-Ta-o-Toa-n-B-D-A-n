import httpx
from app.core.security import validate_safe_url

class OpenDataAdapter:
    def __init__(self, url: str):
        self.url = url

    async def test_connection(self) -> tuple[bool, str]:
        ok, msg = validate_safe_url(self.url)
        if not ok:
            return False, msg
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                r = await client.get(self.url, headers={"User-Agent": "Mozilla/5.0"})
                return (r.status_code == 200), f"HTTP {r.status_code}"
        except Exception as e:
            return False, str(e)

    async def fetch_and_parse(self) -> list[dict]:
        ok, msg = validate_safe_url(self.url)
        if not ok:
            raise ValueError(msg)
        async with httpx.AsyncClient(timeout=15.0) as client:
            r = await client.get(self.url, headers={"User-Agent": "Mozilla/5.0"})
            r.raise_for_status()
            data = r.json()
        if "binance.com" in self.url:
            return [{"timestamp": int(x[0]) // 1000, "open": float(x[1]), "high": float(x[2]), "low": float(x[3]), "close": float(x[4]), "volume": float(x[5])} for x in data]
        if "yahoo.com" in self.url:
            res = data["chart"]["result"][0]
            q = res["indicators"]["quote"][0]
            return [{"timestamp": int(ts), "open": float(q["open"][i]), "high": float(q["high"][i]), "low": float(q["low"][i]), "close": float(q["close"][i]), "volume": float(q["volume"][i] or 0)} for i, ts in enumerate(res["timestamp"]) if q["open"][i] is not None]
        if isinstance(data, list):
            return data
        raise ValueError("Chua ho tro dinh dang JSON tu URL nay.")

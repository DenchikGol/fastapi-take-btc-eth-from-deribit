import asyncio
import logging
import time

import aiohttp
from aiohttp import ClientSession, ClientTimeout

from src.apps.deribit.enums import DeribitAPIMethods

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class APIDeribit:
    def __init__(
        self,
        base_url: str = "https://www.deribit.com/api/v2",
        test_url: str = "https://test.deribit.com/api/v2",
        methods: type[DeribitAPIMethods] = DeribitAPIMethods,
    ) -> None:
        self.base_url = base_url
        self.test_url = test_url
        self.methods = methods

    async def get_index_price(
        self,
        session: ClientSession,
        currency: str,
        request_id: int | None = None,
    ) -> float:

        if request_id is None:
            request_id = int(time.time() * 1000)

        url = f"{self.base_url}/{self.methods.GET_INDEX_PRICE.value}"
        payload = {
            "jsonrpc": "2.0",
            "method": self.methods.GET_INDEX_PRICE.value,
            "params": {"index_name": currency},
            "id": request_id,
        }

        try:
            async with session.post(url, json=payload) as resp:
                resp.raise_for_status()
                data = await resp.json()

                logger.debug(f"Response for {currency}: {data}")

                if "error" in data:
                    error_info = data["error"]
                    raise Exception(
                        f"API error: {error_info.get('message')} "
                        f"(code: {error_info.get('code')})"
                    )

                result = data.get("result")
                if result is None:
                    raise Exception("Missing 'result' field in response")

                index_price = result.get("index_price")
                if index_price is None:
                    raise Exception("Missing 'index_price' in result")

                return float(index_price)

        except asyncio.TimeoutError:
            logger.error(f"Timeout while fetching {currency}")
            raise
        except aiohttp.ClientError as e:
            logger.error(f"HTTP error for {currency}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error for {currency}: {e}")
            raise


async def check_connection():
    connector = aiohttp.TCPConnector(limit=10, ttl_dns_cache=300)
    async with ClientSession(
        connector=connector, timeout=ClientTimeout(total=30, connect=5)
    ) as session:
        currencies = DeribitAPIMethods.CURRENCIES.value
        api = APIDeribit()
        tasks = [api.get_index_price(session, curr) for curr in currencies]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        for curr, res in zip(currencies, results):
            if isinstance(res, Exception):
                logger.error(f"Failed to get {curr}: {res}")
            else:
                logger.info(f"Index price for {curr}: {res}")


if __name__ == "__main__":
    asyncio.run(check_connection())

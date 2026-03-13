import asyncio
import logging

from aiohttp import ClientSession, ClientTimeout

from src.apps.deribit.schemas import CurrencySchema
from src.apps.deribit.service import AppService
from src.apps.deribit.take_info import APIDeribit
from src.config.celery_config import celery_app
from src.database.core.db_dependency import DBDependency

logger = logging.getLogger(__name__)


def run_async(coro):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(bind=True, max_retries=3)
def fetch_index_price(self, currency: str):
    logger.info(f"Starting fetch for {currency}")

    async def _fetch_and_save():
        celery_db_engine = DBDependency()
        async with ClientSession(timeout=ClientTimeout(total=30)) as session:
            api = APIDeribit()
            price = await api.get_index_price(session, currency)

        async with celery_db_engine.db_session() as db_session:
            service = AppService(db_session)
            await service.save_ticker_to_db(
                CurrencySchema(ticker=currency, price=price)
            )
        await celery_db_engine.close()
        return {currency: price}

    try:
        result = run_async(_fetch_and_save())
        logger.info(f"Successfully fetched and saved {currency}: {result}")
        return result
    except Exception as exc:
        logger.error(f"Failed to fetch {currency}: {exc}")
        raise self.retry(exc=exc, countdown=60)

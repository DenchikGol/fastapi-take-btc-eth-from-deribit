import logging

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.apps.deribit.schemas import CurrencySchema
from src.database.models.currency import Currency

logger = logging.getLogger(__name__)


class AppService:
    def __init__(self, session: AsyncSession, model: type[Currency] = Currency):
        self.session = session
        self.model = model

    async def get_all_by_ticker(self, ticker: str) -> list[CurrencySchema]:
        query = select(self.model).filter(self.model.ticker == ticker)

        try:
            result = await self.session.execute(query)
        except Exception as e:
            logger.error(f"Database error: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )
        data = result.scalars().all()

        if not data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ticker '{ticker}' not found",
            )

        return [CurrencySchema.model_validate(c) for c in data]

    async def get_last_ticker(self, ticker: str) -> CurrencySchema:
        response = await self._get_ordered_tickers(ticker=ticker, limit=1)
        return response[0]

    async def get_tickers_by_order(self, ticker: str) -> list[CurrencySchema]:
        return await self._get_ordered_tickers(ticker=ticker)

    async def save_ticker_to_db(self, data: CurrencySchema) -> None:
        logger.info(f"Starting writing new ticker to DB: {data.ticker}")

        new_ticker = self.model(ticker=data.ticker, price=data.price)
        self.session.add(new_ticker)

        try:
            await self.session.commit()
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Database error: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )
        else:
            logger.info(f"New ticker {data.ticker} created successfully.")

    async def _get_ordered_tickers(
        self,
        ticker: str,
        limit: int | None = None,
    ) -> list[CurrencySchema]:
        query = (
            select(self.model)
            .where(self.model.ticker == ticker)
            .order_by(self.model.created_at.desc())
        )
        if limit is not None:
            query = query.limit(limit)

        try:
            result = await self.session.execute(query)
        except Exception as e:
            logger.error(f"Database error: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error",
            )

        currencies = result.scalars().all()
        if not currencies:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ticker '{ticker}' not found",
            )

        return [CurrencySchema.model_validate(c) for c in currencies]

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.apps.deribit.schemas import CurrencySchema
from src.apps.deribit.service import AppService
from src.database.core.dependencies import get_db_session

deribit_router = APIRouter(prefix="/deribit")


@deribit_router.get(
    "/{ticker}/last",
    response_model=CurrencySchema,
    status_code=status.HTTP_200_OK,
)
async def get_last_ticker(
    ticker: str,
    session: AsyncSession = Depends(get_db_session),
):
    service = AppService(session)
    return await service.get_last_ticker(ticker)


@deribit_router.get(
    "/{ticker}/all",
    response_model=list[CurrencySchema],
    status_code=status.HTTP_200_OK,
)
async def get_all_currencies(
    ticker: str,
    session: AsyncSession = Depends(get_db_session),
):
    service = AppService(session)
    return await service.get_all_by_ticker(ticker)


@deribit_router.get(
    "/{ticker}/all/ordered",
    response_model=list[CurrencySchema],
    status_code=status.HTTP_200_OK,
)
async def get_all_currencies_by_order(
    ticker: str,
    session: AsyncSession = Depends(get_db_session),
):
    service = AppService(session)
    return await service.get_tickers_by_order(ticker)

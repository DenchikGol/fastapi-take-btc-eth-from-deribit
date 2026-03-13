from pydantic import BaseModel, ConfigDict


class CurrencySchema(BaseModel):
    ticker: str
    price: float

    model_config = ConfigDict(from_attributes=True)

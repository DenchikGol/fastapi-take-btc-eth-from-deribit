from enum import Enum


class DeribitAPIMethods(Enum):
    GET_INDEX_PRICE = "public/get_index_price"
    CURRENCIES = ["btc_usd", "eth_usd"]

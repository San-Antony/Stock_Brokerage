from enum import Enum

class Side(str, Enum):
    BUY = 'BUY'
    SELL = 'SELL'

class Product(str, Enum):
    DELIVERY = 'DELIVERY'
    INTRADAY = 'INTRADAY'

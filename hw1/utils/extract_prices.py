from typing import List
from models.product import Product

def extract_prices(products: List[Product]) -> List[float]:
    return [p.get_price() for p in products]
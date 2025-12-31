from typing import Union


class Product:
    def __init__(self, name: str, category: str, price: Union[int, float]):
        self.name = name
        self.category = category
        self.price = price
        self.sale = 0  # скидка в процентах

    def edit_category(self, new_category: str) -> None:
        self.category = new_category

    def edit_price(self, new_price: Union[int, float]) -> None:
        self.price = new_price

    def set_sale(self, sale: int) -> None:
        self.sale = sale

    def cancel_sale(self) -> None:
        self.sale = 0

    def get_price(self) -> float:
        # price - (price * sale/100)
        return self.price * (1 - self.sale / 100)

    def __repr__(self) -> str:
        return (
            f"Product(name='{self.name}', category='{self.category}', "
            f"price={self.price}, sale={self.sale}%)"
        )
class Product:
    """Простий клас для представлення товару (як у каталозі python_cortege)."""

    PREMIUM_FROM = 5000  # ціна, з якої товар вважається преміальним

    def __init__(self, name, price, discount, category, image):
        self.name = name
        self.price = price
        self.discount = discount
        self.category = category
        self.image = image  # шлях відносно static/

    @property
    def final_price(self):
        """Кінцева ціна з урахуванням знижки."""
        return round(self.price * (1 - self.discount / 100), 2)

    @property
    def is_premium(self):
        return self.price > self.PREMIUM_FROM


# Статичний список товарів: без бази даних, лише об'єкти у пам'яті.
PRODUCTS = [
    Product("Бездротові навушники", 2499, 15, "Гаджети", "img/products/headphones.svg"),
    Product("Портативна колонка", 1899, 10, "Гаджети", "img/products/speaker.svg"),
    Product("Захисний чохол", 499, 0, "Аксесуари", "img/products/case.svg"),
    Product("USB-C кабель", 299, 5, "Аксесуари", "img/products/cable.svg"),
    Product("Ігровий ноутбук", 58999, 10, "Гаджети", "img/products/laptop.svg"),
    Product("Бездротова миша", 1299, 0, "Периферія", "img/products/mouse.svg"),
]

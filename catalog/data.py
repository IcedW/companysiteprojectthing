class Category:
    """Категорія товарів (користувацький клас)."""

    def __init__(self, slug, name, description):
        self.slug = slug
        self.name = name
        self.description = description

    def __str__(self):
        return self.name


CATEGORIES = [
    Category("gadgets", "Гаджети", "Навушники, колонки та ноутбуки для роботи й розваг."),
    Category("peripherals", "Периферія", "Монітори, клавіатури та миші для комфортного робочого місця."),
    Category("accessories", "Аксесуари", "Чохли, кабелі та зарядні пристрої на кожен день."),
]
_CATEGORY_NAMES = {c.slug: c.name for c in CATEGORIES}


class Product:
    """Товар каталогу (на основі класу з проєкту python_cortege)."""

    PREMIUM_FROM = 5000  # з цієї ціни товар вважається преміальним

    def __init__(self, slug, name, price, discount, category, description, specs):
        self.slug = slug
        self.name = name
        self.price = price
        self.discount = discount
        self.category = category  # slug категорії
        self.description = description
        self.specs = specs  # список пар (назва, значення)
        self.image = f"catalog/img/products/{slug}.svg"  # шлях відносно static/

    @property
    def category_name(self):
        return _CATEGORY_NAMES[self.category]

    @property
    def final_price(self):
        return round(self.price * (1 - self.discount / 100), 2)

    @property
    def saving(self):
        """Скільки гривень економить знижка."""
        return round(self.price - self.final_price, 2)

    @property
    def is_premium(self):
        return self.price > self.PREMIUM_FROM


PRODUCTS = [
    Product("headphones", "Бездротові навушники", 2499, 15, "gadgets",
            "Легкі накладні навушники з активним шумозаглушенням і довгою автономною роботою.",
            [("Підключення", "Bluetooth 5.3"), ("Автономність", "до 30 годин"), ("Вага", "250 г")]),
    Product("laptop", "Ігровий ноутбук", 58999, 10, "gadgets",
            "Потужний ноутбук для ігор і роботи з графікою: швидкий екран та ефективне охолодження.",
            [("Екран", "16 дюймів, 165 Гц"), ("Пам’ять", "32 ГБ ОЗП, 1 ТБ SSD"), ("Вага", "2,3 кг")]),
    Product("speaker", "Портативна колонка", 1899, 10, "gadgets",
            "Компактна колонка з насиченим звуком і захистом від води — бере з собою будь-куди.",
            [("Потужність", "20 Вт"), ("Захист", "IP67"), ("Автономність", "до 12 годин")]),
    Product("monitor", "Монітор 27 дюймів", 8999, 12, "peripherals",
            "Монітор із точною передачею кольорів для роботи, дизайну та дозвілля.",
            [("Роздільність", "2560×1440"), ("Матриця", "IPS"), ("Частота", "144 Гц")]),
    Product("case", "Захисний чохол", 499, 0, "accessories",
            "Міцний чохол, що захищає смартфон від падінь і подряпин.",
            [("Матеріал", "силікон і полікарбонат"), ("Сумісність", "екрани 6,1 дюйма"), ("Колір", "чорний")]),
    Product("keyboard", "Механічна клавіатура", 3200, 0, "peripherals",
            "Механічна клавіатура зі змінними перемикачами та налаштовуваною підсвіткою.",
            [("Перемикачі", "лінійні"), ("Підсвітка", "RGB"), ("Підключення", "USB-C, Bluetooth")]),
    Product("cable", "USB-C кабель", 299, 5, "accessories",
            "Міцний кабель у нейлоновому обплетенні для зарядки та передавання даних.",
            [("Довжина", "1,5 м"), ("Потужність", "до 100 Вт"), ("Швидкість даних", "480 Мбіт/с")]),
    Product("mouse", "Бездротова миша", 1299, 0, "peripherals",
            "Ергономічна бездротова миша з тихими кнопками та довгою автономністю.",
            [("Сенсор", "4000 DPI"), ("Автономність", "до 12 місяців"), ("Підключення", "2,4 ГГц, Bluetooth")]),
    Product("charger", "Зарядний пристрій 65 Вт", 899, 20, "accessories",
            "Компактний зарядний пристрій, що живить ноутбук і смартфон одночасно.",
            [("Потужність", "65 Вт"), ("Порти", "2×USB-C, 1×USB-A"), ("Технологія", "GaN")]),
]

# Статичний контент (опис, характеристики, зображення) для товарів із відомим slug.
BY_SLUG = {p.slug: p for p in PRODUCTS}

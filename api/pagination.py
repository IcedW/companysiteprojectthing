from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """Однакова пагінація для всіх колекцій: ?page=2&page_size=10.

    За замовчуванням 25 елементів на сторінці, не більше 25 — як і в HTML-каталозі.
    Відповідь: {"count": 112, "next": ..., "previous": ..., "results": [...]}.
    """

    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 25

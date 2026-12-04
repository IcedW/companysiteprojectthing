from django.templatetags.static import static
from rest_framework import serializers
from rest_framework.reverse import reverse

from catalog.models import Category, Product
from company_site.models import Complaint, Employee
from news.models import NewsArticle


class CategorySerializer(serializers.ModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name="api:category-detail", lookup_field="slug")
    products_count = serializers.IntegerField(read_only=True)  # з annotate() у ViewSet
    products_url = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["url", "slug", "name", "description", "sort_order", "products_count", "products_url"]

    def get_products_url(self, obj):
        return reverse("api:category-products", kwargs={"slug": obj.slug}, request=self.context.get("request"))


class ProductSerializer(serializers.ModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name="api:product-detail", lookup_field="slug")
    category = serializers.SlugRelatedField(slug_field="slug", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    final_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    is_premium = serializers.BooleanField(read_only=True)
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ["url", "slug", "name", "category", "category_name", "price", "discount",
                  "final_price", "is_premium", "image_url"]

    def get_image_url(self, obj):
        request = self.context.get("request")
        path = static(obj.image)
        return request.build_absolute_uri(path) if request else path


class ProductDetailSerializer(ProductSerializer):
    """Повна картка товару: додає опис, характеристики та розмір знижки у гривнях."""

    description = serializers.CharField(read_only=True)
    saving = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    specs = serializers.SerializerMethodField()

    class Meta(ProductSerializer.Meta):
        fields = ProductSerializer.Meta.fields + ["saving", "description", "specs"]

    def get_specs(self, obj):
        return [{"name": name, "value": value} for name, value in obj.specs]


class NewsSerializer(serializers.ModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name="api:news-detail")
    category_name = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = NewsArticle
        fields = ["url", "id", "title", "category", "category_name", "text", "published_at", "is_featured"]


class EmployeeSerializer(serializers.ModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name="api:employee-detail", lookup_field="slug")
    tenure = serializers.IntegerField(read_only=True)

    class Meta:
        model = Employee
        fields = ["url", "slug", "full_name", "position", "hired_year", "tenure", "bio"]


class ComplaintSerializer(serializers.ModelSerializer):
    """Приймає скаргу. Якщо поле product порожнє — це скарга на послугу."""

    product = serializers.SlugRelatedField(
        slug_field="slug", queryset=Product.objects.all(), required=False, allow_null=True,
        help_text="slug товару, наприклад laptop; не вказуйте, якщо скарга на послугу",
    )

    class Meta:
        model = Complaint
        fields = ["id", "product", "full_name", "email", "description", "created_at"]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {"description": {"min_length": 10}}

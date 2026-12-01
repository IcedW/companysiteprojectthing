from django import forms

from catalog.models import Category, Product
from company_site.models import Complaint, Employee
from news.models import NewsArticle


class StyledModelForm(forms.ModelForm):
    """Додає CSS-клас до всіх полів, щоб вони виглядали однаково в панелі."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if not isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "input"


class CategoryForm(StyledModelForm):
    class Meta:
        model = Category
        fields = ["name", "slug", "description", "sort_order"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3}),
                   "slug": forms.TextInput(attrs={"placeholder": "gadgets"})}


class ProductForm(StyledModelForm):
    class Meta:
        model = Product
        fields = ["category", "name", "slug", "price", "discount"]
        widgets = {"price": forms.NumberInput(attrs={"step": "0.01", "min": "0"}),
                   "discount": forms.NumberInput(attrs={"min": "0", "max": "100"}),
                   "slug": forms.TextInput(attrs={"placeholder": "laptop"})}


class NewsForm(StyledModelForm):
    class Meta:
        model = NewsArticle
        fields = ["title", "category", "text", "published_at", "is_featured"]
        widgets = {"text": forms.Textarea(attrs={"rows": 4}),
                   "published_at": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}


class EmployeeForm(StyledModelForm):
    class Meta:
        model = Employee
        fields = ["full_name", "slug", "position", "hired_year", "bio"]
        widgets = {"bio": forms.Textarea(attrs={"rows": 3}),
                   "slug": forms.TextInput(attrs={"placeholder": "kovalenko"})}


class ComplaintForm(StyledModelForm):
    class Meta:
        model = Complaint
        fields = ["product", "full_name", "email", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

from django.shortcuts import render
from django.db.models import Prefetch
from .models import Category

def category_list(request):
    categories = Category.objects.filter(is_active=True, parent__isnull=True).prefetch_related(Prefetch("children", queryset=Category.objects.filter(is_active=True)))
    return render(request, "catalog/categories.html", {"categories": categories})

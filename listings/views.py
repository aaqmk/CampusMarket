from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from .models import Listing, ListingImage
from .forms import ListingForm, ListingImageForm
from catalog.models import Category

def attach_uploaded_images(listing, files, request):
    uploaded = files.getlist("images")
    if len(uploaded) > 5:
        messages.error(request, "Можно загрузить не более пяти фотографий за раз.")
        return
    for uploaded_file in uploaded:
        image_form = ListingImageForm(data={}, files={"image": uploaded_file})
        if image_form.is_valid():
            photo = image_form.save(commit=False)
            photo.listing = listing
            photo.save()
        else:
            messages.error(request, f"Файл «{uploaded_file.name}» не является допустимым изображением.")

def listing_list(request):
    listings = Listing.objects.filter(status=Listing.Status.ACTIVE, user__email_verified=True).select_related("user", "category")
    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "").strip()
    if query:
        listings = listings.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category_id.isdigit():
        listings = listings.filter(category_id=int(category_id))
    deal_type = request.GET.get("deal_type", "").strip()
    if deal_type in dict(Listing.DealType.choices):
        listings = listings.filter(deal_type=deal_type)
    return render(request, "listings/list.html", {
        "listings": listings,
        "query": query,
        "categories": Category.objects.filter(is_active=True),
        "selected_category": category_id,
        "selected_deal_type": deal_type,
    })

def listing_detail(request, pk):
    listing = get_object_or_404(Listing.objects.select_related("user", "category").prefetch_related("images"), pk=pk)
    if listing.status != Listing.Status.ACTIVE and (not request.user.is_authenticated or request.user != listing.user):
        from django.http import Http404
        raise Http404
    return render(request, "listings/detail.html", {"listing": listing})

@login_required
def listing_create(request):
    if not request.user.email_verified and not request.user.is_superuser:
        messages.error(request, "Подтвердите электронную почту, чтобы размещать объявления.")
        return redirect("listings:list")
    if request.method == "POST":
        form = ListingForm(request.POST)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.user = request.user
            listing.save()
            attach_uploaded_images(listing, request.FILES, request)
            messages.success(request, "Объявление опубликовано.")
            return redirect("listings:detail", pk=listing.pk)
    else:
        form = ListingForm()
    return render(request, "listings/form.html", {"form": form, "page_title": "Новое объявление"})

@login_required
def listing_edit(request, pk):
    listing = get_object_or_404(Listing, pk=pk, user=request.user)
    if request.method == "POST":
        form = ListingForm(request.POST, instance=listing)
        if form.is_valid():
            form.save()
            attach_uploaded_images(listing, request.FILES, request)
            messages.success(request, "Объявление обновлено.")
            return redirect("listings:detail", pk=listing.pk)
    else:
        form = ListingForm(instance=listing)
    return render(request, "listings/form.html", {"form": form, "page_title": "Редактировать объявление"})

@login_required
def my_listings(request):
    listings = Listing.objects.filter(user=request.user).select_related("category")
    return render(request, "listings/my_listings.html", {"listings": listings})


@login_required
def listing_status(request, pk, status):
    if request.method != "POST":
        return redirect("listings:my_listings")
    listing = get_object_or_404(Listing, pk=pk, user=request.user)
    if status not in (Listing.Status.ACTIVE, Listing.Status.SOLD, Listing.Status.HIDDEN):
        messages.error(request, "Неизвестный статус объявления.")
    else:
        listing.status = status
        listing.save(update_fields=["status", "updated_at"])
        messages.success(request, "Статус объявления обновлён.")
    return redirect("listings:my_listings")

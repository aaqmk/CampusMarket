from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Avg
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from listings.models import Listing
from .models import Favorite, Conversation, Message, Deal, Review, Report, Notification
from .forms import MessageForm, ReviewForm, ReportForm

@login_required
@require_POST
def favorite_toggle(request, pk):
    listing = get_object_or_404(Listing, pk=pk, status=Listing.Status.ACTIVE)
    fav, created = Favorite.objects.get_or_create(user=request.user, listing=listing)
    if not created:
        fav.delete()
        messages.info(request, "Объявление удалено из избранного.")
    else:
        messages.success(request, "Объявление добавлено в избранное.")
    return redirect("listings:detail", pk=pk)

@login_required
def favorites(request):
    items = Listing.objects.filter(favorited_by__user=request.user).select_related("category", "user").prefetch_related("images")
    return render(request, "community/favorites.html", {"listings": items})

@login_required
def start_chat(request, pk):
    listing = get_object_or_404(Listing, pk=pk, status=Listing.Status.ACTIVE)
    if listing.user_id == request.user.id:
        messages.info(request, "Нельзя начать диалог с самим собой.")
        return redirect("listings:detail", pk=pk)
    conversation, _ = Conversation.objects.get_or_create(listing=listing, buyer=request.user, defaults={"seller": listing.user})
    return redirect("community:chat", pk=conversation.pk)

@login_required
def chat_list(request):
    chats = Conversation.objects.filter(Q(buyer=request.user) | Q(seller=request.user)).select_related("listing", "buyer", "seller").prefetch_related("messages")
    return render(request, "community/chats.html", {"chats": chats})

@login_required
def chat_detail(request, pk):
    chat = get_object_or_404(Conversation.objects.select_related("listing", "buyer", "seller").prefetch_related("messages__sender"), pk=pk)
    if request.user.pk not in (chat.buyer_id, chat.seller_id): return HttpResponseForbidden()
    if request.method == "POST":
        form = MessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False); msg.conversation = chat; msg.sender = request.user; msg.save()
            recipient = chat.seller if request.user == chat.buyer else chat.buyer
            Notification.objects.create(user=recipient, text=f"Новое сообщение по объявлению «{chat.listing.title}»", url=f"/community/chats/{chat.pk}/")
            chat.save()
            return redirect("community:chat", pk=chat.pk)
    else: form = MessageForm()
    chat.messages.exclude(sender=request.user).filter(is_read=False).update(is_read=True)
    return render(request, "community/chat_detail.html", {"chat": chat, "form": form})

@login_required
@require_POST
def create_deal(request, pk):
    listing = get_object_or_404(Listing, pk=pk, status=Listing.Status.ACTIVE)
    if listing.user_id == request.user.id:
        messages.error(request, "Нельзя оформить сделку со своим объявлением.")
        return redirect("listings:detail", pk=pk)
    if listing.deal_type == Listing.DealType.EXCHANGE:
        messages.info(request, "Для обмена свяжитесь с продавцом через чат.")
        return redirect("listings:detail", pk=pk)
    active_deal = Deal.objects.filter(listing=listing, buyer=request.user, status__in=[Deal.Status.PENDING, Deal.Status.ACCEPTED]).first()
    if active_deal:
        messages.info(request, "У вас уже есть активный запрос по этому объявлению.")
        return redirect("community:deals")
    deal = Deal.objects.create(listing=listing, buyer=request.user, seller=listing.user, status=Deal.Status.PENDING)
    created = True
    if created:
        Notification.objects.create(user=listing.user, text=f"Запрос на покупку: «{listing.title}»", url="/community/deals/")
        messages.success(request, "Запрос отправлен продавцу.")
    else: messages.info(request, "Запрос уже отправлен.")
    return redirect("community:deals")

@login_required
def deals(request):
    items = Deal.objects.filter(Q(buyer=request.user) | Q(seller=request.user)).select_related("listing", "buyer", "seller")
    return render(request, "community/deals.html", {"deals": items})

@login_required
@require_POST
def deal_status(request, pk, status):
    deal = get_object_or_404(Deal, pk=pk)
    if request.user != deal.seller and request.user != deal.buyer: return HttpResponseForbidden()
    allowed = {Deal.Status.ACCEPTED, Deal.Status.COMPLETED, Deal.Status.CANCELLED}
    if status not in allowed: return HttpResponseForbidden()
    if status == Deal.Status.ACCEPTED and (request.user != deal.seller or deal.status != Deal.Status.PENDING): return HttpResponseForbidden()
    if status == Deal.Status.COMPLETED and (request.user != deal.seller or deal.status != Deal.Status.ACCEPTED): return HttpResponseForbidden()
    if status == Deal.Status.CANCELLED and deal.status not in (Deal.Status.PENDING, Deal.Status.ACCEPTED): return HttpResponseForbidden()
    deal.status = status; deal.save()
    if status == Deal.Status.COMPLETED:
        deal.listing.status = Listing.Status.SOLD; deal.listing.save(update_fields=["status", "updated_at"])
    other = deal.buyer if request.user == deal.seller else deal.seller
    Notification.objects.create(user=other, text=f"Статус сделки изменён: {deal.get_status_display()}", url="/community/deals/")
    messages.success(request, "Статус сделки обновлён.")
    return redirect("community:deals")

@login_required
def review_create(request, pk):
    deal = get_object_or_404(Deal, pk=pk, status=Deal.Status.COMPLETED)
    if request.user not in (deal.buyer, deal.seller): return HttpResponseForbidden()
    recipient = deal.seller if request.user == deal.buyer else deal.buyer
    if Review.objects.filter(deal=deal, author=request.user).exists():
        messages.info(request, "Вы уже оставили отзыв по этой сделке."); return redirect("community:deals")
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False); review.deal=deal; review.author=request.user; review.recipient=recipient; review.save()
            messages.success(request, "Спасибо за отзыв."); return redirect("community:deals")
    else: form = ReviewForm()
    return render(request, "community/review_form.html", {"form": form, "deal": deal})

@login_required
def report_create(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    if request.method == "POST":
        form=ReportForm(request.POST)
        if form.is_valid():
            report=form.save(commit=False); report.listing=listing; report.author=request.user; report.save()
            messages.success(request, "Жалоба отправлена модератору.")
            return redirect("listings:detail", pk=pk)
    else: form=ReportForm()
    return render(request, "community/report_form.html", {"form": form, "listing": listing})

@login_required
def notifications(request):
    items=request.user.notifications.all()
    items.filter(is_read=False).update(is_read=True)
    return render(request, "community/notifications.html", {"items": items})

@login_required
def profile(request):
    reviews = request.user.received_reviews.select_related("author", "deal__listing")
    average_rating = reviews.aggregate(value=Avg("rating"))["value"]
    return render(request, "community/profile.html", {"listings": request.user.listings.all(), "reviews": reviews, "average_rating": average_rating})

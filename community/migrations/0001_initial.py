# Generated for CampusMarket community features.
import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = [
        ("listings", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(name="Favorite", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("listing", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="favorited_by", to="listings.listing")),
            ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="favorites", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ("-created_at",)}),
        migrations.CreateModel(name="Conversation", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("updated_at", models.DateTimeField(auto_now=True)),
            ("buyer", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="buyer_conversations", to=settings.AUTH_USER_MODEL)),
            ("listing", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="conversations", to="listings.listing")),
            ("seller", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="seller_conversations", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ("-updated_at",)}),
        migrations.CreateModel(name="Deal", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("status", models.CharField(choices=[("pending","Ожидает подтверждения"),("accepted","Подтверждена"),("completed","Завершена"),("cancelled","Отменена")], default="pending", max_length=12)),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("updated_at", models.DateTimeField(auto_now=True)),
            ("buyer", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="purchases", to=settings.AUTH_USER_MODEL)),
            ("listing", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="deals", to="listings.listing")),
            ("seller", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="sales", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ("-created_at",)}),
        migrations.CreateModel(name="Notification", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("text", models.CharField(max_length=255)),
            ("url", models.CharField(blank=True, max_length=255)),
            ("is_read", models.BooleanField(default=False)),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="notifications", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ("-created_at",)}),
        migrations.CreateModel(name="Report", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("reason", models.CharField(max_length=120, verbose_name="Причина")),
            ("details", models.TextField(blank=True, max_length=1500, verbose_name="Подробности")),
            ("status", models.CharField(choices=[("new","Новая"),("reviewing","На рассмотрении"),("closed","Закрыта")], default="new", max_length=12)),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="reports", to=settings.AUTH_USER_MODEL)),
            ("listing", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="reports", to="listings.listing")),
        ]),
        migrations.CreateModel(name="Message", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("body", models.TextField(max_length=4000, verbose_name="Сообщение")),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("is_read", models.BooleanField(default=False)),
            ("conversation", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="messages", to="community.conversation")),
            ("sender", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="sent_messages", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ("created_at",)}),
        migrations.CreateModel(name="Review", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("rating", models.PositiveSmallIntegerField(validators=[django.core.validators.MinValueValidator(1), django.core.validators.MaxValueValidator(5)])),
            ("text", models.TextField(blank=True, max_length=1500, verbose_name="Отзыв")),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="written_reviews", to=settings.AUTH_USER_MODEL)),
            ("deal", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="reviews", to="community.deal")),
            ("recipient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="received_reviews", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ("-created_at",)}),
        migrations.AddConstraint(model_name="favorite", constraint=models.UniqueConstraint(fields=("user","listing"), name="unique_user_favorite")),
        migrations.AddConstraint(model_name="conversation", constraint=models.UniqueConstraint(fields=("listing","buyer"), name="unique_listing_buyer_conversation")),
        migrations.AddConstraint(model_name="review", constraint=models.UniqueConstraint(fields=("deal","author"), name="unique_deal_review_author")),
    ]

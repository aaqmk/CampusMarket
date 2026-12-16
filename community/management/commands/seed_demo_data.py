from django.core.management.base import BaseCommand
from django.core.files import File
from pathlib import Path
from django.contrib.auth import get_user_model
from django.db import transaction
from catalog.models import Category
from listings.models import Listing, ListingImage
from decimal import Decimal

class Command(BaseCommand):
    help = "Создаёт демонстрационные категории, пользователей и объявления CampusMarket"

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        demo_users = [
            ("anna.demo@campusmarket.local", "Анна", "Соколова"),
            ("max.demo@campusmarket.local", "Максим", "Орлов"),
            ("lisa.demo@campusmarket.local", "Елизавета", "Миронова"),
        ]
        users=[]
        for email, first, last in demo_users:
            user, created = User.objects.get_or_create(email=email, defaults={"first_name": first, "last_name": last, "email_verified": True, "is_active": True})
            if created:
                user.set_password("CampusDemo2026!"); user.save()
            elif not user.email_verified:
                user.email_verified=True; user.save(update_fields=["email_verified"])
            users.append(user)
        category_names = ["Учебники и книги", "Электроника", "Канцелярия", "Одежда и аксессуары", "Для дома", "Другое"]
        categories={}
        for name in category_names:
            categories[name], _ = Category.objects.get_or_create(name=name, defaults={"description": "Товары студенческого сообщества"})
        rows = [
          ("Учебник по высшей математике", "Учебники и книги", 650, "good", "sale", "Издание для первых курсов. Страницы чистые, есть несколько аккуратных пометок карандашом.",0),
          ("Основы Python: практический курс", "Учебники и книги", 900, "like_new", "sale", "Книга почти не использовалась. Подойдёт для самостоятельного изучения и лабораторных работ.",1),
          ("Конспекты по микроэкономике", "Учебники и книги", 250, "good", "sale", "Собранные конспекты лекций за семестр, структурированы по темам.",2),
          ("Наушники JBL, проводные", "Электроника", 1200, "good", "sale", "Рабочие наушники, звук без проблем. Продаю, так как перешёл на беспроводные.",0),
          ("Беспроводная мышь Logitech", "Электроника", 850, "like_new", "sale", "Компактная мышь для ноутбука. В комплекте USB-приёмник.",1),
          ("Клавиатура для ноутбука", "Электроника", 700, "good", "both", "Компактная USB-клавиатура. Рассмотрю обмен на настольную лампу.",2),
          ("Калькулятор инженерный", "Электроника", 500, "good", "sale", "Поддерживает основные инженерные функции. Отлично подходит для занятий.",0),
          ("Настольная лампа", "Для дома", 600, "like_new", "both", "Регулируемый угол наклона, тёплый и холодный свет. Обменяю на книги по программированию.",1),
          ("Рюкзак городской", "Одежда и аксессуары", 1100, "good", "sale", "Вместительный рюкзак с отделением для ноутбука до 15 дюймов.",2),
          ("Пенал и набор маркеров", "Канцелярия", 300, "new", "sale", "Новый набор, маркеры не использовались.",0),
          ("Ежедневник на учебный год", "Канцелярия", 180, "like_new", "sale", "Недатированный ежедневник, несколько страниц заполнено.",1),
          ("Настольная игра для компании", "Другое", 750, "good", "exchange", "Полный комплект, правила и карточки на месте. Интересен обмен на книги.",2),
          ("Монитор 22 дюйма", "Электроника", 4200, "good", "sale", "Рабочий монитор для учёбы и домашнего рабочего места. Проверка при встрече.",0),
          ("Сумка для ноутбука", "Одежда и аксессуары", 550, "good", "sale", "Мягкая сумка с ручками и плечевым ремнём.",1),
          ("Комнатное растение", "Для дома", 0, "good", "exchange", "Неприхотливое растение в горшке. Отдам в обмен на небольшую пачку кофе или просто так.",2),
          ("Справочник по физике", "Учебники и книги", 400, "good", "sale", "Полезные таблицы и формулы, состояние хорошее.",0),
          ("Подставка для ноутбука", "Для дома", 950, "new", "sale", "Металлическая регулируемая подставка, коробка сохранена.",1),
          ("Папка с материалами по истории", "Учебники и книги", 0, "good", "both", "Распечатки и схемы для подготовки к зачёту. Отдам бесплатно или обменяю на блокнот.",2),
        ]
        palette = {"Учебники и книги":"#dce8ed","Электроника":"#e3e7ef","Канцелярия":"#eee8dc","Одежда и аксессуары":"#e9e2e8","Для дома":"#e3ebe2","Другое":"#ece8df"}
        photo_map = {
            "Учебник по высшей математике": "books.jpg",
            "Основы Python: практический курс": "books.jpg",
            "Конспекты по микроэкономике": "books.jpg",
            "Наушники JBL, проводные": "headphones.jpg",
            "Беспроводная мышь Logitech": "keyboard_mouse.jpg",
            "Клавиатура для ноутбука": "keyboard_mouse.jpg",
            "Калькулятор инженерный": "calculator.jpg",
            "Настольная лампа": "lamp.jpg",
            "Рюкзак городской": "backpack.jpg",
            "Пенал и набор маркеров": "calculator.jpg",
            "Ежедневник на учебный год": "books.jpg",
            "Настольная игра для компании": "boardgame.jpg",
            "Монитор 22 дюйма": "monitor.jpg",
            "Сумка для ноутбука": "backpack.jpg",
            "Комнатное растение": "plant.jpg",
            "Справочник по физике": "books.jpg",
            "Подставка для ноутбука": "keyboard_mouse.jpg",
            "Папка с материалами по истории": "books.jpg",
        }
        created_count=0
        for title, cat, price, condition, deal_type, description, owner in rows:
            listing, created = Listing.objects.get_or_create(title=title, user=users[owner], defaults={"category": categories[cat], "description": description, "price": Decimal(str(price)), "condition": condition, "deal_type": deal_type, "status": Listing.Status.ACTIVE})
            if created:
                created_count += 1
            if not listing.images.exists():
                photo_path = Path(__file__).resolve().parents[2] / "seed_images" / photo_map[title]
                if photo_path.exists():
                    image = ListingImage(listing=listing)
                    with photo_path.open("rb") as source:
                        image.image.save("demo-%s.jpg" % listing.pk, File(source), save=True)
                else:
                    self.stdout.write(self.style.WARNING("Не найден файл изображения: %s" % photo_path))
        self.stdout.write(self.style.SUCCESS("Готово: категорий %s, демо-пользователей %s, новых объявлений %s." % (len(categories), len(users), created_count)))
        self.stdout.write("Демо-входы: anna.demo@campusmarket.local / max.demo@campusmarket.local / lisa.demo@campusmarket.local")
        self.stdout.write("Пароль для всех: CampusDemo2026!")

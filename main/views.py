from django.db.models import Count, Prefetch, Q
from django.shortcuts import render

from .models import Article, Author, Comment


AUTHORS = [
    ("Анна Смирнова", "anna@example.com"),
    ("Иван Петров", "ivan@example.com"),
    ("Мария Волкова", "maria@example.com"),
    ("Олег Соколов", "oleg@example.com"),
]

ARTICLES = [
    ("Как ускорить Django-приложение", "django-performance", "Краткая заметка о том, как уменьшить количество запросов к базе данных."),
    ("Что такое N+1-запросы", "n-plus-one-queries", "Разбор ошибки, при которой приложение делает отдельный SQL-запрос для каждого объекта."),
    ("Индексы в базе данных", "database-indexes", "Материал о том, как индексы помогают быстрее искать и сортировать данные."),
    ("Комментарии и prefetch_related", "comments-prefetch-related", "Практический пример оптимизации загрузки комментариев в Django."),
    ("select_related и ForeignKey", "select-related-foreign-key", "Когда связанные объекты можно получить одним SQL-запросом через JOIN."),
    ("annotate и Count", "annotate-count", "Как посчитать связанные записи на стороне базы данных."),
]

COMMENTS = [
    "Полезный материал, стало понятнее.",
    "Теперь ясно, почему сайт тормозил при большом количестве записей.",
    "Хороший пример для экзаменационного билета.",
]


def ensure_demo_content():
    """Создаёт демонстрационные статьи и комментарии только при пустой таблице."""
    if Article.objects.exists():
        return

    authors = [Author.objects.create(name=name, email=email) for name, email in AUTHORS]

    articles = []
    for index, (title, slug, body) in enumerate(ARTICLES):
        articles.append(
            Article.objects.create(
                title=title,
                slug=slug,
                body=body,
                author=authors[index % len(authors)],
                is_published=True,
            )
        )

    Comment.objects.bulk_create(
        Comment(
            article=article,
            author=authors[(article_index + comment_index + 1) % len(authors)],
            text=text,
            is_public=True,
        )
        for article_index, article in enumerate(articles)
        for comment_index, text in enumerate(COMMENTS)
    )


def get_public_comments_queryset():
    """Готовит запрос для предзагрузки комментариев вместе с авторами."""
    return (
        Comment.objects.filter(is_public=True)
        .select_related("author")
        .only("id", "article_id", "author__id", "author__name", "text", "created_at")
        .order_by("created_at", "id")
    )


def get_articles_queryset():
    """Загружает статьи без N+1-запросов к авторам и комментариям."""
    return (
        Article.objects.filter(is_published=True)
        .select_related("author")
        .annotate(comment_count=Count("comments", filter=Q(comments__is_public=True)))
        .prefetch_related(
            Prefetch(
                "comments",
                queryset=get_public_comments_queryset(),
                to_attr="public_comments",
            )
        )
        .only("id", "title", "slug", "body", "created_at", "author__id", "author__name")
        .order_by("-created_at", "id")
    )


def index(request):
    ensure_demo_content()
    articles = get_articles_queryset()
    return render(request, "index.html", {"articles": articles})

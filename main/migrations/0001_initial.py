# Generated for exam ticket 16 solution
from django.db import migrations, models
import django.db.models.deletion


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


def create_demo_content(apps, schema_editor):
    Author = apps.get_model("main", "Author")
    Article = apps.get_model("main", "Article")
    Comment = apps.get_model("main", "Comment")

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

    comments = []
    for article_index, article in enumerate(articles):
        for comment_index, text in enumerate(COMMENTS):
            comments.append(
                Comment(
                    article=article,
                    author=authors[(article_index + comment_index + 1) % len(authors)],
                    text=text,
                    is_public=True,
                )
            )
    Comment.objects.bulk_create(comments)


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Author",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(db_index=True, max_length=120, verbose_name="Имя")),
                ("email", models.EmailField(blank=True, max_length=254, verbose_name="Email")),
            ],
            options={"verbose_name": "автор", "verbose_name_plural": "авторы", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Article",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(db_index=True, max_length=200, verbose_name="Заголовок")),
                ("slug", models.SlugField(max_length=220, unique=True, verbose_name="URL")),
                ("body", models.TextField(verbose_name="Текст")),
                ("is_published", models.BooleanField(db_index=True, default=True, verbose_name="Опубликована")),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Дата публикации")),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="articles", to="main.author", verbose_name="Автор")),
            ],
            options={"verbose_name": "статья", "verbose_name_plural": "статьи", "ordering": ["-created_at", "id"]},
        ),
        migrations.CreateModel(
            name="Comment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("text", models.TextField(verbose_name="Комментарий")),
                ("is_public", models.BooleanField(db_index=True, default=True, verbose_name="Публичный")),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Дата комментария")),
                ("article", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="comments", to="main.article", verbose_name="Статья")),
                ("author", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="comments", to="main.author", verbose_name="Автор комментария")),
            ],
            options={"verbose_name": "комментарий", "verbose_name_plural": "комментарии", "ordering": ["created_at", "id"]},
        ),
        migrations.AddIndex(model_name="article", index=models.Index(fields=["is_published", "created_at"], name="article_published_date_idx")),
        migrations.AddIndex(model_name="article", index=models.Index(fields=["author", "created_at"], name="article_author_date_idx")),
        migrations.AddIndex(model_name="comment", index=models.Index(fields=["article", "is_public", "created_at"], name="comment_article_public_idx")),
        migrations.AddIndex(model_name="comment", index=models.Index(fields=["author", "created_at"], name="comment_author_date_idx")),
        migrations.RunPython(create_demo_content, migrations.RunPython.noop),
    ]

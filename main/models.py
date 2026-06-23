from django.db import models


class Author(models.Model):
    name = models.CharField("Имя", max_length=120, db_index=True)
    email = models.EmailField("Email", blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "автор"
        verbose_name_plural = "авторы"

    def __str__(self):
        return self.name


class Article(models.Model):
    title = models.CharField("Заголовок", max_length=200, db_index=True)
    slug = models.SlugField("URL", max_length=220, unique=True)
    body = models.TextField("Текст")
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="articles",
        verbose_name="Автор",
    )
    is_published = models.BooleanField("Опубликована", default=True, db_index=True)
    created_at = models.DateTimeField("Дата публикации", auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at", "id"]
        indexes = [
            models.Index(fields=["is_published", "created_at"], name="article_published_date_idx"),
            models.Index(fields=["author", "created_at"], name="article_author_date_idx"),
        ]
        verbose_name = "статья"
        verbose_name_plural = "статьи"

    def __str__(self):
        return self.title


class Comment(models.Model):
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Статья",
    )
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Автор комментария",
    )
    text = models.TextField("Комментарий")
    is_public = models.BooleanField("Публичный", default=True, db_index=True)
    created_at = models.DateTimeField("Дата комментария", auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["created_at", "id"]
        indexes = [
            models.Index(fields=["article", "is_public", "created_at"], name="comment_article_public_idx"),
            models.Index(fields=["author", "created_at"], name="comment_author_date_idx"),
        ]
        verbose_name = "комментарий"
        verbose_name_plural = "комментарии"

    def __str__(self):
        return f"Комментарий к: {self.article.title}"

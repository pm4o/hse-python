from django.db import migrations


def seed(apps, schema_editor):
    User = apps.get_model("api", "User")
    Post = apps.get_model("api", "Post")
    Comment = apps.get_model("api", "Comment")
    PostLike = apps.get_model("api", "PostLike")
    CommentLike = apps.get_model("api", "CommentLike")

    # ---- users ----
    seed_user, _ = User.objects.get_or_create(username="seed")
    alice, _ = User.objects.get_or_create(username="alice")
    bob, _ = User.objects.get_or_create(username="bob")

    # ---- posts ----
    p1, _ = Post.objects.get_or_create(
        author_id=alice.id,
        title="Первый пост",
        defaults={"body": "чтото1"},
    )
    p2, _ = Post.objects.get_or_create(
        author_id=bob.id,
        title="Второй пост",
        defaults={"body": "чтото2"},
    )

    # ---- comments ----
    c1, _ = Comment.objects.get_or_create(post_id=p1.id, author_id=bob.id, body="Норм пост!")
    c2, _ = Comment.objects.get_or_create(post_id=p1.id, author_id=seed_user.id, body="67")
    c3, _ = Comment.objects.get_or_create(post_id=p2.id, author_id=alice.id, body="что")

    # ---- likes ----
    PostLike.objects.get_or_create(user_id=seed_user.id, post_id=p1.id)
    PostLike.objects.get_or_create(user_id=seed_user.id, post_id=p2.id)
    PostLike.objects.get_or_create(user_id=alice.id, post_id=p2.id)

    CommentLike.objects.get_or_create(user_id=seed_user.id, comment_id=c1.id)
    CommentLike.objects.get_or_create(user_id=bob.id, comment_id=c3.id)


def unseed(apps, schema_editor):
    Post = apps.get_model("api", "Post")
    Comment = apps.get_model("api", "Comment")
    PostLike = apps.get_model("api", "PostLike")
    CommentLike = apps.get_model("api", "CommentLike")

    CommentLike.objects.all().delete()
    PostLike.objects.all().delete()

    Comment.objects.filter(
        body__in={"Норм пост!", "67", "что"}
    ).delete()
    Post.objects.filter(title__in={"Первый пост", "Второй пост"}).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("api", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed, reverse_code=unseed),
    ]
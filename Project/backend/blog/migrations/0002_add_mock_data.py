from django.db import migrations

def create_mock_data(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    Post = apps.get_model('blog', 'Post')
    Comment = apps.get_model('blog', 'Comment')

    user, created = User.objects.get_or_create(
        username='testuser',
        defaults={
            'email': 'test@example.com',
            'is_staff': False,
            'is_superuser': False
        }
    )
    post1 = Post.objects.create(
        title='Первый пост',
        content='Содержимое первого поста',
        author=user
    )
    post2 = Post.objects.create(
        title='Второй пост',
        content='Содержимое второго поста',
        author=user
    )

    Comment.objects.create(
        post=post1,
        author=user,
        content='Отличный пост!'
    )
    Comment.objects.create(
        post=post1,
        author=user,
        content='Спасибо, интересно'
    )
    Comment.objects.create(
        post=post2,
        author=user,
        content='Жду продолжения'
    )

    post1.likes.add(user)
    post2.likes.add(user)

def remove_mock_data(apps, schema_editor):
    """Откат: удаляем созданные данные."""
    User = apps.get_model('auth', 'User')
    Post = apps.get_model('blog', 'Post')
    Comment = apps.get_model('blog', 'Comment')
    User.objects.filter(username='testuser').delete()

class Migration(migrations.Migration):
    dependencies = [
        ('blog', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_mock_data, reverse_code=remove_mock_data),
    ]
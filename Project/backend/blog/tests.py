from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from blog.models import Post, Comment


class BaseTestCase(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            username='user1',
            password='pass123',
            email='user1@example.com'
        )
        self.user2 = User.objects.create_user(
            username='user2',
            password='pass123',
            email='user2@example.com'
        )

        self.post1 = Post.objects.create(
            title='Post 1',
            content='Content of post 1',
            author=self.user1
        )
        self.comment1 = Comment.objects.create(
            post=self.post1,
            author=self.user1,
            content='Comment 1'
        )
        self.post1.likes.add(self.user2)

    def authenticate(self, user):
        refresh = RefreshToken.for_user(user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')


class UserTests(BaseTestCase):
    def test_list_users(self):
        response = self.client.get('/api/users/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)

    def test_retrieve_user(self):
        response = self.client.get(f'/api/users/{self.user1.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], self.user1.username)

    def test_create_user_unauthenticated(self):
        data = {'username': 'newuser', 'password': 'newpass'}
        response = self.client.post('/api/users/', data, format='json')
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])

    def test_create_user_authenticated(self):
        self.authenticate(self.user1)
        data = {'username': 'newuser', 'password': 'newpass123', 'email': 'new@example.com'}
        response = self.client.post('/api/users/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 4)

    def test_update_user(self):
        self.authenticate(self.user1)
        data = {'email': 'updated@example.com'}
        response = self.client.patch(f'/api/users/{self.user1.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user1.refresh_from_db()
        self.assertEqual(self.user1.email, 'updated@example.com')

    def test_update_other_user(self):
        self.authenticate(self.user2)
        data = {'first_name': 'Hacked'}
        response = self.client.patch(f'/api/users/{self.user1.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_user(self):
        self.authenticate(self.user1)
        response = self.client.delete(f'/api/users/{self.user1.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.filter(id=self.user1.id).exists())

    def test_delete_other_user(self):
        self.authenticate(self.user2)
        response = self.client.delete(f'/api/users/{self.user1.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class PostTests(BaseTestCase):
    def test_list_posts(self):
        response = self.client.get('/api/posts/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)
        self.assertEqual(response.data[0]['total_likes'], 1)

    def test_create_post_unauthenticated(self):
        data = {'title': 'New Post', 'content': 'New content'}
        response = self.client.post('/api/posts/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_post_authenticated(self):
        self.authenticate(self.user1)
        data = {'title': 'New Post', 'content': 'New content'}
        response = self.client.post('/api/posts/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Post.objects.count(), 4)
        self.assertEqual(response.data['author']['username'], self.user1.username)

    def test_retrieve_post(self):
        response = self.client.get(f'/api/posts/{self.post1.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], self.post1.title)

    def test_update_own_post(self):
        self.authenticate(self.user1)
        data = {'title': 'Updated Title'}
        response = self.client.patch(f'/api/posts/{self.post1.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.post1.refresh_from_db()
        self.assertEqual(self.post1.title, 'Updated Title')

    def test_update_other_post(self):
        self.authenticate(self.user2)
        data = {'title': 'Hacked Title'}
        response = self.client.patch(f'/api/posts/{self.post1.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_own_post(self):
        self.authenticate(self.user1)
        response = self.client.delete(f'/api/posts/{self.post1.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Post.objects.filter(id=self.post1.id).exists())

    def test_delete_other_post(self):
        self.authenticate(self.user2)
        response = self.client.delete(f'/api/posts/{self.post1.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_summary_endpoint(self):
        response = self.client.get(f'/api/posts/{self.post1.id}/summary/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['id'], self.post1.id)
        self.assertEqual(response.data['title'], self.post1.title)
        self.assertEqual(response.data['total_likes'], 1)
        self.assertEqual(response.data['total_comments'], 1)

    def test_light_endpoint(self):
        response = self.client.get('/api/posts/light/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)
        self.assertIn('id', response.data[0])
        self.assertIn('title', response.data[0])
        self.assertIn('author', response.data[0])
        self.assertNotIn('content', response.data[0])


class CommentTests(BaseTestCase):
    def test_list_comments(self):
        response = self.client.get('/api/comments/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 4)
        self.assertEqual(response.data[0]['total_likes'], 0)

    def test_create_comment_unauthenticated(self):
        data = {'post': self.post1.id, 'content': 'New comment'}
        response = self.client.post('/api/comments/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_comment_authenticated(self):
        self.authenticate(self.user2)
        data = {'post': self.post1.id, 'content': 'New comment'}
        response = self.client.post('/api/comments/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), 5)
        self.assertEqual(response.data['author']['username'], self.user2.username)

    def test_create_comment_invalid_post(self):
        self.authenticate(self.user1)
        data = {'post': 999, 'content': 'New comment'}
        response = self.client.post('/api/comments/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_comment(self):
        response = self.client.get(f'/api/comments/{self.comment1.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['content'], self.comment1.content)

    def test_update_own_comment(self):
        self.authenticate(self.user1)
        data = {'content': 'Updated comment'}
        response = self.client.patch(f'/api/comments/{self.comment1.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.comment1.refresh_from_db()
        self.assertEqual(self.comment1.content, 'Updated comment')

    def test_update_other_comment(self):
        self.authenticate(self.user2)
        data = {'content': 'Hacked comment'}
        response = self.client.patch(f'/api/comments/{self.comment1.id}/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_own_comment(self):
        self.authenticate(self.user1)
        response = self.client.delete(f'/api/comments/{self.comment1.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Comment.objects.filter(id=self.comment1.id).exists())

    def test_delete_other_comment(self):
        self.authenticate(self.user2)
        response = self.client.delete(f'/api/comments/{self.comment1.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class AuthTests(BaseTestCase):
    def test_obtain_token(self):
        url = '/api/token/'
        data = {'username': 'user1', 'password': 'pass123'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_obtain_token_invalid_credentials(self):
        url = '/api/token/'
        data = {'username': 'user1', 'password': 'wrong'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_token(self):
        refresh = RefreshToken.for_user(self.user1)
        url = '/api/token/refresh/'
        data = {'refresh': str(refresh)}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_access_protected_endpoint_with_token(self):
        refresh = RefreshToken.for_user(self.user1)
        access = str(refresh.access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        response = self.client.get('/api/posts/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
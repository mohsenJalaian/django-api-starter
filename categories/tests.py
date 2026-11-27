
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Category

User = get_user_model()


class CategoryAPITests(APITestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='TestPass123!'
        )
        self.user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='TestPass123!'
        )

        self.category = Category.objects.create(
            owner=self.user1,
            name='Work',
            description='Work related tasks'
        )

    def test_unauthenticated_access_is_denied(self):
        response = self.client.get('/api/categories/')

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertFalse(response.data['success'])
        self.assertEqual(
            response.data['status_code'],
            status.HTTP_401_UNAUTHORIZED,
        )
        self.assertIn('detail', response.data['errors'])

    def test_user_only_sees_own_categories(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.get('/api/categories/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_category_owner_is_assigned_automatically(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.post('/api/categories/', {
            'name': 'Personal',
            'description': 'Personal tasks',
            'owner': self.user2.id,
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['owner'], self.user1.id)

    def test_user_cannot_access_another_users_category(self):
        self.client.force_authenticate(user=self.user2)

        response = self.client.get(
            f'/api/categories/{self.category.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

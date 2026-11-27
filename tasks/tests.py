
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.db import connection
from django.test import override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import path
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.test import APITestCase
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from categories.models import Category

from .models import Task

User = get_user_model()


class TaskAPITests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='TestPass123!',
        )
        self.user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='TestPass123!',
        )
        self.category = Category.objects.create(
            owner=self.user1,
            name='Work',
        )
        self.task = Task.objects.create(
            owner=self.user1,
            category=self.category,
            title='Learn Django',
            status=Task.Status.TODO,
            priority=Task.Priority.HIGH,
        )

    def test_user_only_sees_own_tasks(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_user_cannot_access_another_users_task(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.get(f'/api/tasks/{self.task.id}/')

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_task_owner_is_assigned_automatically(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.post('/api/tasks/', {
            'title': 'Build REST API',
            'description': 'Practice Django REST Framework',
            'owner': self.user2.id,
        })

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )
        self.assertEqual(response.data['owner'], self.user1.id)

    def test_user_cannot_assign_another_users_category(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.post('/api/tasks/', {
            'title': 'Test security',
            'category': self.category.id,
        })

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_task_filtering_by_status(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.get('/api/tasks/?status=todo')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_task_search(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.get('/api/tasks/?search=Django')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_pagination(self):
        self.client.force_authenticate(user=self.user1)

        for number in range(12):
            Task.objects.create(
                owner=self.user1,
                title=f'Test task {number}',
            )

        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 13)
        self.assertEqual(len(response.data['results']), 10)

    def test_task_list_uses_limited_database_queries(self):
        self.client.force_authenticate(user=self.user1)

        with CaptureQueriesContext(connection) as queries:
            response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertLessEqual(len(queries), 5)


class JWTAuthenticationTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='jwtuser',
            email='jwt@example.com',
            password='TestPass123!',
        )

    def test_obtain_jwt_token(self):
        response = self.client.post('/api/token/', {
            'username': 'jwtuser',
            'password': 'TestPass123!',
        })

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_access_token_authenticates_user(self):
        token_response = self.client.post('/api/token/', {
            'username': 'jwtuser',
            'password': 'TestPass123!',
        })
        access_token = token_response.data['access']

        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {access_token}',
        )
        response = self.client.get('/api/tasks/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 0)

    def test_refresh_token_generates_new_access_token(self):
        token_response = self.client.post('/api/token/', {
            'username': 'jwtuser',
            'password': 'TestPass123!',
        })
        refresh_token = token_response.data['refresh']

        response = self.client.post('/api/token/refresh/', {
            'refresh': refresh_token,
        })

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_invalid_access_token_is_rejected(self):
        self.client.credentials(
            HTTP_AUTHORIZATION='Bearer invalid-token',
        )
        response = self.client.get('/api/tasks/')

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )


class TestAnonRateThrottle(AnonRateThrottle):
    THROTTLE_RATES = {
        'anon': '2/minute',
    }


class ThrottlingProbeView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [TestAnonRateThrottle]

    def get(self, request):
        return Response({'message': 'Request allowed'})


urlpatterns = [
    path(
        '__test-throttle__/',
        ThrottlingProbeView.as_view(),
    ),
]


@override_settings(ROOT_URLCONF=__name__)
class ThrottlingTests(APITestCase):
    def setUp(self):
        cache.clear()

    def test_anonymous_user_is_throttled_after_two_requests(self):
        first_response = self.client.get('/__test-throttle__/')
        second_response = self.client.get('/__test-throttle__/')
        third_response = self.client.get('/__test-throttle__/')

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            second_response.status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            third_response.status_code,
            status.HTTP_429_TOO_MANY_REQUESTS,
        )

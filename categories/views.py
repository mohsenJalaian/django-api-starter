from rest_framework.viewsets import ModelViewSet

from .models import Category
from .serializers import CategorySerializer


class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.none()
    serializer_class = CategorySerializer

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return self.queryset

        return Category.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
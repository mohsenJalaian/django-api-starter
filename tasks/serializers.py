
from rest_framework import serializers

from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = [
            'id',
            'title',
            'description',
            'category',
            'status',
            'priority',
            'due_date',
            'owner',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'owner', 'created_at', 'updated_at']

    def validate_category(self, category):
        request = self.context.get('request')

        if (
            category is not None
            and request is not None
            and category.owner_id != request.user.id
        ):
            raise serializers.ValidationError(
                'You can only assign categories that belong to you.'
            )

        return category

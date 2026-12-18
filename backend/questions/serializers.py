from rest_framework import serializers
from .models import QuestionBank


class QuestionBankSerializer(serializers.ModelSerializer):
    category_label = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = QuestionBank
        fields = ["id", "text", "category", "category_label", "difficulty", "job_role", "industry", "tags", "key_points"]

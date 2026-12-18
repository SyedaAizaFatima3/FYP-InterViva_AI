from django.contrib import admin
from .models import Interview, InterviewAnswer, InterviewQuestion

admin.site.register(Interview)
admin.site.register(InterviewQuestion)
admin.site.register(InterviewAnswer)

from django.urls import path
from .views import VoiceToTextUploadView, VoiceToTextProcessView

urlpatterns = [
    path('upload/', VoiceToTextUploadView.as_view(), name='voice_to_text_upload'),
    path('<int:pk>/process/', VoiceToTextProcessView.as_view(), name='voice_to_text_process'),
]

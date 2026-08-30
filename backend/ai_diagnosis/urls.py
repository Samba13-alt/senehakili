from django.urls import path
from .views import (
    DiagnoseView,
    DiagnosisHistoryView,
    HakiliChatView,
    HakiliChatHistoryView,
    HakiliChatClearView
)

urlpatterns = [
    path('diagnose/', DiagnoseView.as_view(), name='ai_diagnose'),
    path('history/', DiagnosisHistoryView.as_view(), name='ai_history'),
    path('chat/', HakiliChatView.as_view(), name='ai_chat'),
    path('chat/history/', HakiliChatHistoryView.as_view(), name='ai_chat_history'),
    path('chat/clear/', HakiliChatClearView.as_view(), name='ai_chat_clear'),
]

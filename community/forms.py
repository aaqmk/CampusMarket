from django import forms
from .models import Message, Review, Report
class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ("body",)
        widgets = {"body": forms.Textarea(attrs={"rows": 2, "placeholder": "Напишите сообщение..."})}
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("rating", "text")
        widgets = {"text": forms.Textarea(attrs={"rows": 3, "placeholder": "Поделитесь впечатлением"})}
class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ("reason", "details")

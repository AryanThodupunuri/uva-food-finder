from django import forms
from .models import PostModel, Message

class CreatePostForm(forms.ModelForm):
    class Meta:
        model = PostModel
        fields = "__all__"


class MessageForm(forms.ModelForm):
    """Form for creating chat messages."""
    class Meta:
        model = Message
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Type your message...',
                'maxlength': 1000,
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['content'].label = ''
        # Add validation: ensure content is not empty
        self.fields['content'].required = True

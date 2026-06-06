from django import forms

class ReportForm(forms.Form):
    data_text = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'placeholder': 'Вставте дані, наприклад:\n7 6 4 2 1\n1 2 7 8 9\n9 7 6 2 1',
            'rows': 8,
        }),
        label='Дані (текст)'
    )
    data_file = forms.FileField(
        required=False,
        label='Або завантажте .txt файл'
    )

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get('data_text') and not cleaned.get('data_file'):
            raise forms.ValidationError('Введіть дані або завантажте файл.')
        return cleaned

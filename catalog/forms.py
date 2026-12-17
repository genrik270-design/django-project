from django import forms
from .models import Product

# Список запрещенных слов (в нижнем регистре)
FORBIDDEN_WORDS = [
    'казино',
    'криптовалюта',
    'склеп',
    'фондовая биржа',
    'дешево',
    'бесплатно',
    'обман',
    'полиция',
    'радар',
]


class StyleFormMixin:
    """Миксин для единой стилизации полей формы под Bootstrap."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            else:
                field.widget.attrs['class'] = 'form-control'


class ProductForm(StyleFormMixin, forms.ModelForm):
    class Meta:
        model = Product
        # Исключаем поля дат, так как они заполняются автоматически
        exclude = ('created_at', 'updated_at')

    def _validate_forbidden_words(self, text: str, field_label: str):
        """Вспомогательный метод для поиска запрещенных слов без учета регистра."""
        if not text:
            return
        lower_text = text.lower()
        for word in FORBIDDEN_WORDS:
            if word in lower_text:
                raise forms.ValidationError(
                    f'Поле «{field_label}» содержит запрещенное слово: «{word}».'
                )

    def clean_name(self):
        name = self.cleaned_data.get('name')
        self._validate_forbidden_words(name, 'Наименование')
        return name

    def clean_description(self):
        description = self.cleaned_data.get('description')
        self._validate_forbidden_words(description, 'Описание')
        return description

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise forms.ValidationError('Цена продукта не может быть отрицательной.')
        return price

    def clean_image(self):
        image = self.cleaned_data.get('image')
        # Проверяем только если загружен новый файл (имеет атрибут content_type)
        if image and hasattr(image, 'content_type'):
            # 1. Проверка формата (JPEG или PNG)
            allowed_types = ['image/jpeg', 'image/png']
            if image.content_type not in allowed_types:
                raise forms.ValidationError(
                    'Недопустимый формат файла. Разрешены только JPEG и PNG.'
                )

            # 2. Проверка размера (не более 5 МБ)
            max_size = 5 * 1024 * 1024  # 5 МБ в байтах
            if image.size > max_size:
                raise forms.ValidationError(
                    'Размер изображения не должен превышать 5 МБ.'
                )
        return image

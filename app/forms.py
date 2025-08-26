from .models import *
from django import forms
from django.core.validators import validate_image_file_extension
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import authenticate, password_validation
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.forms import PasswordResetForm as PasswordResetFormCore
from django.conf import settings
from .task import send_mail


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result

class ImageCreation(forms.ModelForm):
    class Meta:
        model = Hotels
        fields = "__all__"

    photos = MultipleFileField(label="Выберете фото", required=True)

    def clean_photos(self):
        for upload in self.files.getlist("photos"):
            validate_image_file_extension(upload)

    def save_photos(self, belongs_to_hotel):
        for upload in self.files.getlist("photos"):
            photo = HotelsImage(belongs_to_hotel=belongs_to_hotel, photos=upload)
            photo.save()


class UserLoginForm(forms.Form):

    email = forms.EmailField(label=_("Почта"), max_length=254, widget=forms.EmailInput(attrs={
        'placeholder': 'Введите ваш email',
        'class': 'form-control',
        'autocomplete': 'off'
    }))

    password = forms.CharField(
        label=_("Пароль"),
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    error_messages = {
        "invalid_login": _(
            "Пожалуйста введите правильную почту или пароль "
            "Проверьте включен ли CapsLk."
        ),
        "inactive": _("Аккаунт не активирован"),
    }

    def __init__(self, request=None, *args, **kwargs):
        """
        The 'request' parameter is set for custom auth use by subclasses.
        The form data comes in via the standard 'data' kwarg.
        """
        self.request = request
        self.user_cache = None
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields['email'].widget.attrs['placeholder'] = 'Почта пользователя'
            self.fields['password'].widget.attrs['placeholder'] = 'Пароль пользователя'
            self.fields['email'].label = 'Почта'
            self.fields[field].widget.attrs.update({
                'class': 'form-control',
                'autocomplete': 'off'
            })


    def clean(self):
        email = self.cleaned_data.get("email")
        password = self.cleaned_data.get("password")

        if email is not None and password:
            self.user_cache = authenticate(
                self.request, email=email, password=password
            )
            if self.user_cache is None:
                raise self.get_invalid_login_error()
            else:
                self.confirm_login_allowed(self.user_cache)

        return self.cleaned_data

    def confirm_login_allowed(self, user):
        """
        Controls whether the given User may log in. This is a policy setting,
        independent of end-user authentication. This default behavior is to
        allow login by active users, and reject login by inactive users.

        If the given user cannot log in, this method should raise a
        ``ValidationError``.

        If the given user may log in, this method should return None.
        """
        if not user.is_active:
            raise ValidationError(
                self.error_messages["inactive"],
                code="inactive",
            )

    def get_user(self):
        return self.user_cache

    def get_invalid_login_error(self):
        return ValidationError(
            self.error_messages["invalid_login"],
            code="invalid_login",
        )

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ('content', 'review_rating')

    content = forms.CharField(max_length=5000, label=_('Напишите ваше мнение'), widget=forms.TextInput(attrs={
        'class': 'form-control',
        'autocomplete': 'off'
    }))
    review_rating = forms.ChoiceField(choices=stars, label='Выберите оценку', widget=forms.Select(attrs={
        'class': 'form-control',
        'autocomplete': 'off'
    }))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({
                'class': 'form-control',
                'autocomplete': 'off'
            })

class BookingForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ('arrival_first_name', 'arrival_last_name', 'quantity_single_room', 'quantity_double_room', 'quantity_multi_room', 'arrival_date', 'date_of_dispatch' )

    arrival_first_name = forms.CharField(max_length=40, label=_('Имя'))

    arrival_last_name = forms.CharField(max_length=40, label=_('Фамилия'))

    quantity_single_room = forms.IntegerField(min_value=1, label=_('Количество однокомнатных номеров'))
    quantity_double_room = forms.IntegerField(min_value=0, label=_('Количество двухкомнатных номеров'))
    quantity_multi_room = forms.IntegerField(min_value=0, label=_('Количество многокомнатных номеров'))

    arrival_date = forms.DateField(input_formats = settings.DATE_INPUT_FORMATS, label=_("Дата прибытия"), widget=forms.DateInput(attrs={
        'auto_now': 'False',
        'auto_now_add': 'False',
        'type': 'date'
    }))
    date_of_dispatch = forms.DateField(input_formats = settings.DATE_INPUT_FORMATS, label=_("Дата отбытия"), widget=forms.DateInput(attrs={
        'auto_now': 'False',
        'auto_now_add': 'False',
        'type': 'date'
    }))

    def clean(self):
        arrival_date = self.cleaned_data['arrival_date']
        date_of_dispatch = self.cleaned_data['date_of_dispatch']

        if date_of_dispatch <= arrival_date: 
            raise ValidationError(_("Дата отбытия должна быть позже даты прибытия"), code='invalid_date')
        
        return self.cleaned_data

    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({
                'class': 'form-control',
                'autocomplete': 'off'
            })

    
class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('email',)


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({
                'class': 'form-control',
                'autocomplete': 'off'
            })


class UserChangePassword(PasswordChangeForm):
    old_password = forms.CharField(label="Старый пароль", widget=forms.PasswordInput(attrs={'class': 'form-input'}))
    new_password1 = forms.CharField(label="Новый пароль", widget=forms.PasswordInput(attrs={'class': 'form-input'}))
    new_password2 = forms.CharField(label="Подтверждение пароля", widget=forms.PasswordInput(attrs={'class': 'form-input'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({
                'class': 'form-control',
                'autocomplete': 'off'
            })

class PasswordMixin:
    error_messages = {
        "password_mismatch": _("Пароли не совпадают"),
    }

    @staticmethod
    def create_password_fields(label1=_("Пароль"), label2=_("Подтвердите пароль")):
        password1 = forms.CharField(
            label=label1,
            required=False,
            strip=False,
            widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
        )
        password2 = forms.CharField(
            label=label2,
            required=False,
            widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
            strip=False,
        )
        return password1, password2


    def validate_passwords(
        self,
        password1_field_name="password1",
        password2_field_name="password2",
        usable_password_field_name="usable_password",
    ):
        usable_password = (
            self.cleaned_data.pop(usable_password_field_name, None) != "false"
        )
        self.cleaned_data["set_usable_password"] = usable_password
        password1 = self.cleaned_data.get(password1_field_name)
        password2 = self.cleaned_data.get(password2_field_name)

        if not usable_password:
            return self.cleaned_data

        if not password1 and password1_field_name not in self.errors:
            error = ValidationError(
                self.fields[password1_field_name].error_messages["required"],
                code="required",
            )
            self.add_error(password1_field_name, error)

        if not password2 and password2_field_name not in self.errors:
            error = ValidationError(
                self.fields[password2_field_name].error_messages["required"],
                code="required",
            )
            self.add_error(password2_field_name, error)

        if password1 and password2 and password1 != password2:
            error = ValidationError(
                self.error_messages["password_mismatch"],
                code="password_mismatch",
            )
            self.add_error(password2_field_name, error)

    def validate_password_for_user(self, user, password_field_name="password2"):
        password = self.cleaned_data.get(password_field_name)
        if password and self.cleaned_data["set_usable_password"]:
            try:
                password_validation.validate_password(password, user)
            except ValidationError as error:
                self.add_error(password_field_name, error)

    def set_password_and_save(self, user, password_field_name="password1", commit=True):
        if self.cleaned_data["set_usable_password"]:
            user.set_password(self.cleaned_data[password_field_name])
        else:
            user.set_unusable_password()
        if commit:
            user.save()
        return user

    
class UserRegisterForm(PasswordMixin ,forms.ModelForm):

    name = forms.CharField(max_length=60, label=_('Имя'), widget=forms.TextInput(attrs={
        'placeholder': 'Введите ваше имя',
        'class': 'form-control',
        'autocomplete': 'off'
    }))

    email = forms.EmailField(label=_("Электронная почта"), max_length=254, widget=forms.EmailInput(attrs={
        'placeholder': 'Введите ваш email',
        'class': 'form-control',
        'autocomplete': 'off'
    }))
    password1, password2 = PasswordMixin.create_password_fields()

    class Meta:
        model = User
        fields = ("email", "name")

    def clean(self):
        self.validate_passwords()
        return super().clean()

    def _post_clean(self):
        super()._post_clean()
        # Validate the password after self.instance is updated with form data
        # by super().
        self.validate_password_for_user(self.instance)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
            if hasattr(self, "save_m2m"):
                self.save_m2m()
        return user

    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields['email'].widget.attrs.update({"placeholder": 'Введите свой email'})
            self.fields['name'].widget.attrs.update({"placeholder": 'Ваше имя'})
            self.fields['password1'].widget.attrs.update({"placeholder": 'password123'})
            self.fields['password2'].widget.attrs.update({"placeholder": 'password123'})
            self.fields[field].widget.attrs.update({"class": "form-control", "autocomplete": "off"})

# class PasswordResetForm(PasswordResetFormCore):
#     email = forms.EmailField(max_length=254, widget=forms.TextInput(
#         attrs={
#             'class': 'form-control',
#             'id': 'email',
#             'placeholder': 'Email'
#         }
#     ))

#     def send_mail(self, subject_template_name, email_template_name, context, 
#                   from_email, to_email, html_email_template_name=None):
#         context['user'] = context['user'].id

#         send_mail.delay(subject_template_name=subject_template_name, 
#                         email_template_name=email_template_name,
#                         context=context, from_email=from_email, to_email=to_email,
#                         html_email_template_name=html_email_template_name)

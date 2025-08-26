from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager, UserManager
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator, MinLengthValidator
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class Furry(models.Model):
    worker_name = models.CharField("Имя работника", max_length=50)
    age = models.PositiveSmallIntegerField("Возраст", validators=[MinValueValidator(18)])
    image = models.ImageField("Фото", upload_to="furry")
    weight = models.FloatField("Вес", validators=[MinValueValidator(40.0)])
    height = models.PositiveSmallIntegerField("Рост", validators=[MinValueValidator(150)])
    work_experience = models.PositiveSmallIntegerField("Опыт работы", validators=[MinValueValidator(3)])

    def __str__(self) -> str:
        return f"{self.worker_name}, {self.age}"
    
    class Meta:
        verbose_name = "Фурри"
        verbose_name_plural = "Фуррилы"

class Hotels(models.Model):
    title = models.CharField(verbose_name="Название", max_length=50, null=False)
    description = models.TextField(verbose_name="Описание", null=False)
    is_booked = models.BooleanField(verbose_name="Забронировано", default=False)
    one_room = models.PositiveSmallIntegerField(verbose_name="Однокомнатная")
    double_room = models.PositiveSmallIntegerField(verbose_name="Двухкомнатная", default=0, blank=True)
    multi_room = models.PositiveSmallIntegerField(verbose_name="Многокомнатная", default=0, blank=True)
    amenities = models.TextField(verbose_name="Удобства", blank=True, null=True)
    adress = models.CharField(verbose_name="Адрес", max_length=50, null=False)
    price_per_night = models.PositiveSmallIntegerField(verbose_name="Цена за ночь", null=False)
    rating = models.PositiveSmallIntegerField(verbose_name="Рейтинг", default=0, validators=[MaxValueValidator(10), MinValueValidator(0)])
    worker = models.ManyToManyField(Furry, verbose_name="Работники", blank=True)
    is_animals = models.BooleanField(verbose_name="С животными", default=False)
    free_wi_fi = models.BooleanField("Бесплатный вай фай", default=False, )
    family = models.BooleanField("Семейный", default=False)
    meals = models.BooleanField("Бар/ресторан", default=False)
    spa = models.BooleanField("Спа услуги", default=False)
    conference_room = models.BooleanField("Конференц зал", default=False)
    parking = models.BooleanField("Парковка", default=False)

    def __str__(self) -> str:
        return self.title

    class Meta:
        verbose_name = "Отель"
        verbose_name_plural = "Отели"
        ordering = ["-rating"]

class HotelsImage(models.Model):
    belongs_to_hotel = models.ForeignKey(Hotels, verbose_name="Принадлежит отелю", on_delete=models.CASCADE)
    photos = models.ImageField("Картинки", upload_to="hotels")

    class Meta:
        verbose_name = "Интимка"
        verbose_name_plural = "Интимки"


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email, password, name, **extra_fields):
        """
        Create and save a user with the given username, email, and password.
        """
        if not email:
            raise ValueError("Пожалуйста укажите почту")
        email = self.normalize_email(email)
        # Lookup the real model class from the global app registry so this
        # manager method can be used in migrations. This is fine because
        # managers are by definition working on the real model.
   
        user = self.model(email=email, name=name, **extra_fields)
        user.password = make_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, name=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user( email, password, name, **extra_fields)

    def create_superuser(self, email, password, name, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self._create_user(email, password, name, **extra_fields)

    
class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField("Электронная почта",
        unique=True,
        max_length=255,
        blank=False
    )
    name = models.CharField("Имя пользователя", max_length=60, validators=[MinLengthValidator(5)])
    favorite = models.ManyToManyField(Hotels, verbose_name="Избранное", blank=True)
    is_staff = models.BooleanField(
        _("staff status"),
        default=False,
        help_text=_("Designates whether the user can log into this admin site."),
    )
    is_active = models.BooleanField(
        _("active"),
        default=True,
        help_text=_(
            "Designates whether this user should be treated as active. "
            "Unselect this instead of deleting accounts."
        ),
    )
    date_joined = models.DateTimeField(_("date joined"), default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    def __str__(self) -> str:
        return f"{self.email}, {self.name}"
    
    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

stars = (
    (0, "0"),
    (1, "1"),
    (2, "2"),
    (3, "3"),
    (4, "4"),
    (5, "5"),
    (6, "6"),
    (7, "7"),
    (8, "8"),
    (9, "9"),
    (10, "10"),
)

class Reservation(models.Model):
    person = models.ForeignKey(User, verbose_name="Забронировавший", on_delete=models.CASCADE)
    arrival_first_name = models.CharField("Имя", max_length=30)
    arrival_last_name = models.CharField("Фамилия", max_length=30)
    hotel = models.ForeignKey(Hotels, verbose_name="Забронированный отель", on_delete=models.CASCADE)
    arrival_date = models.DateField(verbose_name="Дата прибытия")
    date_of_dispatch = models.DateField(verbose_name="Дата отбытия")
    quantity_single_room = models.PositiveSmallIntegerField("Количество однокомнатных номеров", null=False)
    quantity_double_room = models.PositiveSmallIntegerField("Количество двухкомнатных номеров", default=0)
    quantity_multi_room = models.PositiveSmallIntegerField("Количество многокомнатных номеров", default=0)
    date_of_creating = models.DateTimeField("Время создания", default=timezone.now)

    def __str__(self) -> str:
        return f'{self.person}, {self.hotel}'
    
    class Meta:
        verbose_name = "Бронь"
        verbose_name_plural = "Брони"


class Review(models.Model):
    author = models.ForeignKey(User, verbose_name="Автор", on_delete=models.CASCADE)
    to_hotel = models.ForeignKey(Hotels, verbose_name="Отель", on_delete=models.CASCADE)
    content = models.TextField("Содержание")
    review_rating = models.SmallIntegerField("Рейтинг", default=0, choices=stars)
    posted_at = models.DateTimeField("Опубликован", default=timezone.now)

    def __str__(self) -> str:
        return f'{self.author}, {self.to_hotel}'
    
    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ["-posted_at"]


# Create your models here.

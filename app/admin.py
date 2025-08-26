from django.contrib import admin
from .models import *
from .forms import *
from django.utils.safestring import mark_safe

admin.site.register(User)

class HotelsImageInline(admin.TabularInline):
    model = HotelsImage

@admin.register(Hotels)
class HotelsAdmin(admin.ModelAdmin):
    form = ImageCreation
    inlines = [HotelsImageInline]

    list_display = ["title", "is_booked", "rating", "adress", "price_per_night"]
    search_fields = ('title', 'price_per_night')
    filter_horizontal = ()

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        form.save_photos(form.instance)


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['person', 'hotel', 'arrival_date']

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['author', 'to_hotel', 'review_rating']

@admin.register(Furry)
class FurryAdmin(admin.ModelAdmin):
    list_display = ['worker_name', 'age', 'weight', 'height', 'get_furry_image']
    search_fields = ('worker_name', 'work_experience')
    readonly_fields = ['get_furry_image']

    def get_furry_image(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" width="100">')
        
    get_furry_image.short_description = 'Загруженное фото'

# Register your models here.

from django.contrib import admin
from django.utils.html import format_html
from .models import TouristPlace, Favorite, Review


@admin.register(TouristPlace)
class TouristPlaceAdmin(admin.ModelAdmin):
    list_display   = ('display_image', 'name', 'city', 'category', 'rating', 'country')
    list_filter    = ('category', 'city', 'country', 'continent')
    search_fields  = ('name', 'city', 'semantic_description_ar', 'country')
    ordering       = ('-rating',)
    list_per_page  = 20

    fieldsets = (
        ('المعلومات الأساسية', {
            'fields': ('name', 'category', 'rating'),
            'description': 'الاسم والنوع والتقييم العام للمكان (0.0 – 5.0).',
        }),
        ('الموقع الجغرافي', {
            'fields': ('city', 'country', 'continent', 'latitude', 'longitude'),
            'classes': ('collapse',),
        }),
        ('المحتوى والوصف', {
            'fields': (
                'semantic_description',
                'semantic_description_ar',
                'description_en',
                'description_ar',
                'features',
                'interests',
            ),
        }),
        ('التفاصيل السياحية', {
            'fields': ('best_visit_season', 'budget_range', 'family_friendly'),
            'classes': ('collapse',),
        }),
        ('الوسائط والصور', {
            'fields': ('image_url', 'preview_image'),
        }),
        ('معلومات الاتصال', {
            'fields': ('address', 'opening_hours', 'phone'),
            'classes': ('collapse',),
        }),
    )

    readonly_fields = ('preview_image', 'date_added')

    def display_image(self, obj):
        if obj.image_url:
            return format_html(
                '<img src="{}" style="width:50px;height:50px;border-radius:5px;object-fit:cover;" />',
                obj.image_url,
            )
        return "لا توجد صورة"
    display_image.short_description = 'الصورة'

    def preview_image(self, obj):
        if obj.image_url:
            return format_html(
                '<img src="{}" style="max-width:300px;border-radius:10px;box-shadow:0 4px 8px rgba(0,0,0,0.1);" />',
                obj.image_url,
            )
        return "سيتم عرض المعاينة هنا عند إضافة رابط الصورة"
    preview_image.short_description = 'معاينة الصورة الحالية'


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display  = ('user', 'place', 'added_date')
    list_filter   = ('added_date',)
    search_fields = ('user__email', 'place__name')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display  = ('user', 'place', 'rating', 'review_date')
    list_filter   = ('rating', 'review_date')
    search_fields = ('user__email', 'place__name')
    ordering      = ('-review_date',)


admin.site.site_header  = "لوحة تحكم نظام التوصية السياحي"
admin.site.site_title   = "إدارة السياحة"
admin.site.index_title  = "مرحباً بك في بوابة الإدارة"

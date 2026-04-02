from django.contrib import admin

from apps.faces.models import FaceEmbedding, FaceProfile


class FaceEmbeddingInline(admin.TabularInline):
    model = FaceEmbedding
    extra = 0
    readonly_fields = ('created_at',)


@admin.register(FaceProfile)
class FaceProfileAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_watchlisted', 'watchlist_reason', 'created_at')
    list_filter = ('is_watchlisted',)
    search_fields = ('name', 'watchlist_reason')
    inlines = [FaceEmbeddingInline]

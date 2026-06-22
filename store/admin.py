from django.contrib import admin
from .models import Post, SiteBanner, Favorite, ProductVariant, ProductImage


admin.site.register(Post)
admin.site.register(SiteBanner)
admin.site.register(Favorite)
admin.site.register(ProductVariant)
admin.site.register(ProductImage)
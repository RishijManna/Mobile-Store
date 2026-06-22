from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.decorators import user_passes_test, login_required
from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
import json
import os

from .models import Post, ProductVariant, ProductImage, Favorite
from .forms import PostForm


# -------------------------------------------------
# HELPER
# -------------------------------------------------

def is_admin(user):
    return user.is_authenticated and user.is_superuser


# -------------------------------------------------
# HOME (with multi-category filter - OR logic for categories, AND logic with search)
# -------------------------------------------------

# -------------------------------------------------
# HOME (with multi-category filter - OR logic for categories, AND logic with search)
# -------------------------------------------------

def home(request):
    categories = request.GET.getlist('category')
    query = request.GET.get('q')

    posts = Post.objects.all()

    if categories and categories[0]:
        category_filter = Q()
        for category in categories:
            category_filter |= Q(category=category)
        posts = posts.filter(category_filter)

    if query:
        search_filter = Q(title__icontains=query) | Q(description__icontains=query) | Q(category__icontains=query)
        posts = posts.filter(search_filter)

    favorite_ids = request.session.get('favorites', [])
    
    # Get active banner for festivals/events
    try:
        from .models import SiteBanner
        active_banner = SiteBanner.objects.filter(is_active=True).first()
    except:
        # If SiteBanner model doesn't exist yet (before migration)
        active_banner = None

    return render(request, "home.html", {
        "posts": posts,
        "selected_categories": categories if categories else [],
        "favorite_ids": favorite_ids,
        "active_banner": active_banner  # <-- ADD THIS LINE
    })



# -------------------------------------------------
# TOGGLE FAVORITE (AJAX) - Accessible to everyone
# -------------------------------------------------

def toggle_favorite(request):

    if request.method == 'POST':

        try:
            data = json.loads(request.body)

            post_id = int(data.get('post_id'))

            favorites = request.session.get('favorites', [])

            # Toggle logic
            if post_id in favorites:

                favorites.remove(post_id)
                status = 'removed'

            else:

                favorites.append(post_id)
                status = 'added'

            # Save session explicitly
            request.session['favorites'] = favorites
            request.session.modified = True

            return JsonResponse({
                'status': status,
                'favorites': favorites
            })

        except Exception as e:

            return JsonResponse({
                'status': 'error',
                'message': str(e)
            })

    return JsonResponse({
        'status': 'error',
        'message': 'Invalid request'
    })

# -------------------------------------------------
# FAVORITES LIST PAGE - Accessible to everyone
# -------------------------------------------------

def favorites_list(request):

    favorites = request.session.get('favorites', [])

    posts = Post.objects.filter(id__in=favorites)

    return render(request, "favorites.html", {
        "posts": posts,
        "favorite_ids": favorites
    })


# -------------------------------------------------
# ADMIN DASHBOARD
# -------------------------------------------------

@user_passes_test(is_admin)
def admin_dashboard(request):
    posts = Post.objects.all()
    return render(request, 'admin_dashboard.html', {'posts': posts})


# -------------------------------------------------
# ADD POST
# -------------------------------------------------

@user_passes_test(is_admin)
def add_post(request):
    form = PostForm()
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save()
            
            colors = request.POST.getlist("color[]")
            storages = request.POST.getlist("storage[]")
            rams = request.POST.getlist("ram[]")
            battery_capacities = request.POST.getlist("battery_capacity[]")
            prices = request.POST.getlist("price[]")
            discounts = request.POST.getlist("discount_percent[]")
            descriptions = request.POST.getlist("variant_description[]")
            
            for i in range(len(colors)):
                storage_value = storages[i] if storages[i] else None
                ram_value = rams[i] if rams[i] else None
                battery_value = battery_capacities[i] if battery_capacities[i] else None
                
                variant = ProductVariant.objects.create(
                    post=post,
                    color=colors[i],
                    storage=storage_value,
                    ram=ram_value,
                    battery_capacity=battery_value,
                    price=float(prices[i]),
                    discount_percent=float(discounts[i]),
                    description=descriptions[i],
                )
                
                images = request.FILES.getlist(f"images_{i}")
                for img in images:
                    ProductImage.objects.create(variant=variant, image=img)
                    
            return redirect("admin_dashboard")
            
    return render(request, "add_post.html", {"form": form})


# -------------------------------------------------
# EDIT POST
# -------------------------------------------------

@user_passes_test(is_admin)
def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    variants = ProductVariant.objects.filter(post=post).prefetch_related("images")
    form = PostForm(instance=post)
    
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            # Handle cover image deletion
            if request.POST.get('delete_cover_image') == 'yes':
                if post.cover_image:
                    if os.path.isfile(post.cover_image.path):
                        os.remove(post.cover_image.path)
                    post.cover_image = None
                    
            post = form.save()
            
            # Handle deleted variant images
            deleted_image_ids = request.POST.get('deleted_image_ids', '')
            if deleted_image_ids:
                ids_to_delete = [int(id) for id in deleted_image_ids.split(',') if id]
                for image_id in ids_to_delete:
                    try:
                        img = ProductImage.objects.get(id=image_id)
                        if img.image and os.path.isfile(img.image.path):
                            os.remove(img.image.path)
                        img.delete()
                    except ProductImage.DoesNotExist:
                        pass
            
            # Handle variants
            existing_ids = set(variants.values_list("id", flat=True))
            submitted_ids = set()
            variant_ids_list = request.POST.getlist("variant_ids[]")
            
            for vid in variant_ids_list:
                if vid and vid.strip():
                    try:
                        submitted_ids.add(int(vid))
                    except ValueError:
                        pass
            
            # Delete removed variants
            deleted_ids = existing_ids - submitted_ids
            if deleted_ids:
                for variant_id in deleted_ids:
                    try:
                        variant = ProductVariant.objects.get(id=variant_id)
                        for img in variant.images.all():
                            if img.image and os.path.isfile(img.image.path):
                                os.remove(img.image.path)
                        variant.delete()
                    except ProductVariant.DoesNotExist:
                        pass
            
            colors = request.POST.getlist('color[]')
            storages = request.POST.getlist('storage[]')
            rams = request.POST.getlist('ram[]')
            battery_capacities = request.POST.getlist('battery_capacity[]')
            prices = request.POST.getlist('price[]')
            discounts = request.POST.getlist('discount_percent[]')
            descriptions = request.POST.getlist('variant_description[]')
            variant_ids = request.POST.getlist("variant_ids[]")
            total_variants = len(colors)
            
            for i in range(total_variants):
                storage_value = storages[i] if storages[i] else None
                ram_value = rams[i] if rams[i] else None
                battery_value = battery_capacities[i] if battery_capacities[i] else None
                
                existing_variant_id = None
                if i < len(variant_ids) and variant_ids[i] and variant_ids[i].strip():
                    try:
                        existing_variant_id = int(variant_ids[i])
                    except ValueError:
                        pass
                
                if existing_variant_id:
                    try:
                        variant = ProductVariant.objects.get(id=existing_variant_id)
                        variant.color = colors[i]
                        variant.storage = storage_value
                        variant.ram = ram_value
                        variant.battery_capacity = battery_value
                        variant.price = float(prices[i])
                        variant.discount_percent = float(discounts[i])
                        variant.description = descriptions[i]
                        variant.save()
                    except ProductVariant.DoesNotExist:
                        variant = ProductVariant.objects.create(
                            post=post, color=colors[i], storage=storage_value,
                            ram=ram_value, battery_capacity=battery_value,
                            price=float(prices[i]), discount_percent=float(discounts[i]),
                            description=descriptions[i],
                        )
                else:
                    variant = ProductVariant.objects.create(
                        post=post, color=colors[i], storage=storage_value,
                        ram=ram_value, battery_capacity=battery_value,
                        price=float(prices[i]), discount_percent=float(discounts[i]),
                        description=descriptions[i],
                    )
                
                images = request.FILES.getlist(f"images_{i}")
                for img in images:
                    ProductImage.objects.create(variant=variant, image=img)
                    
            messages.success(request, "Product updated successfully")
            return redirect('admin_dashboard')
            
    return render(request, 'edit_post.html', {
        'form': form,
        'variants': variants,
        'post': post
    })


# -------------------------------------------------
# DELETE POST
# -------------------------------------------------

@user_passes_test(is_admin)
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    post.delete()
    return redirect('admin_dashboard')


# -------------------------------------------------
# SEARCH
# -------------------------------------------------

def search(request):
    query = request.GET.get('q')
    results = Post.objects.none()
    if query:
        results = Post.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(category__icontains=query)
        )
    return render(request, 'search_results.html', {'results': results, 'query': query})


# -------------------------------------------------
# PRODUCT DETAIL
# -------------------------------------------------

def product_detail(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    variants = ProductVariant.objects.filter(post=post).prefetch_related("images")
    
    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, post=post).exists()
        
    return render(request, 'product_detail.html', {
        'post': post,
        'variants': variants,
        'is_favorite': is_favorite
    })


# -------------------------------------------------
# LOGIN
# -------------------------------------------------

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_superuser:
            auth_login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Invalid credentials or not an admin')
    return render(request, 'login.html')


# -------------------------------------------------
# LOGOUT
# -------------------------------------------------

def logout_view(request):
    auth_logout(request)
    return redirect("home")
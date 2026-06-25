from django.contrib import admin
from .models import Department, UserProfile, Order
# Register your models here.

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display=['id','name']
    search_fields=['name']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display=['id','user','department','role']
    list_filter=['role','department']
    search_fields=['use__username']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display=['id','customer_name','owner','department','status','total_amount','created_at']
    list_filter=['customer_name','customer_phone','product_name']
    search_fields= ['status','department']
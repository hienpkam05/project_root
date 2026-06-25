from rest_framework.permissions import BasePermission
from .models import UserProfile

def get_user_profile(user):
    try:
        return user.profile
    except UserProfile.DoesNotExist:
        return None
    
def is_admin(user):
    if user.is_superuser or user.is_staff:
        return True
    
    profile =get_user_profile(user)
    return profile and profile.role == UserProfile.ROLL_ADMIN

def is_sale_staff(user):
    profile= get_user_profile(user)
    return profile and profile.role == UserProfile.ROLL_SALE_STAFF

def is_sale_manager(user):
    profile = get_user_profile(user)
    return profile and profile.role == UserProfile.ROLL_SALE_MANAGER

def is_accountant(user):
    profile= get_user_profile(user)
    return profile and profile.role == UserProfile.ROLL_ACCOUNTANT

class CanAccessOrder(BasePermission):
    def has_object_permission(self, request, view, obj):
        user= request.user
        if is_admin(user):
            return True
        
        if is_sale_staff(user):
            return obj.owner ==user
        
        if is_sale_manager(user):
            profile = get_user_profile(user)
            return obj.department == profile.department
        
        if is_accountant(user):
            return obj.status in ["approved","paid"]
        return False
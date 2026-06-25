from rest_framework.permissions import BasePermission
from .models import UserProfile

def get_user_profile(user): # láy 1 user 
    try: # Nếu user không có profile, trả về None 
        return user.profile
    except UserProfile.DoesNotExist:
        return None
# Các hàm kiểm tra vai trò
# kiểm tra user có phải admin không 
def is_admin(user):
    if user.is_superuser or user.is_staff:
        return True
    
    profile =get_user_profile(user)
    return profile and profile.role == UserProfile.ROLL_ADMIN

#Trả về True nếu role của user là sale_staff
def is_sale_staff(user):
    profile= get_user_profile(user)
    return profile and profile.role == UserProfile.ROLL_SALE_STAFF

# Trả về True nếu role của user là sale_manager
def is_sale_manager(user):
    profile = get_user_profile(user)
    return profile and profile.role == UserProfile.ROLL_SALE_MANAGER

# Trả về True nếu role của user là accountant
def is_accountant(user):
    profile= get_user_profile(user)
    return profile and profile.role == UserProfile.ROLL_ACCOUNTANT

# Đây là class permission của DRF
class CanAccessOrder(BasePermission):
    # has_object_permission kiểm tra quyền trên
    # 1 object cụ thể (obj là Order)
    def has_object_permission(self, request, view, obj):
        user = request.user

        #admin đc phép truy cập tất cả đơn hàng
        if is_admin(user):
            return True
        
        # sale staff chỉ có quyền với đơn hàng do chính họ tạo
        # Nếu order không thuộc họ thì trả False
        if is_sale_staff(user):
            return obj.owner == user
        
        #sale manager được quyền với các đơn hàng thuộc cùng phòng ban
        if is_sale_manager(user):
            profile = get_user_profile(user)
            return obj.department == profile.department
        
        # Kế toán chỉ được xem đơn hàng đã được duyệt hoặc đã thanh toán 
        if is_accountant(user):
            return obj.status in ["approved","paid"]
        
        # nếu không thuộc vai trò nào 
        return False
    
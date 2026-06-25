from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class Department(models.Model):
    name= models.CharField(max_length=100,unique=True)

    def __str__(self):
        return self.name
class UserProfile(models.Model):
    ROLL_SALE_STAFF = "sale_staff"
    ROLL_SALE_MANAGER="sale_manager"
    ROLL_ACCOUNTANT="accountant"
    ROLL_ADMIN="admin"
    ROLL_CHOICES=[
        (ROLL_SALE_STAFF, "Nhân viên kinh doanh"),
        (ROLL_SALE_MANAGER,"Trưởng phòng kinh doanh"),
        (ROLL_ACCOUNTANT,"Kế toán"),
        (ROLL_ADMIN,"Admin"),
    ]
    user= models.OneToOneField(
        User,
        on_delete= models.CASCADE,
        related_name='profile'
    )
    department= models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users"
    )
    role= models.CharField(
        max_length=50,
        choices=ROLL_CHOICES,
        default=ROLL_SALE_STAFF
    )
    def __str__(self):
        return f"{self.user.username} - {self.role}"
    
class Order(models.Model):
    STATUS_DRAFT="draft"
    STATUS_PENDING="pending_approval"
    STATUS_APPROVED= "approved"
    STATUS_REJECTED= "rejected"
    STATUS_PAID= "paid"
    STATUS_CANCELLED="cancelled"

    STATUS_CHOICES=[
        (STATUS_DRAFT,"Nháp"),
        (STATUS_PENDING,"Chờ duyệt"),
        (STATUS_APPROVED,"Đã duyệt"),
        (STATUS_REJECTED,"Từ chối"),
        (STATUS_PAID,"Đã thanh toán"),
        (STATUS_CANCELLED,"Đã hủy"),
    ]
    owner= models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="order"
    )
    department= models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders"
    )
    customer_name= models.CharField(max_length=150)
    customer_phone= models.CharField(max_length=20)
    customer_address= models.CharField(max_length=255, blank=True)
    product_name= models.CharField(max_length=150)
    quantity= models.PositiveIntegerField(default=1)
    # PositiveIntegerField chỉ chấp nhận giá trị ko âm 
    total_amount= models.DecimalField(
        max_digits=12, # tổng số chữ số tối đa gồm cả phân nguyên và phần thập phân
        decimal_places=2 # số chữ số sau số phẩy
    )
    # DecimalField đây là trường số thập phân cố định 
    
    note= models.TextField(blank=True)

    status= models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default= STATUS_DRAFT
    )
    created_at= models.DateTimeField(auto_now_add=True)
    updated_at= models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order # {self.id} - {self.customer_name}"
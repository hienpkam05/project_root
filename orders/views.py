from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
# Create your views here.
from .models import Department,UserProfile, Order
from .serializers import DepartmentSerializer, UserProfileSerializer, OrderSerializer
from .permissions import CanAccessOrder,get_user_profile, is_admin, is_accountant, is_sale_manager, is_sale_staff

class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        profile = getattr(user, "profile", None)

        return Response({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": profile.role if profile else None,
            "department_name": profile.department.name if profile and profile.department else None,
        })
class DepartmentViewSet(viewsets.ModelViewSet):
    queryset= Department.objects.all()
    serializer_class= DepartmentSerializer
    permission_classes= [IsAuthenticated]

class UserProfileViewSer(viewsets.ModelViewSet):
    queryset= UserProfile.objects.select_related("user","department").all()
    serializer_class= UserProfileSerializer
    permission_classes= [IsAuthenticated]

class OrderViewSet(viewsets.ModelViewSet):
    serializer_class= OrderSerializer
    permission_classes= [IsAuthenticated, CanAccessOrder]

    #Lọc dữ liệu đơn hàng phù hợp với từng vai trò người dùng
    def get_queryset(self):
        user= self.request.user
        profile= get_user_profile(user)

        queryset= Order.objects.select_related("owner","department").all()

        if is_admin(user):
            return queryset
        if not profile:
            return Order.objects.none()
        
        if is_sale_staff(user):
            return queryset.filter(owner=user)
        
        if is_sale_manager(user):
            return queryset.filter(department= profile.department)
        
        if is_accountant(user):
            return queryset.filter(status__in= [
                Order.STATUS_APPROVED,
                Order.STATUS_PAID,
            ])
        return Order.objects.none()
    
    # Hàm tự động gắn thông tin hệ thống khi tạo đơn hàng mới
    def perform_create(self, serializer):
        user= self.request.user # lấy user đang đăng nhập
        profile= get_user_profile(user) #lấy UserProfile của user
        serializer.save(
            owner=user,
            department=profile.department,
            status= Order.STATUS_DRAFT,
        )
    
    # Hàm tạo đơn hàng mới (NVKD || Admin)
    def create(self, request, *args, **kwargs):
        if not is_sale_staff(request.user) and not is_admin(request.user):
            return Response({
                "status": "error",
                "message": "Chỉ nhân viên kinh doanh hoặc admin đc tạo đơn hàng"
            },status= status.HTTP_403_FORBIDDEN)
        serializer= self.get_serializer(data=request.data) # Chuẩn bị dữ liệu
        serializer.is_valid(raise_exception=True) # kiểm tra dữ liệu
        self.perform_create(serializer) # lưu dữ liệu 

        return Response({
            "status": "succes",
            "message": "Tạo đơn hàng thành công",
            "data" : serializer.data
        },status=status.HTTP_201_CREATED)
    
    # Cập nhật tất
    def update(self, request, *args, **kwargs): # pk nằm trong kwargs
        order= self.get_object()
        if is_admin(request.user):
            return super().update(request,*args,**kwargs)
        if order.owner != request.user:
            return Response({
                "status":"error",
                "message": "Bạn chỉ được sửa đơn hàng của chính mình."
            },status=status.HTTP_403_FORBIDDEN)
        if order.status not in [
            Order.STATUS_DRAFT,
            Order.STATUS_REJECTED,
        ]:
            return Response({
                "status": "error",
                "message": "Chỉ được sửa đơn ở trạng thái nháp hoặc bị từ chối."
            },status=status.HTTP_400_BAD_REQUEST)
        
        return super().update(request,*args,**kwargs)
    
    #cập nhật 1 phần
    def partial_update(self, request, *args, **kwargs):
        order= self.get_object()

        if is_admin(request.user):
            return super().partial_update(request,*args,**kwargs)
        if order.owner != request.user:
            return Response({
                "status":"error",
                "message": "Bạn chỉ được sửa đơn hàng của chính mình."
            },status=status.HTTP_403_FORBIDDEN)
        if order.status not in [
            Order.STATUS_DRAFT,
            Order.STATUS_REJECTED,
        ]:
            return Response({
                "status":"error",
                "message": "Chỉ được sửa đơn ở trạng thái nháp hoặc bị từ chối."
            },status=status.HTTP_400_BAD_REQUEST)

        return super().partial_update(request, *args, **kwargs)
    
    # Xóa đơn hàng
    def destroy(self, request, *args, **kwargs):
        order= self.get_object()
        if not is_admin(request.user):
            return Response({
                "status":"error",
                "message": "Chỉ admin được xóa đơn hàng."
            },status=status.HTTP_403_FORBIDDEN)
        order.delete()
        return Response({
            "status":"success",
            "message": "Xóa đơn hàng thành công."
        }, status=status.HTTP_200_OK)
    
    # Nghiệp vụ gửi đơn lên trưởng phòng duyệt
    # tạo thêm một API phụ cho đơn hàng
    @action(detail=True, methods=["post"],url_path="submit")
    def submit(self,request, pk=None):
        order= self.get_object()
        if order.owner != request.user and not is_admin(request.user):
            return Response({
                "status":"error",
                "message": "Bạn chỉ được gửi duyệt đơn của chính mình."
            },status=status.HTTP_403_FORBIDDEN)
        if order.status not in[
            Order.STATUS_DRAFT,
            Order.STATUS_REJECTED,
        ]:
            return Response({
                "status":"error",
                "message": "Chỉ đơn nháp hoặc bị từ chối mới được gửi duyệt."
            },status=status.HTTP_400_BAD_REQUEST)
        order.status = Order.STATUS_PENDING
        order.save(update_fields=["status","updated_at"])

        serializer= self.get_serializer(order)

        return Response({
            "status": "success",
            "message": "Gửi đơn hàng lên trưởng phòng duyệt thành công.",
            "data": serializer.data
        },status=status.HTTP_200_OK)
    
    @action(detail=True,methods=["post"], url_path="approve")
    def approve(self,request, pk=None):
        order= self.get_object()
        profile= get_user_profile(request.user)

        if not  is_admin(request.user):
            if not is_sale_manager(request.user):
                return Response({
                    "status":"error",
                    "message": "Chỉ trưởng phòng kinh doanh được duyệt đơn."
                },status=status.HTTP_403_FORBIDDEN)
            if order.department != profile.department:
                return Response({
                    "status":'error',
                    "message": "Bạn chỉ được duyệt đơn của phòng mình."
                },status=status.HTTP_403_FORBIDDEN)
        if order.status != Order.STATUS_PENDING:
            return Response({
                "status":"error",
                "message": "Chỉ đơn hàng chờ phê duyệt mới được duyệt"
            },status=status.HTTP_400_BAD_REQUEST)
        
        order.status= Order.STATUS_APPROVED
        order.save(update_fields=["status","updated_at"])
        serializer= self.get_serializer(order)

        return Response({
            "status":"success",
            "message": "Duyệt đơn hàng thành công.",
            "data": serializer.data
        },status=status.HTTP_200_OK)
    
    @action(detail= True, methods=["post"], url_path="reject")
    def reject(self,request,pk=None):
        order= self.get_object()
        profile= get_user_profile(request.user)
        if not is_admin(request.user):
            if not is_sale_manager(request.user):
                return Response({
                    "status": "error",
                    "message":"Chỉ trưởng phòng kinh doanh được từ chối đơn hàng."
                },status=status.HTTP_403_FORBIDDEN)
            if order.deparment != profile.department:
                return Response({
                    "status": "error",
                    "message": "Bạn chỉ được từ chối đơn của phòng mình."
                },status=status.HTTP_403_FORBIDDEN)
        if order.status != Order.STATUS_PENDING:
            return Response({
                "status": "error",
                "Message": "Chỉ đơn đang chờ duyệt mới được từ chối"
            },status=status.HTTP_400_BAD_REQUEST)
        order.status= Order.STATUS_REJECTED
        order.save(update_fields= ["status","update_at"])
        serializer= self.get_serializer(order)

        return Response({
            "status":"success",
            "message":"Từ chôi đơn hàng thành công.",
            "data":serializer.data
        },status=status.HTTP_200_OK)
    @action(detail=True, methods=["post"], url_path="mark-paid")
    def mark_paid(self,request,pk= None):
        order= self.get_object()
        if not is_accountant(request.user) and not is_admin(request.user):
            return Response({
                "status": "error",
                "message": " Chỉ kế toán hoặc admin được xác nhân đã thanh toán"
            }, status=status.HTTP_403_FORBIDDEN)
        if order.status != Order.STATUS_APPROVED:
            return Response({
                "status": "error",
                "message": "Chỉ đơn đã duyệt mới được xác nhận thanh toán."
            },status=status.HTTP_400_BAD_REQUEST)
        
        order.status= Order.STATUS_PAID
        order.save(update_fields= ["status","updated_at"])
        serializer= self.get_serializer(order)

        return Response({
            "status": "succes",
            "message":"'Xác nhận thanh toán thành công.",
            "data":serializer.data
        },status=status.HTTP_200_OK)
    
    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self,request,pk=None):
        order = self.get_object()

        if order.owner != request.user and not is_admin(request.user):
            return Response({
                "status":"success",
                "message": "Bạn chỉ được hủy đơn của chính mình."
            },status=status.HTTP_403_FORBIDDEN)
        if order.status in [
            Order.STATUS_APPROVED,
            Order.STATUS_PAID,
        ]:
            return Response({
                "status":"error",
                "message": "Hủy đơn hàng không thành công."
            },status=status.HTTP_400_BAD_REQUEST)
        
        order.status= Order.STATUS_CANCELLED
        order.save(update_fields=["status", "updated_at"])
        serializer= self.get_serializer(order)

        return Response({
            "status":"success",
            "message":  "Hủy đơn hàng thành công",
            "data": serializer.data
        },status=status.HTTP_200_OK)


        
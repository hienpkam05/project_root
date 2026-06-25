# from django.shortcuts import render
# from rest_framework import viewsets, status
# from rest_framework.permissions import IsAuthenticated
# from rest_framework.decorators import action
# from rest_framework.response import Response
# # Create your views here.
# from .models import Department,UserProfile, Order
# from .serializers import DepartmentSerializer, UserProfileSerializer, OrderSerializer
# from .permissions import CanAccessOrder,get_user_profile, is_admin, is_accountant, is_sale_manager, is_sale_staff

# class DepartmentViewSet(viewsets.ModelViewSet):
#     queryset= Department.objects.all()
#     serializer_class= DepartmentSerializer
#     permission_classes= [IsAuthenticated]

# class UserProfileViewSer(viewsets.ModelViewSet):
#     queryset= UserProfile.objects.select_related("user","department").all()
#     serializer_class= UserProfileSerializer
#     permission_classes= [IsAuthenticated]

# class OrderViewSet(viewsets.ModelViewSet):
#     serializer_class= OrderSerializer
#     permission_classes= [IsAuthenticated, CanAccessOrder]

#     def get_queryset(self):
#         user= self.request.user
#         profile= get_user_profile(user)

#         queryset= Order.objects.select_related("owner","department").all()

#         if is_admin(user):
#             return queryset
#         if not profile:
#             return Order.objects.none()
        
#         if is_sale_staff(user):
#             return queryset.filter(owner=True)
        
#         if is_sale_manager(user):
#             return queryset.filter(department= profile.department)
        
#         if is_accountant(user):
#             return queryset.filter(status__in= [
#                 Order.STATUS_APPROVED,
#                 Order.STATUS_PAID,
#             ])
#         return Order.objects.none()
    
#     def perform_create(self, serializer):
#         user= self.request.user
#         profile= get_user_profile(user)
#         serializer.save(
#             owner=user,
#             department=profile.department,
#             status= Order.STATUS_DRAFT,
#         )
    
#     def create(self, request, *args, **kwargs):
#         if not is_sale_staff(request.user) and not is_admin(request.user):
#             return Response({
#                 "status": "error",
#                 "message": "Chỉ nhân viên kinh doanh hoặc admin đc tạo đơn hàng"
#             },status= status.HTTP_403_FORBIDDEN)
#         serializer= self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         self.perform_create(serializer)

#         return Response({
#             "status": "succes",
#             "message": "Tạo đơn hàng thành công",
#             "data" : serializer.data
#         },status=status.HTTP_201_CREATED)
    
from rest_framework import serializers
from .models import Department,UserProfile,Order


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model= Department
        fields= ["id","name"]

class UserProfileSerializer(serializers.ModelSerializer):
    username=serializers.CharField(
        source="user.username",
        read_only=True
    )
    department_name=serializers.CharField(
        source="department.name",
        read_only=True
    )
    class Meta:
        model= UserProfile
        fields= ["id","username",'department','department_name','role']

class OrderSerializer(serializers.ModelSerializer):
    owner_username=serializers.CharField(
        source= "owner.username",
        read_only= True
    )
    department_name= serializers.CharField(
        source="department.name",
        read_only=True
    )
    class Meta:
        model= Order
        fields= ["id","owner","owner_username",
                "department","department_name",
                "customer_name","customer_phone",
                "customer_address","product_name",
                "total_amount","quality","note",
                "status","created_at","updated_at",]
        read_only_fields=["id","owner","department","status","created_at","updated_at"]
        
    def validate_quality(self,value):
        if value <0 :
            raise serializers.ValidationError(
                "Số lượng phải >0."
            )
        return value
    def validate_total_amount(self,value):
        if value <0 :
            raise serializers.ValidationError(
                "Tổng tiền phải >0."
            )
        return value
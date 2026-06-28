from rest_framework import serializers
from account.models import User,Profile
from django.utils.encoding import smart_str, force_bytes, DjangoUnicodeDecodeError
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from account.utils import Util


# serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
import re
from datetime import date

from rest_framework import serializers
from django.contrib.auth import authenticate

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
  # We are writing this becoz we need confirm password field in our Registratin Request
  password2 = serializers.CharField(style={'input_type':'password'}, write_only=True)
  class Meta:
    model = User
    fields=['email', 'name', 'password', 'password2']
    extra_kwargs={
      'password':{'write_only':True}
    }

  # Validating Password and Confirm Password while Registration
  def validate(self, attrs):
    password = attrs.get('password')
    password2 = attrs.get('password2')
    if password != password2:
      raise serializers.ValidationError("Password and Confirm Password doesn't match")
    return attrs

  def create(self, validate_data):
    return User.objects.create_user(**validate_data)

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField(
        max_length=255,
        required=True,
        error_messages={
            'required': 'Email is required',
            'blank': 'Email cannot be blank',
            'invalid': 'Pleppase enter a valid email address'
        }
    )
    password = serializers.CharField(
        max_length=128,
        required=True,
        write_only=True,
        style={'input_type': 'password'},
        error_messages={
            'required': 'Password is required',
            'blank': 'Password cannot be blank'
        }
    )

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')
        
        # Check if user exists
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({
                'email': 'No user found with this email address'
            })
        
        # Check password
        if not user.check_password(password):
            raise serializers.ValidationError({
                'password': 'Incorrect password'
            })
        data['user'] = user
     
        return data
        
    # class Meta:
    #   model = User
    #   fields = ['email', 'password']



# class UserProfileSerializer(serializers.ModelSerializer):
#   class Meta:
#     model = User
#     fields = ['id', 'email', 'name']

class UserProfileSerializer(serializers.ModelSerializer):
  # class Meta:
  #   model = User
  #   fields = ['id', 'email', 'name', 'is_active', 'created_at']

  class Meta:
        model = Profile
        fields = [
            # Basic info
            'id',
            # 'username',
            'name',
            # 'full_name',           # Computed
            'age',                 # Computed

            # Contact info
            # 'phone_number',
            # 'address',
            # 'city',
            # 'state',
            # 'country',
            # 'zip_code',

            # Profile details
            # 'profile_picture',
            # 'bio',
            # 'website',
            # 'twitter_handle',
            # 'github_handle',
            # 'linkedin_url',

            # Preferences
            # 'language',
            # 'timezone',
            # 'theme_preference',
            # 'email_notifications',
            # 'push_notifications',
            
            # Timestamps
            # 'date_joined',
            # 'last_login',
            # 'last_activity'
            

            # Status
            # 'is_active',
            # 'is_verified',
            # 'is_profile_complete',  # Computed
            
            # Password fields (write-only)
            # 'current_password',
            # 'new_password',
            # 'confirm_new_password',

            # Status
            # 'is_active',
            # 'is_verified',
            # 'is_profile_complete',  # Computed
            
            # Password fields (write-only)
            # 'current_password',
            # 'new_password',
            # 'confirm_new_password',
            ]


  read_only_fields = [
            'id',
            'email',
            'username',
            'date_joined',
            'last_login',
            'last_activity',
            'is_active',
            'is_verified',
        ]
        
  extra_kwargs = {
            'profile_picture': {'required': False, 'allow_null': True},
            'bio': {'required': False, 'allow_blank': True},
            'website': {'required': False, 'allow_blank': True},
            'phone_number': {'required': False, 'allow_blank': True},
            'address': {'required': False, 'allow_blank': True},
            'city': {'required': False, 'allow_blank': True},
            'state': {'required': False, 'allow_blank': True},
            'country': {'required': False, 'allow_blank': True},
            'zip_code': {'required': False, 'allow_blank': True},
            'first_name': {'required': False, 'allow_blank': True},
            'last_name': {'required': False, 'allow_blank': True},
            'name': {'required': False, 'allow_blank': True},
        }


  # Computed fields (not in model)
#   full_name = serializers.SerializerMethodField()
  age = serializers.SerializerMethodField()
#   is_profile_complete = serializers.SerializerMethodField()

  # Additional fields for password change
#   current_password = serializers.CharField(
#         write_only=True,
#         required=False,
#         style={'input_type': 'password'}
#     )
#   new_password = serializers.CharField(
    
#         write_only=True,
#         required=False,
#         style={'input_type': 'password'}
#     )
#   confirm_new_password = serializers.CharField(
#         write_only=True,
#         required=False,
#         style={'input_type': 'password'})
  
# ========== COMPUTED FIELDS ==========

#   def get_full_name(self, obj):
#         """Get user's full name"""
#         if obj.first_name and obj.last_name:
#             return f"{obj.first_name} {obj.last_name}"
#         return obj.name or obj.username or obj.email
    
  def get_age(self, obj):
        """Calculate user's age from birth_date"""
        if hasattr(obj, 'birth_date') and obj.birth_date:
            today = date.today()
            age = today.year - obj.birth_date.year - (
                (today.month, today.day) < (obj.birth_date.month, obj.birth_date.day)
            )
            return age
        return None
  
#   def get_is_profile_complete(self, obj):
#         """Check if user profile is complete"""
#         required_fields = ['name', 'email', 'phone_number', 'location']
#         for field in required_fields:
#             if not getattr(obj, field, None):
#                 return False
#         return True
  # ========== FIELD-LEVEL VALIDATIONS ==========
  def validate_phone_number(self, value):
        """Validate phone number format"""
        if value:
            # Remove all non-numeric characters
            cleaned = re.sub(r'[^\d+]', '', value)
            
            # Check minimum length
            if len(cleaned) < 10:
                raise serializers.ValidationError(
                    "Phone number must be at least 10 digits"
                )
            
            # Check maximum length
            if len(cleaned) > 15:
                raise serializers.ValidationError(
                    "Phone number is too long"
                )
        return value
  def validate_website(self, value):
        """Validate and normalize website URL"""
        if value:
            # Add https:// if missing
            if not value.startswith(('http://', 'https://')):
                value = f"https://{value}"
            
            # Validate URL format (simple check)
            if not re.match(r'^https?://[^\s]+$', value):
                raise serializers.ValidationError(
                    "Please enter a valid URL"
                )
        return value
  
  def validate_twitter_handle(self, value):
        """Validate Twitter handle"""
        if value:
            # Remove @ if present
            value = value.lstrip('@')
            
            # Check format
            if not re.match(r'^[A-Za-z0-9_]{1,15}$', value):
                raise serializers.ValidationError(
                    "Invalid Twitter handle (max 15 characters, alphanumeric and underscore)"
                )
        return value
  
  def validate_github_handle(self, value):
        """Validate GitHub username"""
        if value:
            if not re.match(r'^[A-Za-z0-9-]{1,39}$', value):
                raise serializers.ValidationError(
                    "Invalid GitHub username"
                )
        return value
  
  def validate_linkedin_url(self, value):
        """Validate LinkedIn URL"""
        if value:
            if not value.startswith(('https://www.linkedin.com/in/', 'https://linkedin.com/in/')):
                raise serializers.ValidationError(
                    "Please enter a valid LinkedIn profile URL"
                )
        return value
  
  def validate_zip_code(self, value):
        """Validate zip/postal code"""
        if value:
            # Basic zip code validation (US format)
            if not re.match(r'^\d{5}(-\d{4})?$', value):
                raise serializers.ValidationError(
                    "Please enter a valid ZIP code (e.g., 12345 or 12345-6789)"
                )
        return value
  
  # ========== PASSWORD VALIDATION ==========
  def validate_current_password(self, value):
        """Validate current password"""
        if value:
            user = self.instance
            if not user.check_password(value):
                raise serializers.ValidationError(
                    "Current password is incorrect"
                )
        return value
  
  def validate_new_password(self, value):
        """Validate new password strength"""
        if value:
            # Check minimum length
            if len(value) < 8:
                raise serializers.ValidationError(
                    "Password must be at least 8 characters long"
                )
            
            # Check for number
            if not any(char.isdigit() for char in value):
                raise serializers.ValidationError(
                    "Password must contain at least one number"
                )
            
            # Check for uppercase
            if not any(char.isupper() for char in value):
                raise serializers.ValidationError(
                    "Password must contain at least one uppercase letter")
            
              # Check for lowercase
            if not any(char.islower() for char in value):
                raise serializers.ValidationError(
                    "Password must contain at least one lowercase letter"
                )
            
            # Check for special character
            if not any(char in "!@#$%^&*()_+-=[]{}|;:,.<>?" for char in value):
                raise serializers.ValidationError(
                    "Password must contain at least one special character"
                )
        return value
  
  # ========== OBJECT-LEVEL VALIDATION ==========
  def validate(self, data):
        """
        Cross-field validation
        """
        # Check password confirmation
        new_password = data.get('new_password')
        confirm_new_password = data.get('confirm_new_password')
        
        if new_password or confirm_new_password:
            if not new_password:
                raise serializers.ValidationError({
                    'new_password': 'New password is required'
                })
            
            if not confirm_new_password:
                raise serializers.ValidationError({
                    'confirm_new_password': 'Please confirm your new password'
                })
            
            if new_password != confirm_new_password:
                raise serializers.ValidationError({
                    'confirm_new_password': 'Passwords do not match'
                })
            
            # Current password is required when changing password
            if not data.get('current_password'):
                raise serializers.ValidationError({
                    'current_password': 'Current password is required to change password'
                })
        
        # If both first_name and last_name provided, update name
        if 'first_name' in data and 'last_name' in data:
            if data['first_name'] and data['last_name']:
                data['name'] = f"{data['first_name']} {data['last_name']}".strip()
        
        return data
                    



# serializers.py


class UserChangePasswordSerializer(serializers.Serializer):
    """
    Serializer for changing user password
    """
    # ✅ Add current_password for security
    current_password = serializers.CharField(
        max_length=255,
        style={'input_type': 'password'},
        write_only=True,
        required=True,
        help_text="Your current password"
    )
    
    new_password = serializers.CharField(
        max_length=255,
        style={'input_type': 'password'},
        write_only=True,
        required=True,
        min_length=1,
        help_text="Your new password (minimum 8 characters)"
    )
    
    confirm_password = serializers.CharField(
        max_length=255,
        style={'input_type': 'password'},
        write_only=True,
        required=True,
        help_text="Confirm your new password"
    )
    
    # ❌ Remove Meta.fields - not needed for Serializer
    # class Meta:
    #     fields = ['password', 'password2']
    
    def validate_current_password(self, value):
        """
        Validate that current password is correct
        """
        user = self.context.get('user')
        if not user:
            raise serializers.ValidationError("User not found")
        
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect")
        
        return value
    
    def validate_new_password(self, value):
        """
        Validate new password strength
        """
        # Check minimum length (already handled by min_length)
        
        # Check for at least one number
        if not any(char.isdigit() for char in value):
            raise serializers.ValidationError(
                "Password must contain at least one number"
            )
        
        # Check for at least one uppercase letter
        if not any(char.isupper() for char in value):
            raise serializers.ValidationError(
                "Password must contain at least one uppercase letter"
            )
        
        # Check for at least one special character
        if not any(char in "!@#$%^&*()" for char in value):
            raise serializers.ValidationError(
                "Password must contain at least one special character (!@#$%^&*())"
            )
        
        return value
    
    def validate(self, attrs):
        """
        Cross-field validation
        """
        new_password = attrs.get('new_password')
        confirm_password = attrs.get('confirm_password')
        
        # ✅ Check passwords match
        if new_password != confirm_password:
            raise serializers.ValidationError({
                'confirm_password': "Passwords do not match"
            })
        
        # ✅ Check new password is different from current
        user = self.context.get('user')
        if user and user.check_password(new_password):
            raise serializers.ValidationError({
                'new_password': "New password cannot be the same as current password"
            })
        
        return attrs
    
    def save(self, **kwargs):
        """
        ✅ Save the new password (in save(), not validate())
        """
        user = self.context.get('user')
        new_password = self.validated_data.get('new_password')
        
        if not user:
            raise serializers.ValidationError("User not found")
        
        # ✅ Set and save new password
        user.set_password(new_password)
        user.save()
        
        return user

class SendPasswordResetEmailSerializer(serializers.Serializer):
  email = serializers.EmailField(max_length=255)
  class Meta:
    fields = ['email']

  def validate(self, attrs):
    email = attrs.get('email')
    if User.objects.filter(email=email).exists():
      user = User.objects.get(email = email)
      uid = urlsafe_base64_encode(force_bytes(user.id))
      print('Encoded UID', uid)
      token = PasswordResetTokenGenerator().make_token(user)
      print('Password Reset Token', token)
      link = 'http://localhost:8000/api/user/reset-password/'+uid+'/'+token+'/'
      print('Password Reset Link', link)
      # Send EMail
      body = 'Click Following Link to Reset Your Password '+link
      data = {
        'subject':'Reset Your Password',
        'body':body,
        'to_email':user.email
      }
      Util.send_email(data)
      return attrs
    else:
      raise serializers.ValidationError('You are not a Registered User')

class SendPasswordResetEmailSerializer(serializers.Serializer):
  email = serializers.EmailField(max_length=255)
  class Meta:
    fields = ['email']

  def validate(self, attrs):
    email = attrs.get('email')
    if User.objects.filter(email=email).exists():
      user = User.objects.get(email = email)
      uid = urlsafe_base64_encode(force_bytes(user.id))
      print('Encoded UID', uid)
      token = PasswordResetTokenGenerator().make_token(user)
      print('Password Reset Token', token)
      link = 'http://localhost:8000/api/user/reset-password/'+uid+'/'+token+'/'
      print('Password Reset Link', link)
      # Send EMail
      body = 'Click Following Link to Reset Your Password '+link
      data = {
        'subject':'Reset Your Password',
        'body':body,
        'to_email':user.email
      }
      Util.send_email(data)
      return attrs
    else:
      raise serializers.ValidationError('You are not a Registered User')

class UserPasswordResetSerializer(serializers.Serializer):
  password = serializers.CharField(max_length=255, style={'input_type':'password'}, write_only=True)
  password2 = serializers.CharField(max_length=255, style={'input_type':'password'}, write_only=True)
  class Meta:
    fields = ['password', 'password2']

  def validate(self, attrs):
    try:
      password = attrs.get('password')
      password2 = attrs.get('password2')
      uid = self.context.get('uid')
      token = self.context.get('token')
      if password != password2:
        raise serializers.ValidationError("Password and Confirm Password doesn't match")
      id = smart_str(urlsafe_base64_decode(uid))
      user = User.objects.get(id=id)
      if not PasswordResetTokenGenerator().check_token(user, token):
        raise serializers.ValidationError('Token is not Valid or Expired')
      user.set_password(password)
      user.save()
      return attrs
    except DjangoUnicodeDecodeError as identifier:
      PasswordResetTokenGenerator().check_token(user, token)
      raise serializers.ValidationError('Token is not Valid or Expired')
    
  def validate(self, data):
        """
        Cross-field validation
        """
        # Check password confirmation
        new_password = data.get('new_password')
        confirm_new_password = data.get('confirm_new_password')
        
        if new_password or confirm_new_password:
            if not new_password:
                raise serializers.ValidationError({
                    'new_password': 'New password is required'
                })
            
            if not confirm_new_password:
                raise serializers.ValidationError({
                    'confirm_new_password': 'Please confirm your new password'
                })
            
            if new_password != confirm_new_password:
                raise serializers.ValidationError({
                    'confirm_new_password': 'Passwords do not match'
                })
            
            # Current password is required when changing password
            if not data.get('current_password'):
                raise serializers.ValidationError({
                    'current_password': 'Current password is required to change password'
                })
                  # If both first_name and last_name provided, update name
        if 'first_name' in data and 'last_name' in data:
            if data['first_name'] and data['last_name']:
                data['name'] = f"{data['first_name']} {data['last_name']}".strip()
        return data
  
  def update(self, instance, validated_data):
        """
        Custom update with password handling
        """
        # Handle password change
        new_password = validated_data.pop('new_password', None)
        if new_password:
            instance.set_password(new_password)
        
        # Remove password-related fields
        validated_data.pop('current_password', None)
        validated_data.pop('confirm_new_password', None)
        
        # Update all other fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance
   

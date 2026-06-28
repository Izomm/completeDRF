from rest_framework.response import Response
from rest_framework import status

from rest_framework.views import APIView
from account.serializers import UserRegistrationSerializer,UserLoginSerializer,UserProfileSerializer,UserChangePasswordSerializer,SendPasswordResetEmailSerializer,UserPasswordResetSerializer
from account.renderers import UserRenderer
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout

from django.shortcuts import render,get_object_or_404, redirect

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

class UserRegistrationView(APIView):
  renderer_classes = [UserRenderer]
  def post(self,request,format=None):
    serializer = UserRegistrationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    token = get_tokens_for_user(user)
    return Response({'token':token,'msg':'Registration Success'},status=status.HTTP_201_CREATED)
  
  def get(self, request, format=None):
        """
        Handle GET request - check login status and return user info
        """
        try:
            # Check if user is authenticated
            if not request.user.is_authenticated:
              return render(request, 'signup.html', {})
              
                # return Response({
                #     'success': False,
                #     'message': 'User is not authenticated'
                # }, status=status.HTTP_401_UNAUTHORIZED)
            

            # Return user information
            user = request.user
            return Response({
                'success': True,
                'message': 'User is authenticated',
                'data': {
                    'id': user.id,
                    'email': user.email,
                    'name': user.name,
                    # 'username': user.username,
                    # 'first_name': user.first_name,
                    # 'last_name': user.last_name,
                    # 'is_active': user.is_active,
                    # 'is_staff': user.is_staff,
                    # 'date_joined': user.date_joined,
                    # 'last_login': user.last_login
                }
            }, status=status.HTTP_200_OK)
        

        except Exception as e:
            return Response({
                'success': False,
                'message': 'Error fetching user information',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    


class UserLoginView(APIView):
  renderer_classes = [UserRenderer]
  def post(self, request, format=None):
    serializer = UserLoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    email = serializer.validated_data.get('email')
    name = serializer.data.get('name')
    password = serializer.validated_data.get('password')
    print(email)
    print(name)
    print(password)

    user = authenticate(email=email, password=password)
    if user is not None:
      auth_login(request, user)
      token = get_tokens_for_user(user)

      # refresh = RefreshToken.for_user(user)
      return Response({'token':token,'msg':'Login Success'}, status=status.HTTP_200_OK)
    else:
      return Response({'errors':{'non_field_errors':['Email or Password is not Valid']}}, status=status.HTTP_404_NOT_FOUND)
    
  
  

  def get(self, request, format=None):
        """
        Handle GET request - check login status and return user info
        """
        try:
            # Check if user is authenticated
            if not request.user.is_authenticated:
              return render(request, 'login.html', {})
              
                # return Response({
                #     'success': False,
                #     'message': 'User is not authenticated'
                # }, status=status.HTTP_401_UNAUTHORIZED)
            

            # Return user information
            user = request.user
            return Response({
                'success': True,
                'message': 'User is authenticated',
                'data': {
                    'id': user.id,
                    'email': user.email,
                    'name': user.name,
                    # 'username': user.username,
                    # 'first_name': user.first_name,
                    # 'last_name': user.last_name,
                    # 'is_active': user.is_active,
                    # 'is_staff': user.is_staff,
                    # 'date_joined': user.date_joined,
                    # 'last_login': user.last_login
                }
            }, status=status.HTTP_200_OK)
        

        except Exception as e:
            return Response({
                'success': False,
                'message': 'Error fetching user information',
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
# class userLogoutView(APIView):
#    def get(self, request, format=None):
#     user = request.user
#     auth_logout(request)
#     return Response({
#                 'success': True,
#                 'message': 'User is Logged Out',
#                 'data': {
#                     'id': user.id,
#                     'email': user.email,
#                     'name': user.name,
#                     # 'username': user.username,
#                     # 'first_name': user.first_name,
#                     # 'last_name': user.last_name,
#                     # 'is_active': user.is_active,
#                     # 'is_staff': user.is_staff,
#                     # 'date_joined': user.date_joined,
#                     # 'last_login': user.last_login
#                 }
#             }, status=status.HTTP_200_OK)
        
    
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({
                'success': True,
                'message': 'Logged out',
            }, status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response(status=status.HTTP_400_BAD_REQUEST)
   
class UserProfileView(APIView):
  renderer_classes = [UserRenderer]
  permission_classes = [IsAuthenticated]
  # def get(self, request, format=None):
  #   serializer = UserProfileSerializer(request.user,)
  #   serializer.is_valid(raise_exception=True)
  #   return Response(serializer.validated_data, status=status.HTTP_200_OK)
  
  def get(self, request, format=None):
        # ✅ CORRECT: Just serialize the user instance
        serializer = UserProfileSerializer(request.user)
        return Response({
            'success': True,
            'message': 'Profile retrieved successfully',
            'data': serializer.data
        }, status=status.HTTP_200_OK)
  

  def put(self, request, format=None):
        """
        Full profile update
        """
        serializer = UserProfileSerializer(
            request.user,
            data=request.data,
            context={'request': request}
        )
        
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'message': 'Profile updated successfully',
                'data': serializer.data
            }, status=status.HTTP_200_OK)
        
        return Response({
            'success': False,
            'message': 'Profile update failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
  
  
class UserChangePasswordView(APIView):
    """
    API view for changing user password
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request, format=None):
        # ✅ Pass user to serializer context
        serializer = UserChangePasswordSerializer(
            data=request.data,
            context={'user': request.user}
        )
        
        if serializer.is_valid():
            # ✅ Save the new password
            user = serializer.save()
            return Response({
                'success': True,
                'message': 'Password changed successfully',
                'data': {
                    'email': user.email,
                    'last_login': user.last_login
                }
            }, status=status.HTTP_200_OK)
        return Response({
            'success': False,
            'message': 'Password change failed',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
  
class SendPasswordResetEmailView(APIView):
  renderer_classes = [UserRenderer]
  def post(self, request, format=None):
    serializer = SendPasswordResetEmailSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    return Response({'msg':'Password Reset link send. Please check your Email'}, status=status.HTTP_200_OK)

class UserPasswordResetView(APIView):
  renderer_classes = [UserRenderer]
  def post(self, request, uid, token, format=None):
    serializer = UserPasswordResetSerializer(data=request.data, context={'uid':uid, 'token':token})
    serializer.is_valid(raise_exception=True)
    return Response({'msg':'Password Reset Successfully'}, status=status.HTTP_200_OK)




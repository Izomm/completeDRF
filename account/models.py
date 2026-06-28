from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

#  Custom User Manager
class UserManager(BaseUserManager):
  def create_user(self, email, name,  password=None, password2=None):
        """
        Creates and saves a User with the given email, name, tc and password.
        """
        if not email:
          raise ValueError('User must have an email address')
        
        if password != password2:
            print(password, password2)
            raise ValueError('Passwords do not match')

        user = self.model(
          email=self.normalize_email(email),
          name=name,
         
      )
      

        user.set_password(password)
        user.save(using=self._db)
        return user
  

  def create_superuser(self, email, name, password=None):
      """
      Creates and saves a superuser with the given email, name, tc and password.
      """
      user = self.create_user(
          email,
          password=password,
          password2=password ,
          name=name
         
      )
      user.is_admin = True
      user.is_staff = True 
      user.is_superuser = True 
        
      user.save(using=self._db)
      return user
  
class ProfileManager(BaseUserManager):
        def create_profile(self, user,name,bio, location, birth_date, phone_number, website, profile_picture=None,):
            profile = self.model(
            user = user, name = name, bio = bio, location = location, birth_date = birth_date, phone_number = phone_number, website =website, profile_picture= profile_picture)
            profile.save(using=self._db)

            return profile
        

#  Custom User Model
class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(
      verbose_name='Email',
      max_length=255,
      unique=True,
  )
    name = models.CharField(max_length=200, unique=True)
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    objects = UserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name'] #required for creating superuser

    def __str__(self):
        return self.email

    def has_perm(self, perm, obj=None):
        "Does the user have a specific permission?"
        # Simplest possible answer: Yes, always
        return self.is_admin

    def has_module_perms(self, app_label):
        "Does the user have permissions to view the app `app_label`?"
        # Simplest possible answer: Yes, always
        return True

    # @property
    # def is_staff(self):
    #     "Is the user a member of staff?"
    #     # Simplest possible answer: All admins are staff
    #     return self.is_admin



class Profile(models.Model):
    # ONLY profile fields

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    name = models.CharField(max_length=200)
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', default=None, blank=True)
    location = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20)
    birth_date = models.DateField(null=True)
    website = models.URLField(blank=True)
    interests = models.JSONField(default=list, blank=True)
    # ... profile-specific fields

    def __str__(self):
      return self.name
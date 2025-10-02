from django.db import models
 
import uuid
from django.db.models import Q, F, CheckConstraint
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import AbstractBaseUser,PermissionsMixin,BaseUserManager

#-------------------
#CUSTOM USER MANAGER 
#-------------------

class UserManager(BaseUserManager):
    #method to create a normal user
    def create_user(self,email,first_name,last_name,password=None,**extra_fields):
        if not email:
            raise ValueError("the email field must be set")
        
        email=self.normalize_email(email) # normalize domain part of email

        user=self.model(email=email,first_name=first_name,last_name=last_name,**extra_fields)

        user.set_password(password) #securely hash password
        user.save(using=self._db) # save to DB 
        return user
    
    def create_superuser(self,email,first_name,last_name,password,**extra_fields):
        extra_fields.setdefault("is_superuser",True) # superuser flag

        return self.create_user(email,first_name,last_name,password,**extra_fields)
    
#-------------------------------
#CUSTOM USER MODEL
#-------------------------------

class user (AbstractBaseUser,PermissionsMixin):
    #available roles
    ROLE_CHOICES=("guest","Guest"),("host","Host"),("admin","Admin"),
# UUID as PK
    user_id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    first_name=models.CharField(max_length=255)# users name
    Last_name=models.CharField(max_length=255)
    email=models.EmailField(unique=True) 
    phone_number=models.CharField(max_length=20,null=True,blank=True)
    role=models.CharField(max_length=10,choices=ROLE_CHOICES)
    created_at=models.DateTimeField(auto_now_add=True)
    is_active=models.BooleanField(default=True)
    is_staff=models.BooleanField(default=False)
    USER_NAME="email"
    REQUIRED_FIELDS=["first_name","Last_name"]
    def __str__(self):
        return f"{self.email} ({self.role})"


 #--------------------------
 #PROPERTY MODEL
 #--------------------------


class property (models.Model):
    property_id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    host=models.ForeignKey(user,on_delete=models.CASCADE,related_name='properties')
    name=models.CharField(max_length=255)
    description=models.TextField()
    location=models.CharField(max_length=255)
    price_per_night=models.DecimalField(max_digits=10,decimal_places=2)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name 

    
#------------------
#BOOKING MODEL
#-----------------

class Booking(models.Model):
    STATUS_CHOICES=(("pending","Pending"),("confirmed","Confirmed"),("canceled","Canceled"),)
    booking_id=models.UUIDField(primary_key=True, default=uuid.uuid4,editable=False)
    property=models.ForeignKey(property,on_delete=models.CASCADE, related_name="bookings")
    user=models.ForeignKey(user,on_delete=models.CASCADE,related_name="bookings")
    start_date=models.DateTimeField()
    end_date=models.DateTimeField()
    total_price=models.DecimalField(max_digits=10,decimal_places=2)
    status=models.CharField(max_length=10,choices=STATUS_CHOICES,default="pending")
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints=[CheckConstraint(check=Q(end_date__gt=F("start_end")),name="end_after_start")]
    def __str__(self):
        return f"Booking {self.booking_id} - {self.status}"
    

#-----------------
#PAYMENT MODEL
#-----------------
class payment(models.Model):
    PAYMENT_METHOD_CHOICES=(("credid_card","Credit Card"),("paypal","paypal"),("Stripe","Stripe"),)
    payment_id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False,)
    booking=models.ForeignKey(Booking,on_delete=models.CASCADE,related_name="payments")
    amount=models.DecimalField(max_digits=10,decimal_places=2)
    payment_date=models.DateTimeField (auto_now_add=True)
    payment_method=models.CharField,choices=PAYMENT_METHOD_CHOICES

    def __str__(self):
        return f"payment{self.amount} via {self.payment_method}"
    
#------------------
#REVIEW MODEL
#-----------------
class Review(models.Model):
    review_id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    property=models.ForeignKey(property,on_delete=models.CASCADE,related_name="reviews")
    user=models.ForeignKey(user,on_delete=models.CASCADE,related_name="reviews")
    rating=models.IntegerField(validators=[MinValueValidator(1),MaxValueValidator(5)])
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review {self.rating}stars by {self.user.email}"
    

#------------------
#MESSAGE MODEL
#------------------

class message(models.Model):
    message_id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    sender=models.ForeignKey(user,on_delete=models.CASCADE,related_name="sent_message")
    recipient=models.ForeignKey(user,on_delete=models.CASCADE,related_name="reviewed_messages")
    message_body=models.TextField()
    sent_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.sender.email} to {self.recipient.email}"
    


# Create your models here.

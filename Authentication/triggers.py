from django.db.models.query_utils import Q
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from django.contrib.auth import models

# Signal called when the user is created, this will send an email to 
# the user as well as the admin about the creation of a user account

# global variable to check if user exist on save signal
is_exist=False
checked=False


# Signal triggered after user has been saved
@receiver(post_save, sender=models.User)
def onUserCreate(sender, instance, created, **kwargs):
  
    global checked

    if((not is_exist)):
        print("-------->Mail sent to the user<--------")  
        #sending email to client
      
            # sending email
        # sendNewAccountEmail(instance)
       
        #sending email to admin
        admin_message="A new TradingStones account has been created by "+instance.username
        # Email.toAdminEmail(admin_message)
        checked=True
     
    else:
        print("User Exists Already-------> no email sent")
        
  
# Signal triggered before user is saved
@receiver(pre_save,sender=models.User)
def preUserCreate(sender, instance, **kwargs):

   global is_exist 
   is_exist= models.User.objects.filter(email=instance.email).exists()













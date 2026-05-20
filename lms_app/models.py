from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Book(models.Model):
    title = models.CharField(max_length=200)
    publisher = models.CharField(max_length=200)
    cover_image = models.ImageField(upload_to='covers/', blank=True, null=True)
    pdf_file = models.FileField(upload_to='pdfs/', blank=True, null=True)

    def __str__(self):
        return self.title


class reader(models.Model):  # Capitalized model name for convention
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    reference_id = models.CharField(max_length=50)
    reader_name = models.CharField(max_length=200)
    reader_contact = models.CharField(max_length=15, blank=True)
    reader_address = models.TextField(blank=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.reader_name

class Bag(models.Model):
    reader = models.OneToOneField(reader, on_delete=models.CASCADE)
    books = models.ManyToManyField(Book, blank=True)  # ✅ This fixes your error

    def __str__(self):
        return f"{self.reader.reader_name}'s Bag"

class BagItem(models.Model):
    reader = models.ForeignKey(reader, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.reader.reader_name} - {self.book.title}"




@receiver(post_save, sender=User)
def create_reader_for_user(sender, instance, created, **kwargs):
    if created:
        reader_instance = reader.objects.create(
            user=instance,
            reference_id=f"REF-{instance.id}",
            reader_name=instance.username
        )
        Bag.objects.create(reader=reader_instance)
        
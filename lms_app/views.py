from django.shortcuts import render
from django.contrib import admin
from django.http import HttpResponse
from django.shortcuts import render,redirect
from .models import *
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib import messages

# Create your views here.
@login_required
def home(request):
    return render(request, 'home.html',context={"current_tab":"home"})

@login_required
def readers(request):
    return render(request, 'readers.html',context={"current_tab":"readers"})

@login_required
def readers_tab(request):
    if request.method == "GET":
        readers =  reader.objects.all()
        return render(request, 'readers.html',
                      context={"current_tab":"readers",
                                "readers":readers})
    else:
        query = request.POST['query']
        readers = reader.objects.raw("select * from lms_app_reader where reader_name like '%" + query + "%'")
        return render(request, 'readers.html',
                      context={"current_tab":"readers",
                               "readers":readers,
                               "query":query})

@login_required
def save_reader(request):
    reader_item = reader(reference_id=request.POST['reader_ref_id'],
                         reader_name=request.POST['reader_name'],
                         reader_contact=request.POST['reader_contact'],
                         reader_address=request.POST['address'],
                         active=True
                         )
    reader_item.save()
    return redirect('/readers')


def books_list(request):
    query = request.GET.get('q', '')  # '' if nothing entered
    books = Book.objects.all()
    if query:
        books = books.filter(title__icontains=query)  # filter by title
    else:
        books = Book.objects.all()
    return render(request, 'books.html', {'books': books})

@login_required
def delete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    book.delete()
    return redirect('books')

@login_required
def my_bag(request):
    query = request.GET.get('q', '')  # '' if nothing entered
    books = Book.objects.all()
    if query:
        books = books.filter(title__icontains=query)  # filter by title
    else:
        books = Book.objects.all()
    return (render(request, 'my_bag.html', {'books': books}))

def root_redirect(request):
    if request.user.is_authenticated:
        return redirect('home')  # or wherever logged-in users should go
    else:
        return ((redirect('login')))

@login_required
def add_to_bag(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    reader_obj = get_object_or_404(reader, user=request.user)

    # Create or get the Bag for this reader
    bag, created = Bag.objects.get_or_create(reader=reader_obj)

    # Add book to the bag
    bag.books.add(book)

    return redirect('books')  # redirect to books list

@login_required
def my_bag(request):
    reader_obj = get_object_or_404(reader, user=request.user)
    bag, created = Bag.objects.get_or_create(reader=reader_obj)
    return render(request, 'my_bag.html', {'books': bag.books.all()})


def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # auto-login after signup
            return redirect('home')  # send to home after registration
    else:
        form = UserCreationForm()
    return render(request, 'signup.html', {'form': form})

def register(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = User.objects.create_user(username=username, password=password)
        reader.objects.create(user=user, reader_name=username)
        return redirect('login')
    return render(request, 'register.html')

@login_required
def remove_from_bag(request, book_id):
    bag = get_object_or_404(Bag, user=request.user)
    book = get_object_or_404(Book, id=book_id)
    bag.books.remove(book)  # just unlink it
    return redirect('my_bag')  # replace with your bag page name

@login_required
def delete_from_bag(request, book_id):
    bag_item = get_object_or_404(BagItem, id=book_id)  # fetch BagItem, not Bag

    # Optional: check ownership for security
    if bag_item.bag.reader.user != request.user:
        messages.error(request, "You don't have permission to remove this item.")
        return redirect('my_bag')

    bag_item.delete()
    messages.success(request, "Book removed from your bag.")
    return redirect('my_bag')
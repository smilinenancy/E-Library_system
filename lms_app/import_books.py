import os
from django.core.files import File
from django.conf import settings

def run():
    books_dir = r"C:\Project\lms_portal\my_bulk_books"

    for file in os.listdir(books_dir):
        if file.lower().endswith('.pdf'):
            title = os.path.splitext(file)[0]
            pdf_path = os.path.join(books_dir, file)

            # Find matching cover
            cover_path = None
            for ext in ['.jpg', '.jpeg', '.png']:
                possible_cover = os.path.join(books_dir, title + ext)
                if os.path.exists(possible_cover):
                    cover_path = possible_cover
                    break

            # Skip if already exists
            if Book.objects.filter(title=title).exists():
                print(f"Skipping '{title}' - already in DB")
                continue

            # Create book
            book = Book(title=title, author='Unknown Author')
            with open(pdf_path, 'rb') as pdf_file:
                book.pdf_file.save(file, File(pdf_file), save=False)

            if cover_path:
                with open(cover_path, 'rb') as cover_file:
                    book.cover_image.save(os.path.basename(cover_path), File(cover_file), save=False)

            book.save()
            print(f"Added: {title}")

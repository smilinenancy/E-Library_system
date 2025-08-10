import os
import csv

# Folder containing your PDFs
folder_path = r"C:\Project\my_bulk_books"

# CSV output path
csv_path = os.path.join(os.path.dirname(__file__), "books.csv")

# Create CSV file
with open(csv_path, mode="w", newline="", encoding="utf-8") as csv_file:
    writer = csv.writer(csv_file)
    # CSV Header (must match your model fields in Django bulk upload)
    writer.writerow(["title", "author", "description", "cover_image", "pdf_file"])

    for file_name in os.listdir(folder_path):
        if file_name.lower().endswith(".pdf"):
            title = os.path.splitext(file_name)[0]  # File name without extension
            author = ""  # Leave empty, can be filled later in Django
            description = ""
            cover_image = ""  # Leave empty if you don’t have images
            pdf_file = f"book_files/{file_name}"  # This matches your Book model upload_to path

            writer.writerow([title, author, description, cover_image, pdf_file])

print(f"✅ books.csv created at: {csv_path}")

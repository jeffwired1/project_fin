import os

def rename_files(directory, delimiter):
    """
    Renames all files in the given directory by removing everything
    up to and including the first occurrence of the delimiter.
    If the resulting filename already exists, a number is appended.
    """
    for filename in os.listdir(directory):
        old_path = os.path.join(directory, filename)

        # Skip directories
        if not os.path.isfile(old_path):
            continue

        # Only rename if delimiter exists
        if delimiter in filename:
            base_name = filename.split(delimiter, 1)[1]
            new_name = base_name
            new_path = os.path.join(directory, new_name)

            # If file exists, append numbers: file.txt → file (1).txt → file (2).txt
            if os.path.exists(new_path):
                name, ext = os.path.splitext(base_name)
                counter = 1
                while True:
                    new_name = f"{name} ({counter}){ext}"
                    new_path = os.path.join(directory, new_name)
                    if not os.path.exists(new_path):
                        break
                    counter += 1

            print(f"Renaming: {filename} -> {new_name}")
            os.rename(old_path, new_path)




# Example usage:
# Replace 'your_directory_path_here' with the folder you want to process
rename_files("C:/Users/jeff_/OneDrive/Documents/Shared/Sheet Music/Wikifonia", "- ")
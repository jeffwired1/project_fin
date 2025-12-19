import os


def rename_files(directory, delimiter):
    """
    Renames all files in the given directory by removing everything
    up to and including the first occurrence of the delimiter.

    Parameters:
        directory (str): Path to the target directory
        delimiter (str): Character to split on (default: "-")
    """
    for filename in os.listdir(directory):
        old_path = os.path.join(directory, filename)

        # Skip directories
        if not os.path.isfile(old_path):
            continue

        # Only rename if delimiter exists
        if delimiter in filename:
            # Keep everything after the first delimiter
            new_name = filename.split(delimiter, 1)[1]
            new_path = os.path.join(directory, new_name)

            # Avoid overwriting existing files
            if os.path.exists(new_path):
                print(f"Skipping {filename} -> {new_name} (already exists)")
                continue

            print(f"Renaming: {filename} -> {new_name}")
            os.rename(old_path, new_path)


# Example usage:
# Replace 'your_directory_path_here' with the folder you want to process
rename_files("C:/Users/jeff_/OneDrive/Documents/Shared/Sheet Music/Wikifonia", "- ")
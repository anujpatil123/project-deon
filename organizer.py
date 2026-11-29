"""
organizer.py - Organize files in a folder by file extension.

Usage:
    python organizer.py
    python organizer.py "C:/Users/YourName/Downloads"

Files with extensions in EXTENSION_MAP are moved into matching folders.
Unknown extensions and folders are left unchanged.
"""

import argparse
import os
import shutil


EXTENSION_MAP = {
    ".pdf": "Documents",
    ".jpg": "Images",
    ".png": "Images",
    ".zip": "Archives",
}


def organize_files(folder_path):
    """Move supported files into category folders and return a summary."""
    folder_path = os.path.abspath(folder_path)

    if not os.path.isdir(folder_path):
        raise NotADirectoryError(f"Folder does not exist: {folder_path}")

    moved = 0
    skipped = 0
    errors = 0

    # os.scandir() efficiently lists entries in the selected folder.
    with os.scandir(folder_path) as entries:
        for entry in entries:
            if not entry.is_file(follow_symlinks=False):
                continue

            extension = os.path.splitext(entry.name)[1].lower()
            destination_folder_name = EXTENSION_MAP.get(extension)

            # Leave unsupported file types untouched.
            if destination_folder_name is None:
                continue

            destination_folder = os.path.join(
                folder_path, destination_folder_name
            )
            destination_path = os.path.join(destination_folder, entry.name)

            try:
                os.makedirs(destination_folder, exist_ok=True)

                # Avoid overwriting a file with the same name.
                if os.path.exists(destination_path):
                    raise FileExistsError(
                        f"Destination already contains '{entry.name}'"
                    )

                shutil.move(entry.path, destination_path)
                print(f"Moved: {entry.name} -> {destination_folder_name}/")
                moved += 1

            except FileExistsError as error:
                print(f"Skipped (already exists): {entry.name} - {error}")
                skipped += 1

            except PermissionError as error:
                print(f"Permission denied: {entry.name} - {error}")
                errors += 1

            except OSError as error:
                print(f"Could not move {entry.name}: {error}")
                errors += 1

    print("\n" + "=" * 40)
    print("         FILE ORGANIZATION SUMMARY")
    print("=" * 40)
    print(f"Folder checked : {folder_path}")
    print(f"Files relocated: {moved}")
    print(f"Files skipped  : {skipped}")
    print(f"Errors         : {errors}")
    print("=" * 40)

    return moved, skipped, errors


def main():
    parser = argparse.ArgumentParser(
        description="Organize PDF, JPG, PNG, and ZIP files into folders."
    )
    parser.add_argument(
        "folder",
        nargs="?",
        default=".",
        help="Folder to organize (default: current working directory)",
    )
    args = parser.parse_args()

    try:
        organize_files(args.folder)
    except (NotADirectoryError, PermissionError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()

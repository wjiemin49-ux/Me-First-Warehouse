# Restore check

Compare an offline source folder with a separately restored copy before retiring a backup. Matching file sizes can hide corrupt content. This tool hashes equal-sized files with SHA256, including empty files. It never copies or removes files.

Run with Python 3.11+ from this folder:

    python verify.py "source folder" "restored folder"
    python -m unittest -v

Exit 0 means no regular file differences, 1 indicates differences, and 2 indicates incomplete verification or invalid arguments. Output includes relative filenames. Keep logs private.

Pause writes first. Use independent storage and trusted, disjoint folders. Root paths are resolved; nested links and reparse points are rejected. Paths are compared with exact spelling. Empty directories, permissions, timestamps, alternate streams and physical independence of hard links are outside scope. Two empty folders compare equal. Verify the source selection and open sample restored files before making retention decisions.

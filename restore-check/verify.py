"""Compare two offline directory trees without modifying them."""
import argparse
import hashlib
import os
from pathlib import Path
import stat


def index(root):
    pending = [root]
    files = {}
    while pending:
        folder = pending.pop()
        for item in folder.iterdir():
            info = item.lstat()
            if (stat.S_ISLNK(info.st_mode) or
                    getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                raise ValueError(f"Unsupported link: {item}")
            if stat.S_ISDIR(info.st_mode):
                pending.append(item)
            elif stat.S_ISREG(info.st_mode):
                files[item.relative_to(root).as_posix()] = (item, info.st_size)
            else:
                raise ValueError(f"Unsupported file: {item}")
    return files


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").digest()


def compare(source, restored):
    a, b = source.resolve(strict=True), restored.resolve(strict=True)
    if a == b or a in b.parents or b in a.parents or os.path.samefile(a, b):
        raise ValueError("Use separate directories")
    left, right = index(a), index(b)
    for name in sorted(left.keys() | right.keys()):
        if name not in left:
            yield "extra", name
        elif name not in right:
            yield "missing", name
        elif left[name][1] != right[name][1]:
            yield "size", name
        elif digest(left[name][0]) != digest(right[name][0]):
            yield "sha256", name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("restored", type=Path)
    args = parser.parse_args()
    count = 0
    try:
        for reason, name in compare(args.source, args.restored):
            print(reason, ascii(name))
            count += 1
    except (OSError, ValueError) as error:
        parser.error(f"Incomplete scan: {error}")
    print(f"File differences: {count}")
    return int(count > 0)


if __name__ == "__main__":
    raise SystemExit(main())

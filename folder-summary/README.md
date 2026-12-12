# Folder summary

Use Node.js 20 or later. Run from this directory:

    node summary.cjs fixture summary.cjs
    node test.cjs

Each input produces one JSON line in argument order. Input numbers start at 1. Output omits names, paths and raw error messages. The shell may still retain arguments. There are no external dependencies or network calls.

Bytes are logical file lengths serialized as a decimal string. Hard links count per entry. Directory totals include each successfully listed root directory. Symbolic links and special files count as skipped. Errors count failed operations, not the number of files that may be inaccessible underneath. Exit codes: 0 completed, 1 partial results, 2 missing input.

Use stable, trusted inputs. Parent path components may resolve through links. This is not a filesystem snapshot or a measure of reclaimable space.

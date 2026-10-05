# MCP Tools Reference Dictionary (`computer-mcp`)

This document describes all tools exposed by the **Computer MCP Server**, including parameter inputs, output structures, and tool hints/annotations.

---

## 1. Filesystem Navigation Tools

### `get_roots`
- **Hint**: `readOnlyHint = true`
- **Description**: Returns all accessible drive letters (`C:\`, `D:\`, `E:\`, etc.) on Windows with capacity stats.
- **Parameters**: None.

### `path_exists`
- **Hint**: `readOnlyHint = true`
- **Description**: Checks whether a file or directory exists at `path`.
- **Parameters**: `path` (string).

### `stat_path`
- **Hint**: `readOnlyHint = true`
- **Description**: Retrieves metadata (size, created_at, modified_at, permissions) for `path`.
- **Parameters**: `path` (string).

### `list_directory`
- **Hint**: `readOnlyHint = true`
- **Description**: Lists files and subdirectories inside `path`.
- **Parameters**: `path` (string), `include_hidden` (boolean, default: false).

### `list_tree`
- **Hint**: `readOnlyHint = true`
- **Description**: Recursively inspects folder tree up to `max_depth`.
- **Parameters**: `path` (string), `max_depth` (int, default: 3), `max_entries` (int, default: 500).

---

## 2. File Reading & Inspection

### `read_file` / `read_text`
- **Hint**: `readOnlyHint = true`
- **Description**: Reads file contents with support for line range or byte offset slicing.
- **Parameters**: `path` (string), `start_line` (int, optional), `end_line` (int, optional), `offset` (int, default: 0), `length` (int, optional), `encoding` (string, default: "utf-8").

### `read_file_range`
- **Hint**: `readOnlyHint = true`
- **Description**: Reads lines between `start_line` and `end_line` (1-indexed inclusive).
- **Parameters**: `path` (string), `start_line` (int), `end_line` (int).

### `tail_file`
- **Hint**: `readOnlyHint = true`
- **Description**: Reads the last `num_lines` of a file.
- **Parameters**: `path` (string), `num_lines` (int, default: 50).

### `read_binary_metadata`
- **Hint**: `readOnlyHint = true`
- **Description**: Returns SHA256 hash and size of a binary file without reading full text into memory.
- **Parameters**: `path` (string).

---

## 3. File Writing & Patching

### `write_file`
- **Hint**: `destructiveHint = true`
- **Description**: Creates or overwrites a text file.
- **Parameters**: `path` (string), `content` (string), `encoding` (string), `create_parents` (bool), `overwrite` (bool).

### `append_file`
- **Hint**: `destructiveHint = false`
- **Description**: Appends text to the end of a file.
- **Parameters**: `path` (string), `content` (string).

### `patch_file`
- **Hint**: `destructiveHint = true`
- **Description**: Applies unified diff patches with conflict detection and SHA256 checksum validation before and after.
- **Parameters**: `path` (string), `patch_text` (string).

### `replace_text`
- **Hint**: `destructiveHint = true`
- **Description**: Replaces exact text occurrences with verification against `expected_occurrences`.
- **Parameters**: `path` (string), `old_text` (string), `new_text` (string), `expected_occurrences` (int), `replace_all` (bool).

### `insert_text`
- **Hint**: `destructiveHint = true`
- **Description**: Inserts text at a specific 1-indexed line number.
- **Parameters**: `path` (string), `text` (string), `line_number` (int).

### `delete_text_range`
- **Hint**: `destructiveHint = true`
- **Description**: Deletes lines in range `start_line` to `end_line`.
- **Parameters**: `path` (string), `start_line` (int), `end_line` (int).

---

## 4. File & Directory Operations

### `create_directory`
- **Description**: Creates a new directory.
- **Parameters**: `path` (string).

### `copy_file` / `copy_directory`
- **Description**: Copies files or directories.
- **Parameters**: `source` (string), `destination` (string), `overwrite` (bool).

### `move_file` / `move_directory` / `rename_path`
- **Description**: Moves or renames files or directories.
- **Parameters**: `source` (string), `destination` / `new_name` (string).

### `delete_file` / `delete_directory`
- **Hint**: `destructiveHint = true`
- **Description**: Deletes a file or directory. `delete_directory` requires `recursive=True` for non-empty folders.
- **Parameters**: `path` (string), `recursive` (bool, default: false).

---

## 5. Search & Grep

### `search_files`
- **Hint**: `readOnlyHint = true`
- **Description**: Finds files by name pattern (`*.py`, `*.json`) or extension.
- **Parameters**: `root` (string), `name_pattern` (string), `extension` (string, optional), `recursive` (bool).

### `grep` / `find_text`
- **Hint**: `readOnlyHint = true`
- **Description**: Content search across multiple files using ripgrep or Python regex engine.
- **Parameters**: `root` (string), `pattern` (string), `file_glob` (string), `regex` (bool), `case_sensitive` (bool).

---

## 6. Hash & Archive Tools

### `file_hash` / `compare_files`
- **Hint**: `readOnlyHint = true`
- **Description**: Computes SHA256 checksums or compares two files for size, hash, and text diff.

### `zip_directory` / `unzip_archive`
- **Description**: Compresses folders to zip or extracts zip archives safely against Zip-Slip path traversal.

---

## 7. Command Execution & Process Management

### `exec_command`
- **Hint**: `destructiveHint = true`
- **Description**: Executes CLI commands under current user permissions (PowerShell, CMD, Python, npm, git, etc.).
- **Parameters**: `command` (string), `cwd` (string), `shell` (string), `timeout` (int).

### `start_process`, `process_status`, `get_process_output`, `send_process_input`, `kill_process`, `list_processes`
- **Description**: Manage long-running background processes (`npm run dev`, `python app.py`) with streaming log buffers and process control.

---

## 8. System & Git Tools

### `system_info`, `get_environment`, `which_command`, `disk_usage`
- **Description**: System specifications, environment variables (sanitized), executable location, and disk capacity.

### `git_status`, `git_diff`, `git_log`, `git_branch`, `git_commit`
- **Description**: High-level Git repository inspection and commit management.

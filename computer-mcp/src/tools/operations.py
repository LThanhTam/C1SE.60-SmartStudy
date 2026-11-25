import os
import shutil
from typing import Dict, Any
from src.security.paths import enforce_allowed_path


def create_directory(path: str) -> Dict[str, Any]:
    """
    WRITE OPERATION.
    Creates a new directory (and parent directories if missing).
    """
    target = enforce_allowed_path(path)
    if target.exists():
        if target.is_dir():
            return {"success": True, "path": str(target), "message": "Directory already exists"}
        return {"error_code": "ALREADY_EXISTS", "message": f"Path '{path}' exists and is a file"}

    target.mkdir(parents=True, exist_ok=True)
    return {"success": True, "path": str(target)}


def copy_file(source: str, destination: str, overwrite: bool = True) -> Dict[str, Any]:
    """
    WRITE OPERATION.
    Copies a single file from source to destination.
    """
    src_target = enforce_allowed_path(source)
    dst_target = enforce_allowed_path(destination)

    if not src_target.exists() or not src_target.is_file():
        return {"error_code": "FILE_NOT_FOUND", "message": f"Source file '{source}' does not exist"}

    if dst_target.exists() and not overwrite:
        return {"error_code": "ALREADY_EXISTS", "message": f"Destination file '{destination}' already exists"}

    if dst_target.is_dir():
        dst_target = dst_target / src_target.name

    dst_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_target, dst_target)

    return {"success": True, "source": str(src_target), "destination": str(dst_target)}


def copy_directory(source: str, destination: str, overwrite: bool = True) -> Dict[str, Any]:
    """
    WRITE OPERATION.
    Recursively copies an entire directory to a destination path.
    """
    src_target = enforce_allowed_path(source)
    dst_target = enforce_allowed_path(destination)

    if not src_target.exists() or not src_target.is_dir():
        return {"error_code": "PATH_NOT_FOUND", "message": f"Source directory '{source}' does not exist"}

    if dst_target.exists():
        if not overwrite:
            return {"error_code": "ALREADY_EXISTS", "message": f"Destination directory '{destination}' already exists"}
        shutil.rmtree(dst_target)

    shutil.copytree(src_target, dst_target)
    return {"success": True, "source": str(src_target), "destination": str(dst_target)}


def move_file(source: str, destination: str, overwrite: bool = True) -> Dict[str, Any]:
    """
    WRITE OPERATION.
    Moves or renames a file from source to destination.
    """
    src_target = enforce_allowed_path(source)
    dst_target = enforce_allowed_path(destination)

    if not src_target.exists():
        return {"error_code": "FILE_NOT_FOUND", "message": f"Source path '{source}' does not exist"}

    if dst_target.exists() and not overwrite:
        return {"error_code": "ALREADY_EXISTS", "message": f"Destination '{destination}' already exists"}

    dst_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src_target), str(dst_target))

    return {"success": True, "source": str(src_target), "destination": str(dst_target)}


def move_directory(source: str, destination: str, overwrite: bool = True) -> Dict[str, Any]:
    """
    WRITE OPERATION.
    Moves an entire directory to destination.
    """
    return move_file(source, destination, overwrite=overwrite)


def rename_path(source: str, new_name: str) -> Dict[str, Any]:
    """
    WRITE OPERATION.
    Renames a file or directory within its parent folder.
    """
    src_target = enforce_allowed_path(source)
    if not src_target.exists():
        return {"error_code": "PATH_NOT_FOUND", "message": f"Path '{source}' does not exist"}

    dst_target = src_target.parent / new_name
    enforce_allowed_path(str(dst_target))

    src_target.rename(dst_target)
    return {"success": True, "old_path": str(src_target), "new_path": str(dst_target)}


def delete_file(path: str) -> Dict[str, Any]:
    """
    DESTRUCTIVE OPERATION.
    Deletes a single file from the computer.
    """
    target = enforce_allowed_path(path)
    if not target.exists():
        return {"error_code": "FILE_NOT_FOUND", "message": f"File '{path}' does not exist"}
    if target.is_dir():
        return {"error_code": "INVALID_PATH", "message": f"Path '{path}' is a directory, use delete_directory instead"}

    target.unlink()
    return {"success": True, "path": str(target), "message": "File deleted successfully"}


def delete_directory(path: str, recursive: bool = False) -> Dict[str, Any]:
    """
    DESTRUCTIVE OPERATION.
    Deletes a directory. Set recursive=True explicitly to remove non-empty directories.
    """
    target = enforce_allowed_path(path)
    if not target.exists():
        return {"error_code": "PATH_NOT_FOUND", "message": f"Directory '{path}' does not exist"}
    if not target.is_dir():
        return {"error_code": "INVALID_PATH", "message": f"Path '{path}' is a file, use delete_file instead"}

    if not recursive:
        try:
            target.rmdir()
        except OSError:
            return {
                "error_code": "DIRECTORY_NOT_EMPTY",
                "message": f"Directory '{path}' is not empty. Set recursive=True to force delete."
            }
    else:
        shutil.rmtree(target)

    return {"success": True, "path": str(target), "recursive": recursive, "message": "Directory deleted successfully"}

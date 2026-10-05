import os
import zipfile
from typing import Dict, Any
from src.security.paths import enforce_allowed_path, is_zip_slip


def zip_directory(source_dir: str, output_zip_path: str) -> Dict[str, Any]:
    """
    WRITE OPERATION.
    Compresses a directory into a zip archive.
    """
    src_target = enforce_allowed_path(source_dir)
    zip_target = enforce_allowed_path(output_zip_path)

    if not src_target.exists() or not src_target.is_dir():
        return {"error_code": "PATH_NOT_FOUND", "message": f"Source directory '{source_dir}' does not exist"}

    zip_target.parent.mkdir(parents=True, exist_ok=True)

    file_count = 0
    with zipfile.ZipFile(zip_target, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(src_target):
            for file in files:
                abs_path = os.path.join(root, file)
                rel_path = os.path.relpath(abs_path, src_target)
                zipf.write(abs_path, rel_path)
                file_count += 1

    return {
        "success": True,
        "source_dir": str(src_target),
        "archive_path": str(zip_target),
        "file_count": file_count,
        "archive_size_bytes": zip_target.stat().st_size
    }


def unzip_archive(zip_path: str, extract_to_dir: str) -> Dict[str, Any]:
    """
    WRITE OPERATION.
    Extracts a zip archive to a target directory with strict Zip-Slip path traversal guards.
    """
    zip_target = enforce_allowed_path(zip_path)
    ext_target = enforce_allowed_path(extract_to_dir)

    if not zip_target.exists() or not zip_target.is_file():
        return {"error_code": "FILE_NOT_FOUND", "message": f"Archive file '{zip_path}' does not exist"}

    ext_target.mkdir(parents=True, exist_ok=True)

    extracted_count = 0
    with zipfile.ZipFile(zip_target, "r") as zipf:
        for member in zipf.infolist():
            if is_zip_slip(str(ext_target), member.filename):
                return {
                    "error_code": "SECURITY_VIOLATION",
                    "message": f"Security Exception: Zip-Slip traversal attempt detected in archive entry '{member.filename}'"
                }
            zipf.extract(member, str(ext_target))
            extracted_count += 1

    return {
        "success": True,
        "archive_path": str(zip_target),
        "extracted_to": str(ext_target),
        "extracted_files_count": extracted_count
    }

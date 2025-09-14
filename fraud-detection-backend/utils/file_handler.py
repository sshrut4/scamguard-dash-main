import os
import uuid
import shutil
from typing import Optional, Tuple
from pathlib import Path
import mimetypes

# Create upload directories
UPLOAD_DIR = Path("uploads")
AUDIO_DIR = UPLOAD_DIR / "audio"
VIDEO_DIR = UPLOAD_DIR / "video"
TEXT_DIR = UPLOAD_DIR / "text"

# Ensure directories exist
for directory in [UPLOAD_DIR, AUDIO_DIR, VIDEO_DIR, TEXT_DIR]:
    directory.mkdir(exist_ok=True)

def save_uploaded_file(file_content: bytes, filename: str, content_type: str) -> Tuple[str, str]:
    """
    Save uploaded file to appropriate directory and return file path and unique filename
    
    Args:
        file_content: Raw file content
        filename: Original filename
        content_type: MIME type of the file
    
    Returns:
        Tuple of (file_path, unique_filename)
    """
    
    # Generate unique filename
    file_extension = Path(filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    
    # Determine target directory based on content type
    if content_type.startswith('audio/'):
        target_dir = AUDIO_DIR
    elif content_type.startswith('video/'):
        target_dir = VIDEO_DIR
    else:
        target_dir = TEXT_DIR
    
    # Create full file path
    file_path = target_dir / unique_filename
    
    # Save file
    with open(file_path, 'wb') as f:
        f.write(file_content)
    
    return str(file_path), unique_filename

def validate_file_type(filename: str, allowed_types: list) -> bool:
    """
    Validate file type based on extension and MIME type
    
    Args:
        filename: Name of the file
        allowed_types: List of allowed MIME types
    
    Returns:
        True if file type is allowed, False otherwise
    """
    mime_type, _ = mimetypes.guess_type(filename)
    
    if not mime_type:
        return False
    
    return any(mime_type.startswith(allowed_type) for allowed_type in allowed_types)

def get_file_size_mb(file_path: str) -> float:
    """Get file size in MB"""
    return os.path.getsize(file_path) / (1024 * 1024)

def cleanup_old_files(directory: Path, max_age_hours: int = 24):
    """
    Clean up files older than specified hours
    
    Args:
        directory: Directory to clean up
        max_age_hours: Maximum age of files in hours
    """
    import time
    
    current_time = time.time()
    max_age_seconds = max_age_hours * 3600
    
    for file_path in directory.iterdir():
        if file_path.is_file():
            file_age = current_time - file_path.stat().st_mtime
            if file_age > max_age_seconds:
                try:
                    file_path.unlink()
                    print(f"Cleaned up old file: {file_path}")
                except Exception as e:
                    print(f"Error cleaning up file {file_path}: {e}")

def get_supported_formats() -> dict:
    """Get list of supported file formats for each content type"""
    return {
        "audio": {
            "extensions": [".wav", ".mp3", ".m4a", ".flac", ".ogg"],
            "mime_types": ["audio/wav", "audio/mpeg", "audio/mp4", "audio/flac", "audio/ogg"],
            "max_size_mb": 50
        },
        "video": {
            "extensions": [".mp4", ".avi", ".mov", ".mkv", ".webm"],
            "mime_types": ["video/mp4", "video/x-msvideo", "video/quicktime", "video/x-matroska", "video/webm"],
            "max_size_mb": 200
        },
        "text": {
            "extensions": [".txt", ".doc", ".docx", ".pdf"],
            "mime_types": ["text/plain", "application/msword", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/pdf"],
            "max_size_mb": 10
        }
    }

def validate_file_size(file_path: str, content_type: str) -> Tuple[bool, str]:
    """
    Validate file size based on content type
    
    Args:
        file_path: Path to the file
        content_type: Type of content (audio, video, text)
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    supported_formats = get_supported_formats()
    
    if content_type not in supported_formats:
        return False, f"Unsupported content type: {content_type}"
    
    max_size_mb = supported_formats[content_type]["max_size_mb"]
    file_size_mb = get_file_size_mb(file_path)
    
    if file_size_mb > max_size_mb:
        return False, f"File size ({file_size_mb:.1f}MB) exceeds maximum allowed size ({max_size_mb}MB) for {content_type}"
    
    return True, ""

def create_temp_file(content: bytes, extension: str = ".tmp") -> str:
    """
    Create a temporary file with given content
    
    Args:
        content: File content
        extension: File extension
    
    Returns:
        Path to temporary file
    """
    temp_filename = f"{uuid.uuid4()}{extension}"
    temp_path = UPLOAD_DIR / temp_filename
    
    with open(temp_path, 'wb') as f:
        f.write(content)
    
    return str(temp_path)

def delete_file(file_path: str) -> bool:
    """
    Delete a file safely
    
    Args:
        file_path: Path to file to delete
    
    Returns:
        True if successful, False otherwise
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False
    except Exception as e:
        print(f"Error deleting file {file_path}: {e}")
        return False

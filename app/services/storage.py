"""CAS Storage service for the AI Collab Server.

This module implements the low-level logic to interact with the
Context Addressed Storage subsystem, reading, hashing, and writing raw bytes.
"""

import os
import hashlib
from typing import Optional

from app.core.config import settings

# Construct the dynamic path to objects based on configuration
OBJECTS_DIR = os.path.join(settings.storage_base_dir, "objects")

# Ensure base objects storage path exists asynchronously from application startup
os.makedirs(OBJECTS_DIR, exist_ok=True)


class StorageService:
    """Service handling interactions with the local Content-Addressed Storage."""

    @staticmethod
    def get_object_path(sha256_hash: str) -> str:
        """Determines the physical disk path for a given cryptographic hash.

        Args:
            sha256_hash: A 64-character hexadecimal SHA-256 hash representing the blob.

        Returns:
            The normalized absolute or relative path to the nested CAS object.
            Example: <base_dir>/objects/e3/b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
        """
        dir_name = sha256_hash[:2]
        file_name = sha256_hash[2:]
        return os.path.join(OBJECTS_DIR, dir_name, file_name)

    @staticmethod
    def save_blob(content: bytes) -> str:
        """Writes an arbitrary byte sequence to the storage system mapping it to its hash.

        Args:
            content: The raw, immutable byte array to persist.

        Returns:
            The SHA-256 hex string corresponding to that byte content globally uniquely.
        """
        sha256_hash = hashlib.sha256(content).hexdigest()
        file_path = StorageService.get_object_path(sha256_hash)
        
        dir_path = os.path.dirname(file_path)
        os.makedirs(dir_path, exist_ok=True)
        
        # In CAS systems, identical blobs overwrite safely or no-op since hashes match
        if not os.path.exists(file_path):
            with open(file_path, "wb") as storage_file:
                storage_file.write(content)
                
        return sha256_hash

    @staticmethod
    def get_blob(sha256_hash: str) -> Optional[bytes]:
        """Retrieves a previously stored object by its exact hash constraint.

        Args:
            sha256_hash: The cryptographic key of the node object requested.

        Returns:
            The raw byte block if it exists; otherwise, None.
        """
        file_path = StorageService.get_object_path(sha256_hash)
        if os.path.exists(file_path):
            with open(file_path, "rb") as storage_file:
                return storage_file.read()
        return None

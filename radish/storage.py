"""Storage module for Radish - handles key-value storage operations."""

import time
from dataclasses import dataclass

# Special flag objects for TTL return values
NO_SUCH_KEY = object()
NO_EXPIRY_SET = object()


@dataclass
class StorageEntry:
    """Represents a storage entry with value and optional expiry."""
    value: str
    expiry: float | None = None
    

class Storage:
    """In-memory key-value storage using a dictionary."""
    
    def __init__(self):
        """Initialize an empty storage."""
        self._data: dict[str, StorageEntry] = {}
    
    def _check_and_cleanup_expired(self, key: str, now: float) -> bool:
        """Check if a key has expired and delete it if so.
        
        Args:
            key: The key to check
            now: Current timestamp in seconds
            
        Returns:
            True if key was expired and deleted, False otherwise
        """
        entry = self._data.get(key)
        if entry is None:
            return False
        
        if entry.expiry is not None and entry.expiry <= now:
            del self._data[key]
            return True
        
        return False
    
    def get(self, key: str, now: float | None = None) -> str | None:
        """Retrieve a value by key.
        
        Args:
            key: The key to look up
            now: Current timestamp in seconds. If None, uses time.time()
            
        Returns:
            The value if key exists and hasn't expired, None otherwise
        """
        if now is None:
            now = time.time()
        
        # Lazy TTL check: delete if expired
        if self._check_and_cleanup_expired(key, now):
            return None
        
        entry = self._data.get(key)
        if entry is None:
            return None
        return entry.value
    
    def set(self, key: str, value: str, ttl: float | None = None, now: float | None = None) -> None:
        """Set a key-value pair.
        
        Args:
            key: The key to set
            value: The value to associate with the key
            ttl: Optional time-to-live in seconds. If provided, expiry will be set.
            now: Current timestamp in seconds. If None, uses time.time()
        """
        if now is None:
            now = time.time()
        
        expiry = None
        if ttl is not None:
            expiry = now + ttl
        self._data[key] = StorageEntry(value=value, expiry=expiry)
    
    def delete(self, key: str) -> bool:
        """Delete a key-value pair.
        
        Args:
            key: The key to delete
            
        Returns:
            True if key was deleted, False if key didn't exist
        """
        if key in self._data:
            del self._data[key]
            return True
        return False
    
    def exists(self, key: str, now: float | None = None) -> bool:
        """Check if a key exists.
        
        Args:
            key: The key to check
            now: Current timestamp in seconds. If None, uses time.time()
            
        Returns:
            True if key exists and hasn't expired, False otherwise
        """
        if now is None:
            now = time.time()
        
        # Lazy TTL check: delete if expired
        if self._check_and_cleanup_expired(key, now):
            return False
        
        return key in self._data
    
    def get_expiry(self, key: str, now: float | None = None) -> float | type[NO_SUCH_KEY] | type[NO_EXPIRY_SET]:
        """Get the expiry timestamp for a key.
        
        Args:
            key: The key to check
            now: Current timestamp in seconds. If None, uses time.time()
            
        Returns:
            Expiry timestamp in seconds since epoch if expiry is set
            NO_SUCH_KEY if key doesn't exist or has expired
            NO_EXPIRY_SET if key exists but has no expiry set
        """
        if now is None:
            now = time.time()
        
        # Lazy TTL check: delete if expired
        if self._check_and_cleanup_expired(key, now):
            return NO_SUCH_KEY
        
        entry = self._data.get(key)
        if entry is None:
            return NO_SUCH_KEY
        
        if entry.expiry is None:
            return NO_EXPIRY_SET
        
        return entry.expiry
    
    def get_ttl(self, key: str, now: float | None = None) -> float | type[NO_SUCH_KEY] | type[NO_EXPIRY_SET]:
        """Get the remaining time-to-live for a key.
        
        Args:
            key: The key to check
            now: Current timestamp in seconds. If None, uses time.time()
            
        Returns:
            NO_SUCH_KEY if key doesn't exist or has expired
            NO_EXPIRY_SET if key exists but has no expiry set
            Remaining TTL in seconds (>= 0) if expiry is set
        """
        if now is None:
            now = time.time()
        
        # Lazy TTL check: delete if expired
        if self._check_and_cleanup_expired(key, now):
            return NO_SUCH_KEY
        
        entry = self._data.get(key)
        if entry is None:
            return NO_SUCH_KEY
        
        if entry.expiry is None:
            return NO_EXPIRY_SET
        
        remaining = entry.expiry - now
        return max(0.0, remaining) if remaining > 0 else 0.0


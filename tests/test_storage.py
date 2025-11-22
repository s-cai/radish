"""Unit tests for the Storage class."""

import pytest
import time

from radish.storage import Storage, StorageEntry, NO_SUCH_KEY, NO_EXPIRY_SET


class TestStorageEntry:
    """Tests for StorageEntry dataclass."""
    
    def test_create_entry_without_expiry(self):
        """Test creating a storage entry without expiry."""
        entry = StorageEntry(value="test")
        assert entry.value == "test"
        assert entry.expiry is None
    
    def test_create_entry_with_expiry(self):
        """Test creating a storage entry with expiry."""
        expiry = time.time() + 60.0
        entry = StorageEntry(value="test", expiry=expiry)
        assert entry.value == "test"
        assert entry.expiry == expiry


class TestStorageBasic:
    """Tests for basic storage operations."""
    
    def test_get_nonexistent_key(self):
        """Test getting a key that doesn't exist."""
        storage = Storage()
        assert storage.get("nonexistent") is None
    
    def test_set_and_get(self):
        """Test setting and getting a value."""
        storage = Storage()
        storage.set("key1", "value1")
        assert storage.get("key1") == "value1"
    
    def test_set_overwrites_existing(self):
        """Test that setting a key overwrites existing value."""
        storage = Storage()
        storage.set("key1", "value1")
        storage.set("key1", "value2")
        assert storage.get("key1") == "value2"
    
    def test_delete_existing_key(self):
        """Test deleting an existing key."""
        storage = Storage()
        storage.set("key1", "value1")
        assert storage.delete("key1") is True
        assert storage.get("key1") is None
    
    def test_delete_nonexistent_key(self):
        """Test deleting a key that doesn't exist."""
        storage = Storage()
        assert storage.delete("nonexistent") is False
    
    def test_exists(self):
        """Test checking if a key exists."""
        storage = Storage()
        assert storage.exists("key1") is False
        storage.set("key1", "value1")
        assert storage.exists("key1") is True
        storage.delete("key1")
        assert storage.exists("key1") is False


class TestStorageTTL:
    """Tests for TTL functionality."""
    
    def test_set_without_ttl(self):
        """Test setting a key without TTL."""
        storage = Storage()
        now = time.time()
        storage.set("key1", "value1", ttl=None, now=now)
        assert storage.get_expiry("key1", now=now) is NO_EXPIRY_SET
        assert storage.get_ttl("key1", now=now) is NO_EXPIRY_SET
    
    def test_set_with_ttl(self):
        """Test setting a key with TTL."""
        storage = Storage()
        now = time.time()
        storage.set("key1", "value1", ttl=60.0, now=now)
        expiry = storage.get_expiry("key1", now=now)
        assert expiry is not None
        assert expiry == now + 60.0
        
        ttl = storage.get_ttl("key1", now=now)
        assert ttl >= 59.0
        assert ttl <= 60.0
    
    def test_get_expiry_nonexistent(self):
        """Test get_expiry for nonexistent key."""
        storage = Storage()
        now = time.time()
        assert storage.get_expiry("nonexistent", now=now) is NO_SUCH_KEY
    
    def test_get_ttl_nonexistent(self):
        """Test get_ttl for nonexistent key."""
        storage = Storage()
        now = time.time()
        assert storage.get_ttl("nonexistent", now=now) is NO_SUCH_KEY
    
    def test_get_ttl_no_expiry(self):
        """Test get_ttl for key without expiry."""
        storage = Storage()
        now = time.time()
        storage.set("key1", "value1", now=now)
        assert storage.get_ttl("key1", now=now) is NO_EXPIRY_SET
    
    def test_get_ttl_with_expiry(self):
        """Test get_ttl for key with expiry."""
        storage = Storage()
        now = time.time()
        storage.set("key1", "value1", ttl=60.0, now=now)
        ttl = storage.get_ttl("key1", now=now)
        assert ttl >= 59.0
        assert ttl <= 60.0


class TestStorageLazyExpiry:
    """Tests for lazy expiry checking."""
    
    def test_get_expired_key(self):
        """Test that expired keys are deleted on get."""
        storage = Storage()
        now = time.time()
        storage.set("key1", "value1", ttl=1.0, now=now)
        
        # Before expiry
        assert storage.get("key1", now=now) == "value1"
        
        # After expiry
        future = now + 2.0
        assert storage.get("key1", now=future) is None
        assert "key1" not in storage._data
    
    def test_exists_expired_key(self):
        """Test that expired keys are deleted on exists check."""
        storage = Storage()
        now = time.time()
        storage.set("key1", "value1", ttl=1.0, now=now)
        
        # Before expiry
        assert storage.exists("key1", now=now) is True
        
        # After expiry
        future = now + 2.0
        assert storage.exists("key1", now=future) is False
        assert "key1" not in storage._data
    
    def test_get_expiry_expired_key(self):
        """Test that expired keys return NO_SUCH_KEY on get_expiry check."""
        storage = Storage()
        now = time.time()
        storage.set("key1", "value1", ttl=1.0, now=now)
        
        # After expiry
        future = now + 2.0
        assert storage.get_expiry("key1", now=future) is NO_SUCH_KEY
        assert "key1" not in storage._data
    
    def test_get_ttl_expired_key(self):
        """Test that expired keys return NO_SUCH_KEY for get_ttl."""
        storage = Storage()
        now = time.time()
        storage.set("key1", "value1", ttl=1.0, now=now)
        
        # After expiry
        future = now + 2.0
        assert storage.get_ttl("key1", now=future) is NO_SUCH_KEY
        assert "key1" not in storage._data
    
    def test_expired_key_at_exact_expiry_time(self):
        """Test that keys expire exactly at expiry time."""
        storage = Storage()
        now = time.time()
        storage.set("key1", "value1", ttl=60.0, now=now)
        
        # At exact expiry time
        expiry_time = now + 60.0
        assert storage.get("key1", now=expiry_time) is None
        assert "key1" not in storage._data
    
    def test_multiple_keys_expiry(self):
        """Test that only expired keys are deleted."""
        storage = Storage()
        now = time.time()
        
        # Set multiple keys with different TTLs
        storage.set("key1", "value1", ttl=1.0, now=now)
        storage.set("key2", "value2", ttl=60.0, now=now)
        storage.set("key3", "value3", now=now)  # No expiry
        
        # After 2 seconds
        future = now + 2.0
        
        # key1 should be expired
        assert storage.get("key1", now=future) is None
        assert "key1" not in storage._data
        
        # key2 should still exist
        assert storage.get("key2", now=future) == "value2"
        assert "key2" in storage._data
        
        # key3 should still exist
        assert storage.get("key3", now=future) == "value3"
        assert "key3" in storage._data


class TestStorageTimestampInjection:
    """Tests for timestamp injection from upstream."""
    
    def test_set_with_custom_timestamp(self):
        """Test setting with custom timestamp."""
        storage = Storage()
        custom_time = 1000.0
        storage.set("key1", "value1", ttl=60.0, now=custom_time)
        
        expiry = storage.get_expiry("key1", now=custom_time)
        assert expiry == 1060.0
    
    def test_get_with_custom_timestamp(self):
        """Test getting with custom timestamp."""
        storage = Storage()
        now = 1000.0
        storage.set("key1", "value1", ttl=60.0, now=now)
        
        # Before expiry
        assert storage.get("key1", now=now + 30.0) == "value1"
        
        # After expiry
        assert storage.get("key1", now=now + 70.0) is None
    
    def test_default_timestamp_behavior(self):
        """Test that methods work without explicit timestamp."""
        storage = Storage()
        storage.set("key1", "value1", ttl=60.0)
        
        # Should work without explicit now parameter
        value = storage.get("key1")
        assert value == "value1"
        
        ttl = storage.get_ttl("key1")
        assert ttl >= 0.0


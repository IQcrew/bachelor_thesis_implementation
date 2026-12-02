"""Hashes of file contents and keys of cached results."""
import hashlib
import json


def content_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def cache_key(file_hash: str, version: str, config: dict) -> str:
    """Key of a cached result: file content, version and settings of what computed it."""
    text = json.dumps([file_hash, version, config], sort_keys=True)
    return content_hash(text.encode("utf-8"))

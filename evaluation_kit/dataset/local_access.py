"""Explicit local-only policy for dataset discovery, previews, and evaluation."""
from contextlib import contextmanager
from contextvars import ContextVar

_LOCAL_ONLY = ContextVar("dataset_local_only", default=False)


@contextmanager
def local_only():
    token = _LOCAL_ONLY.set(True)
    try:
        yield
    finally:
        _LOCAL_ONLY.reset(token)


def require_download_permission(resource):
    if _LOCAL_ONLY.get():
        raise FileNotFoundError(f"Missing or modified local dataset resource: {resource}. Prepare the dataset explicitly.")

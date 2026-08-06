from slowapi import Limiter
from slowapi.util import get_remote_address

# In-memory limiter - fine for a single-process/demo deployment. A
# multi-worker production deployment would need a shared backend
# (Redis) via Limiter(storage_uri=...) so limits are enforced across
# processes, not just within one.
limiter = Limiter(key_func=get_remote_address)

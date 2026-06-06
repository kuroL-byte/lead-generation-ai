from redis import Redis
from rq import Queue

from app.core.config import settings


def get_queue() -> Queue:
    return Queue("default", connection=Redis.from_url(settings.redis_url))


def enqueue_or_run(func, *args, **kwargs):
    if settings.run_jobs_inline or settings.is_test:
        return func(*args, **kwargs)
    try:
        return get_queue().enqueue(func, *args, **kwargs)
    except Exception:
        return func(*args, **kwargs)


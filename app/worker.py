from redis import Redis
from rq import Queue, Worker

from app.core.config import settings


def main() -> None:
    connection = Redis.from_url(settings.redis_url)
    worker = Worker([Queue("default", connection=connection)], connection=connection)
    worker.work()


if __name__ == "__main__":
    main()


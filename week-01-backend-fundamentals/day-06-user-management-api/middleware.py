import time
import logging

from fastapi import Request

logger = logging.getLogger("user_management")


async def request_logging_middleware(request: Request, call_next):
    start_time = time.perf_counter()

    method = request.method
    path = request.url.path

    try:
        response = await call_next(request)

        duration = time.perf_counter() - start_time

        logger.info(
            "%s %s | Status: %s | Duration: %.4f seconds",
            method,
            path,
            response.status_code,
            duration
        )

        response.headers["X-Process-Time"] = str(duration)

        return response

    except Exception:
        duration = time.perf_counter() - start_time

        logger.exception(
            "%s %s | Unhandled error | Duration: %.4f seconds",
            method,
            path,
            duration
        )

        raise
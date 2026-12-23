
import logging
import time

from opentelemetry import trace

from app import models
from app.config import settings
from app.database import SessionLocal
from app.health import check_website
from app.telemetry import (
    record_website_check,
    setup_worker_telemetry,
    shutdown_telemetry,
)


logger = logging.getLogger(__name__)


def monitor_websites():
    tracer = trace.get_tracer("pluswatch-worker")

    with tracer.start_as_current_span("monitor_websites") as parent_span:
        db = SessionLocal()

        try:
            websites = (
                db.query(models.Website)
                .filter(models.Website.is_active.is_(True))
                .all()
            )

            parent_span.set_attribute(
                "websites.count",
                len(websites),
            )

            for website in websites:
                with tracer.start_as_current_span(
                    "check_website"
                ) as span:
                    span.set_attribute("website.id", website.id)

                    result = check_website(website.url)

                    status = result["status"]
                    response_time = result["response_time"]
                    status_code = result["status_code"]

                    span.set_attribute("website.status", status)

                    if status_code is not None:
                        span.set_attribute(
                            "http.response.status_code",
                            status_code,
                        )

                    if response_time is not None:
                        span.set_attribute(
                            "website.response_time_seconds",
                            response_time,
                        )

                    website_check = models.WebsiteCheck(
                        website_id=website.id,
                        status_code=status_code,
                        response_time=(
                            int(response_time * 1000)
                            if response_time is not None
                            else None
                        ),
                        is_up=status == "up",
                    )

                    db.add(website_check)

                    record_website_check(
                        status=status,
                        response_time=response_time,
                    )

                    logger.info(
                        "Website check completed",
                        extra={
                            "website_id": website.id,
                            "status": status,
                            "status_code": status_code,
                            "response_time_seconds": response_time,
                        },
                    )

            db.commit()

            logger.info(
                "Monitoring cycle completed",
                extra={"websites_checked": len(websites)},
            )

        except Exception:
            db.rollback()
            logger.exception("Monitoring cycle failed")
            raise

        finally:
            db.close()


def main():
    setup_worker_telemetry()

    logger.info("PlusWatch Worker started")

    try:
        while True:
            try:
                monitor_websites()
            except Exception:
                logger.exception("Worker cycle error")

            time.sleep(settings.CHECK_INTERVAL)

    except KeyboardInterrupt:
        logger.info("PlusWatch Worker stopping")

    finally:
        shutdown_telemetry()


if __name__ == "__main__":
    main()

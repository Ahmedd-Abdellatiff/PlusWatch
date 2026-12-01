import time

from app.config import settings
from app.database import SessionLocal
from app import models
from app.health import check_website


def monitor_websites():
    db = SessionLocal()

    try:
        websites = (
            db.query(models.Website)
            .filter(models.Website.is_active == True)
            .all()
        )

        for website in websites:
            result = check_website(website.url)

            response_time = result["response_time"]

            website_check = models.WebsiteCheck(
                website_id=website.id,
                status_code=result["status_code"],
                response_time=(
                    int(response_time * 1000)
                    if response_time is not None
                    else None
                ),
                is_up=result["status"] == "up",
            )

            db.add(website_check)

            print(
                f"Website: {website.url} | "
                f"Status: {result['status']} | "
                f"Latency: {response_time}"
            )

        db.commit()

    except Exception as error:
        db.rollback()
        print(f"Monitoring error: {error}")
        raise

    finally:
        db.close()


def main():
    print("Pulse Watch Worker started")

    while True:
        try:
            monitor_websites()

        except Exception as error:
            print(f"Worker error: {error}")

        time.sleep(settings.CHECK_INTERVAL)


if __name__ == "__main__":
    main()
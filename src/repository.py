from pg import DB, Error as PGError

from dataclasses import asdict

from src.config.env import (
    POSTGRES_USER,
    POSTGRES_PASSWORD,
    POSTGRES_DB,
    POSTGRES_HOST,
    POSTGRES_PORT,
)
from src.google_sheet.dto.project_review_price_dto import ProjectReviewPrice

db = DB(
    dbname=POSTGRES_DB,
    host=POSTGRES_HOST,
    port=int(POSTGRES_PORT),
    user=POSTGRES_USER,
    passwd=POSTGRES_PASSWORD,
)


def find_reply_by_language_and_project(language: str, project: str) -> str | None:
    query = db.query(f"""
        SELECT message, language FROM "Add_project_replies" 
        WHERE project_name='{project}'
        """)
    rows = query.dictresult()

    rows_by_language = list(filter(lambda x: x["language"] == language, rows))

    if len(rows_by_language) == 1:
        return rows_by_language[0]["message"]

    rows_by_language = list(filter(lambda x: x["language"] == "*", rows))

    if len(rows_by_language) == 1:
        return rows_by_language[0]["message"]

    return None


def update_project_review_prices(
    project_review_prices: list[ProjectReviewPrice],
) -> list[ProjectReviewPrice]:
    rows = [asdict(review_price) for review_price in project_review_prices]
    try:
        db.begin()
        db.query("""
        TRUNCATE TABLE "Project_review_prices"
        """)
        for row in rows:
            db.insert("Project_review_prices", row)
        saved_rows = db.query('SELECT * FROM "Project_review_prices"').dictresult()
        db.commit()
    except PGError as e:
        db.rollback()
        raise e

    return [
        ProjectReviewPrice(
            project_name=row["project_name"],
            language=row["language"],
            mentor_telegram_username=row["mentor_telegram_username"],
            mentor_name=row["mentor_name"],
            price=row["price"],
        )
        for row in saved_rows
    ]


def get_project_review_prices(language: str, project: str) -> list[ProjectReviewPrice]:
    query = db.query(f"""
        SELECT * FROM "Project_review_prices" 
        WHERE project_name='{project}' AND language='{language}'
    """)
    rows = query.dictresult()
    return [
        ProjectReviewPrice(
            project_name=row["project_name"],
            language=row["language"],
            mentor_telegram_username=row["mentor_telegram_username"],
            mentor_name=row["mentor_name"],
            price=row["price"],
        )
        for row in rows
    ]

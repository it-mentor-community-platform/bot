import logging

from pg import DB

from dataclasses import astuple, fields

from src.config import env
from src.repository.entities import ProjectReviewPrice

db = DB(
    dbname=env.POSTGRES_DB,
    host=env.POSTGRES_HOST,
    port=int(env.POSTGRES_PORT),
    user=env.POSTGRES_USER,
    passwd=env.POSTGRES_PASSWORD,
)
log = logging.getLogger(__name__)


def find_reply_for(language: str, project: str) -> str | None:
    query = db.query(
        """
        SELECT message FROM "Add_project_replies"
        WHERE project_name = $1 AND language IN ($2, '*')
        ORDER BY language = $2 DESC
        LIMIT 1
        """,
        project,
        language,
    )
    rows = query.dictresult()
    if len(rows) == 0:
        return None

    return rows[0]["message"]  # pyright: ignore[reportReturnType]


def update_project_review_prices(prices: list[ProjectReviewPrice]) -> bool:
    try:
        with db:
            _ = db.truncate("Project_review_prices")
            _ = db.inserttable(  # pyright: ignore[reportUnknownMemberType]
                table="Project_review_prices",
                values=[astuple(price) for price in prices],
                columns=[f.name for f in fields(ProjectReviewPrice)],
            )
            return True
    except Exception:
        log.exception("Failed to update project review prices")
        return False


# pyright: reportArgumentType=false
def find_project_review_prices(language: str, project: str) -> list[ProjectReviewPrice]:
    query = db.query(
        """
        SELECT project_name, language, mentor_telegram_username, mentor_name, price FROM "Project_review_prices"
        WHERE project_name = $1 AND language = $2
        """,
        project,
        language,
    )
    return [ProjectReviewPrice(**row) for row in query.dictresult()]

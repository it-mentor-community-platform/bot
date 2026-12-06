import json
import gspread
from gspread.auth import DEFAULT_SCOPES, READONLY_SCOPES
from gspread.worksheet import Worksheet

from src.config import env
from src.google_sheet.constants.interview_collection_sheet_constants import (
    SUMMARY_SHEET_TITLE,
)
from src.google_sheet.constants.project_reviews_prices_constants import (
    PROJECT_REVIEWS_PRICES_SHEET_TITLE,
)
from src.google_sheet.constants.projects_reviews_sheet_constants import (
    PROJECTS_SHEET,
    REVIEWS_SHEET,
)

service_account_key = json.loads(env.GOOGLE_SERVICE_ACCOUNT_JSON_KEY)


def get_projects_sheet(editable: bool = False) -> Worksheet:
    client = gspread.auth.service_account_from_dict(
        service_account_key,
        scopes=(DEFAULT_SCOPES if editable else READONLY_SCOPES),
    )

    return client.open_by_key(env.PROJECTS_REVIEWS_SPREADSHEET_ID).get_worksheet(
        PROJECTS_SHEET
    )


def get_reviews_sheet(editable: bool = False) -> Worksheet:
    client = gspread.auth.service_account_from_dict(
        service_account_key,
        scopes=(DEFAULT_SCOPES if editable else READONLY_SCOPES),
    )

    return client.open_by_key(env.PROJECTS_REVIEWS_SPREADSHEET_ID).get_worksheet(
        REVIEWS_SHEET
    )


def get_interviews_sheet(lang: str, editable: bool = False) -> Worksheet:
    client = gspread.auth.service_account_from_dict(
        service_account_key,
        scopes=(DEFAULT_SCOPES if editable else READONLY_SCOPES),
    )
    spreadsheet_id = (
        env.JAVA_INTERVIEW_COLLECTION_SPREADSHEET_ID
        if lang.lower() == "java"
        else env.PYTHON_INTERVIEW_COLLECTION_SPREADSHEET_ID
    )

    return client.open_by_key(spreadsheet_id).worksheet(SUMMARY_SHEET_TITLE)


def get_guaranteed_reviews_sheet() -> Worksheet:
    client = gspread.auth.service_account_from_dict(
        service_account_key,
        scopes=READONLY_SCOPES,
    )
    spreadsheet_id = env.GUARANTEED_REVIEWS_SPREADSHEET_ID
    return client.open_by_key(spreadsheet_id).worksheet(
        PROJECT_REVIEWS_PRICES_SHEET_TITLE
    )

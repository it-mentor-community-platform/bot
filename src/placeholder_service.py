from dataclasses import dataclass
from enum import StrEnum
import logging
import re
from collections.abc import Callable

from src.config import constants
from src.repository import repository

log = logging.getLogger(__name__)


@dataclass
class PlaceholderContext:
    project_name: constants.ProjectName | None = None
    project_language: str | None = None
    format: Callable[[str], str] | None = None


_placeholder_pattern = re.compile(r"\$\{[A-Z][A-Z0-9_]*\}")


class _Placeholder(StrEnum):
    PROJECT_REVIEWERS = "${PROJECT_REVIEWERS}"


def substitue_placeholder(text: str, context: PlaceholderContext) -> str:
    def _substitute(match: re.Match[str]) -> str:
        placeholder = match.group(0)
        match placeholder:
            case _Placeholder.PROJECT_REVIEWERS:
                return _substitute_project_reviewers(context)
            case _:
                log.warning(
                    f"No substitution available for placeholder '{placeholder}'"
                )
                return placeholder

    return _placeholder_pattern.sub(_substitute, text)


def _substitute_project_reviewers(context: PlaceholderContext) -> str:
    if context.project_name is None:
        log.error(
            f"project_name is required for '{_Placeholder.PROJECT_REVIEWERS}' substitution"
        )
        return _Placeholder.PROJECT_REVIEWERS
    if context.project_language is None:
        log.error(
            f"project_language is required for '{_Placeholder.PROJECT_REVIEWERS}' substitution"
        )
        return _Placeholder.PROJECT_REVIEWERS

    review_prices = repository.find_project_review_prices(
        context.project_language, context.project_name
    )

    reviewers: list[str] = []

    for review_info in review_prices:
        reviewers.append(
            f"{review_info.mentor_name} {review_info.mentor_telegram_username} ({review_info.price})"
        )

    substitution = ", ".join(reviewers)

    log.info(f"substitution = {substitution}")

    if context.format is None:
        return substitution

    return context.format(substitution)

import logging
import re
from collections.abc import Callable

from telegram import Message

from src.config import constants
from src.repository import repository

log = logging.getLogger(__name__)

Resolver = Callable[[list[str], Message], str]

PLACEHOLDER_PATTERN = re.compile(r"\$\{([A-Z][A-Z0-9_]*)\}")


def resolve_project_reviewers(
    command_args: list[str],
    _: Message,
) -> str:
    language, project_name = command_args
    ru_project_name = constants.PROJECT_RUSSIAN_NAMES[project_name]
    project_review_prices = repository.find_project_review_prices(
        language, ru_project_name
    )

    mentors = []

    for mentor in project_review_prices:
        mentors.append(
            f"{mentor.mentor_name} "
            f"{mentor.mentor_telegram_username}"
            f"\({mentor.price}\)"
        )

    return ", ".join(mentors)


PLACEHOLDER_RESOLVERS: dict[str, Resolver] = {
    "PROJECT_REVIEWERS": resolve_project_reviewers,
}


def resolve_template(
    reply_template: str,
    command_args: list[str],
    replied_message: Message,
) -> str:

    def replace_placeholder(match: re.Match) -> str:
        placeholder_name = match.group(1)

        resolver = PLACEHOLDER_RESOLVERS.get(placeholder_name)

        if resolver is None:
            log.error(
                f"Placeholder resolver for placeholder {placeholder_name} not found"
            )
            raise ValueError(
                f"Placeholder resolver for placeholder {placeholder_name} not found"
            )

        return resolver(command_args, replied_message)

    return PLACEHOLDER_PATTERN.sub(replace_placeholder, reply_template)

import asyncio
import logging
from dataclasses import dataclass
from collections import defaultdict
from re import M
import textwrap

from google.auth import default
from telegram import Update, ChatMember
from telegram.constants import ChatMemberStatus, ParseMode
from telegram.ext import ContextTypes

from src.config import constants
from src.google_sheet.dto.project_review_price_dto import ProjectReviewPrice
from src.google_sheet import google_sheet_service
from src.handler import util
from src.repository import entities, repository

UPDATE_REVIEW_PRICE_COMMAND_NAME = "updatereviewprices"

log = logging.getLogger(__name__)


@dataclass
class Mentor:
    username: str
    name: str
    price: str | None


type MentorsByProject = dict[str, list[Mentor]]
type ProjectsByLanguage = dict[str, MentorsByProject]


async def update_review_prices(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    chat = update.effective_chat
    chat_member = update.effective_user
    command_message = update.message

    assert (
        chat is not None
    ), f"{UPDATE_REVIEW_PRICE_COMMAND_NAME} command should be used in chat, it must not be None"
    assert (
        chat_member is not None
    ), f"{UPDATE_REVIEW_PRICE_COMMAND_NAME} command should be used by user, it must not be None"
    assert (
        command_message is not None
    ), f"{UPDATE_REVIEW_PRICE_COMMAND_NAME} command cannot be None"

    async def reply_with_error(text: str) -> None:
        error_message = await context.bot.send_message(
            chat_id=chat.id,
            text=text,
            reply_to_message_id=command_message.id,
        )
        await asyncio.sleep(10)
        _ = await context.bot.delete_messages(
            chat_id=chat.id,
            message_ids=[command_message.id, error_message.id],
        )
        return

    chat_member = await update.get_bot().get_chat_member(chat.id, chat_member.id)

    if not is_admin(chat_member):
        log.error(
            f"{UPDATE_REVIEW_PRICE_COMMAND_NAME} was called by not admin user: {chat_member.user.id}-{chat_member.status}"
        )
        await reply_with_error("У вас нет прав на использование данной команды")
        return

    projects_review_prices = google_sheet_service.get_project_review_prices()
    successful = repository.update_project_review_prices(
        list(map(_to_db_entity, projects_review_prices))
    )
    if not successful:
        await reply_with_error("Не удалось обновить таблицу с ценами на ревью проектов")
        return

    _ = await context.bot.delete_message(
        chat_id=chat.id,
        message_id=command_message.id,
    )

    projects_by_language: ProjectsByLanguage = {}

    for review_info in projects_review_prices:
        projects = projects_by_language.setdefault(
            review_info.language.capitalize(), {}
        )
        mentors = projects.setdefault(review_info.project_name, [])
        mentors.append(
            Mentor(
                username=review_info.mentor_telegram_username,
                name=review_info.mentor_name,
                price=review_info.price,
            )
        )

    log.info(projects_by_language)

    language_blocks: list[str] = []
    for language, projects in projects_by_language.items():
        project_blocks: list[str] = []

        for project, mentors in projects.items():
            mentor_prices = ", ".join(
                map(lambda x: f"{x.name} {x.username}({x.price})", mentors)
            )
            project_blocks.append(
                util.escape_special_chars(f"{project} - {mentor_prices}")
            )

        language_blocks.append(f"*{language}*\n\n{"\n\n".join(project_blocks)}")

    mentors = {x.mentor_telegram_username.lower() for x in projects_review_prices}

    header = textwrap.dedent(util.escape_special_chars(f"""
    Обновление БД с ценами на ревью проектов прошло успешно

    Всего менторов - {len(mentors)}, всего цен - {len(projects_review_prices)}

    """))

    message = header + "\n\n".join(language_blocks)

    _ = await context.bot.send_message(
        chat_id=chat.id,
        text=message,
        parse_mode=ParseMode.MARKDOWN_V2,
        message_thread_id=command_message.message_thread_id,
        disable_web_page_preview=True,
    )


def is_admin(user: ChatMember) -> bool:
    return (
        user.status == ChatMemberStatus.ADMINISTRATOR
        or user.status == ChatMemberStatus.OWNER
    )


def _to_db_entity(obj: ProjectReviewPrice) -> entities.ProjectReviewPrice:
    return entities.ProjectReviewPrice(
        project_name=obj.project_name,
        language=obj.language,
        mentor_telegram_username=obj.mentor_telegram_username,
        mentor_name=obj.mentor_name,
        price=obj.price,
    )

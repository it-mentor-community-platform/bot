import asyncio
import logging
from dataclasses import dataclass
from collections import defaultdict

from telegram import Update, ChatMember
from telegram.constants import ChatMemberStatus, ParseMode
from telegram.ext import ContextTypes

from src.google_sheet.dto.project_review_price_dto import ProjectReviewPrice
from src.google_sheet import google_sheet_service
from src.repository import entities, repository

UPDATE_REVIEW_PRICE_COMMAND_NAME = "updatereviewprices"

log = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class ReviewPricesReport:
    reviews_by_language: dict[str, list[ProjectReviewPrice]]
    mentors_count: int
    prices_count: int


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

    _ = await context.bot.delete_message(
        chat_id=chat.id,
        message_id=command_message.id,
    )

    review_price_report = _form_report(projects_review_prices)
    reply_message = _form_success_message(review_price_report)

    _ = await context.bot.send_message(
        chat_id=chat.id, text=reply_message, parse_mode=ParseMode.HTML
    )


def is_admin(user: ChatMember) -> bool:
    return (
        user.status == ChatMemberStatus.ADMINISTRATOR
        or user.status == ChatMemberStatus.OWNER
    )


def _form_report(project_review_prices: list[ProjectReviewPrice]) -> ReviewPricesReport:
    reviews_by_language = defaultdict(list[ProjectReviewPrice])
    mentors: set[str] = set()

    for review_price in project_review_prices:
        reviews_by_language[review_price.language].append(review_price)
        mentors.add(review_price.mentor_telegram_username)

    return ReviewPricesReport(
        reviews_by_language=reviews_by_language,
        mentors_count=len(mentors),
        prices_count=len(project_review_prices),
    )


def _form_success_message(review_price_report: ReviewPricesReport) -> str:
    messages = [
        "Обновление БД с ценами на ревью проектов прошло успешно.\n",
        (
            f"\nВсего менторов - {review_price_report.mentors_count}, "
            f"всего цен - {review_price_report.prices_count}.\n"
        ),
    ]

    for language, review_prices in review_price_report.reviews_by_language.items():
        messages.append(f"<b>\n{language}\n</b>")

        projects: dict[str, list[str]] = defaultdict(list)

        for review_price in review_prices:

            mentor = (
                f"{review_price.mentor_name} "
                f"{review_price.mentor_telegram_username}"
                f"({review_price.price})"
            )

            projects[review_price.project_name].append(mentor)

        for project_name, mentors in projects.items():
            messages.append(f"\n{project_name} - {', '.join(mentors)}\n")

    return "".join(messages)


def _to_db_entity(obj: ProjectReviewPrice) -> entities.ProjectReviewPrice:
    return entities.ProjectReviewPrice(
        project_name=obj.project_name,
        language=obj.language,
        mentor_telegram_username=obj.mentor_telegram_username,
        mentor_name=obj.mentor_name,
        price=obj.price,
    )

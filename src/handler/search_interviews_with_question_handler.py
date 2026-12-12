import asyncio
import logging
import re

from telegram import Message, Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from src.google_sheet import google_sheet_service
from src.google_sheet.dto.interview_question_dto import InterviewQuestion
from src.config import env
from src.handler import util

SEARCH_INTERVIEWS_WITH_QUESTION_COMMAND_REGEXP = r"qp?\d+"

log = logging.getLogger(__name__)


async def search_interviews_with_question(
    update: Update, context: ContextTypes.DEFAULT_TYPE
):
    chat = update.effective_chat
    command_message = update.effective_message

    assert chat is not None, "Chat in which command is called cannot be None"
    assert command_message is not None, "Message that triggered bot cannot be None"

    if not is_allowed_chat(chat.id):
        error = await context.bot.send_message(
            chat_id=chat.id,
            text="Команда запрещена в этом чате",
            reply_to_message_id=command_message.id,
            parse_mode=ParseMode.MARKDOWN_V2,
        )
        await asyncio.sleep(10)
        _ = await context.bot.delete_messages(
            chat_id=chat.id,
            message_ids=[error.id, command_message.id],
        )
        return

    lang = get_language_from_message(command_message)
    question_id = get_question_id(command_message)

    if question_id <= 0:
        _ = await context.bot.send_message(
            chat_id=chat.id,
            text="Id вопросов начинаются с единицы",
            reply_to_message_id=command_message.id,
            parse_mode=ParseMode.MARKDOWN_V2,
        )
        return

    question = google_sheet_service.get_interview_question_by_id(question_id, lang)

    if question is None:
        _ = await context.bot.send_message(
            chat_id=chat.id,
            text="В коллекции собеседований нет такого вопроса",
            reply_to_message_id=command_message.id,
            parse_mode=ParseMode.MARKDOWN_V2,
        )
        return

    answers = "\n".join(get_answers(question, 5))

    if len(answers) == 0:
        _ = await context.bot.send_message(
            chat_id=chat.id,
            text="В коллекции собеседований нет ответов на этот вопрос",
            reply_to_message_id=command_message.id,
            parse_mode=ParseMode.MARKDOWN_V2,
        )
        return

    question_popularity = util.escape_special_chars(str(question.popularity))
    question_text = util.escape_special_chars(question.question)
    response_header = f"Ответы на вопрос \\#{question_id}: `{question_text}` \\({question_popularity}%\\) из коллекции собеседований:\n\n"
    response = response_header + answers

    _ = await context.bot.send_message(
        chat_id=chat.id,
        text=response,
        reply_to_message_id=command_message.id,
        parse_mode=ParseMode.MARKDOWN_V2,
    )


def is_allowed_chat(chat_id: int) -> bool:
    allowed_chat_ids = env.SEARCH_INTERVIEW_QUESTIONS_COMMAND_CHAT_IDS
    allowed_chat_ids = allowed_chat_ids.split(",")
    allowed_chat_ids = list(map(int, allowed_chat_ids))

    if chat_id in allowed_chat_ids:
        return True

    return False


def get_answers(question: InterviewQuestion, amount: int) -> list[str]:
    answers: list[str] = []

    for timestamp in question.timestamps:
        if len(answers) >= amount:
            break

        name = util.escape_special_chars(timestamp.interview.name)
        link = timestamp.interview.link
        timestamp_text = util.escape_special_chars(timestamp.timestamp)

        answers.append(f"\\- [{name}]({link}) {timestamp_text}")

    return answers


def get_question_id(message: Message) -> int:
    assert message.text is not None

    match = re.search(r"\d+", message.text)

    assert (
        match is not None
    ), "Question id absent in user message. This must not happen as the python-telegram-bot handler shouldn't be triggered if the /q command don't have any digits after it"

    return int(match.group())


def get_language_from_message(message: Message) -> str:
    assert message.text is not None
    if "qp" in message.text.lower():
        return "python"
    return "java"


from dataclasses import dataclass

@dataclass(slots=True, frozen=True)
class ProjectReviewPrice:
    project_name: str
    language: str
    mentor_telegram_username: str
    mentor_name: str
    price: str

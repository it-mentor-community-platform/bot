from dataclasses import dataclass, field


@dataclass(frozen=True)
class ProjectReviewPrice:
    project_name: str
    language: str
    mentor_telegram_username: str
    mentor_name: str
    price: str
    id: int | None = field(default=None, kw_only=True)

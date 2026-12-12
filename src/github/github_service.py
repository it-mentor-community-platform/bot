from datetime import datetime
import logging
from collections.abc import Callable
from src import template_service
from src.github import github_client
from src.config import env
from src.config import constants
from src.google_sheet.dto.project_with_review_dto import ProjectWithReview

log = logging.getLogger(__name__)


def update_java_projects(projects: list[ProjectWithReview]) -> str | None:
    log.info(
        f"Updating finished projects in the {env.JAVA_BACKEND_COURSE_SITE_REPO_NAME} repository"
    )

    last_master_commit_sha = github_client.get_last_commit_sha_of_branch(
        "main",
        repo=env.JAVA_BACKEND_COURSE_SITE_REPO_NAME,
    )

    if last_master_commit_sha is None:
        log.error(
            "Hash of the last commit in the main branch is unknown, cannot continue"
        )
        raise Exception("Ошибка при создании новой ветки для изменений")

    timestamp = datetime.now().strftime("%Y-%m-%d")

    branch_name = f"finished-projects-update-{timestamp}"

    branch_created = github_client.create_branch(
        branch_name, last_master_commit_sha, repo=env.JAVA_BACKEND_COURSE_SITE_REPO_NAME
    )

    if not branch_created:
        log.error(f"Branch {branch_name} was not created, cannot continue")
        raise Exception(
            f"Ошибка при создании `{branch_name}` ветки для коммита изменений списка проектов"
        )

    commits = 0

    for project_name in constants.PROJECT_NAMES:
        file = github_client.get_file_content(
            f"/content/finished-projects/{project_name}.md",
            repo=env.JAVA_BACKEND_COURSE_SITE_REPO_NAME,
        )

        if file is None:
            log.error(
                f"/content/finished-projects/{project_name}.md is None, cannot continue"
            )
            raise Exception(
                f"Ошибка чтения файла `/content/finished-projects/{project_name}.md` из {env.JAVA_BACKEND_COURSE_SITE_REPO_NAME} репозитория"
            )

        file_content = file[0]
        file_sha = file[1]

        updated_file = template_service.render_java_template(projects, project_name)

        if file_content == updated_file:
            log.warning(
                f"File /content/finished-projects/{project_name}.md has no changes, nothing to commit"
            )
            continue

        commit_message = (
            f"finished projects: updated {project_name} projects by bot at {timestamp}"
        )

        file_content_updated = github_client.update_file_content(
            sha=file_sha,
            path=f"/content/finished-projects/{project_name}.md",
            content=updated_file,
            branch=branch_name,
            commit_message=commit_message,
            repo=env.JAVA_BACKEND_COURSE_SITE_REPO_NAME,
        )

        if not file_content_updated:
            log.error(
                f"Content of file /content/finished-projects/{project_name}.md in the branch {branch_name} was not updated, cannot continue"
            )
            raise Exception(
                f"Ошибка при попытке создать коммит с обновленным списком проектов {project_name} в ветке `{branch_name}`"
            )

        commits += 1

    if commits == 0:
        log.warning("No commits were made, PR will not be created")
        return None

    pr_title = branch_name.replace("-", " ", 3).capitalize()

    pr_link = github_client.create_pull_request(
        head=branch_name,
        base="main",
        title=pr_title,
        body=pr_title,
        repo=env.JAVA_BACKEND_COURSE_SITE_REPO_NAME,
    )

    if pr_link is None:
        log.error(
            f"Pull request from {branch_name} to main was not created, cannot continue"
        )
        raise Exception(
            f"Ошибка при попытке создать PR из ветки `{branch_name}` в main"
        )

    return pr_link


def update_python_projects(projects: list[ProjectWithReview]) -> str | None:
    return _update_projects(
        projects,
        env.PYTHON_BACKEND_COURSE_SITE_REPO_NAME,
        template_service.render_python_template,
    )


def update_go_projects(projects: list[ProjectWithReview]) -> str | None:
    return _update_projects(
        projects,
        env.GOLANG_BACKEND_COURSE_SITE_REPO_NAME,
        template_service.render_go_template,
    )


def _update_projects(
    projects: list[ProjectWithReview],
    repo: str,
    template_fun: Callable[[list[ProjectWithReview]], str],
) -> str | None:
    log.info(f"Updating finished projects in the {repo} repository")

    last_master_commit_sha = github_client.get_last_commit_sha_of_branch(
        "main",
        repo=repo,
    )

    if last_master_commit_sha is None:
        log.error(
            "Hash of the last commit in the main branch is unknown, cannot continue"
        )
        raise Exception("Ошибка при создании новой ветки для изменений")

    timestamp = datetime.now().strftime("%Y-%m-%d")

    branch_name = f"finished-projects-update-{timestamp}"

    branch_created = github_client.create_branch(
        branch_name,
        last_master_commit_sha,
        repo=repo,
    )

    if not branch_created:
        log.error(f"Branch {branch_name} was not created, cannot continue")
        raise Exception(
            f"Ошибка при создании `{branch_name}` ветки для коммита изменений списка проектов в {repo} репозитории"
        )

    file = github_client.get_file_content(
        f"/content/finished-projects.md",
        repo=repo,
    )

    if file is None:
        log.error(f"/content/finished-projects.md is None, cannot continue")
        raise Exception(
            f"Ошибка чтения файла `/content/finished-projects.md` из {repo} репозитория"
        )

    file_content = file[0]
    file_sha = file[1]

    updated_file = template_fun(projects)

    if file_content == updated_file:
        log.warning(
            "File /content/finished-projects.md has no changes, nothing to commit"
        )
        return None

    commit_message = f"finished projects: updated projects by bot at {timestamp}"

    file_content_updated = github_client.update_file_content(
        sha=file_sha,
        path=f"/content/finished-projects.md",
        content=updated_file,
        branch=branch_name,
        commit_message=commit_message,
        repo=repo,
    )

    if not file_content_updated:
        log.error(
            f"Content of file /content/finished-projects.md in the branch {branch_name} was not updated, cannot continue"
        )
        raise Exception(
            f"Ошибка при попытке создать коммит с обновленным списком проектов в ветке `{branch_name}`"
        )

    pr_title = branch_name.replace("-", " ", 3).capitalize()

    pr_link = github_client.create_pull_request(
        head=branch_name,
        base="main",
        title=pr_title,
        body=pr_title,
        repo=repo,
    )

    if pr_link is None:
        log.error(
            f"Pull request from {branch_name} to main was not created, cannot continue"
        )
        raise Exception(
            f"Ошибка при попытке создать PR из ветки `{branch_name}` в main"
        )

    return pr_link

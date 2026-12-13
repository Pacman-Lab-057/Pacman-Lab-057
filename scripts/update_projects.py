
import json
import os
import urllib.request
from urllib.error import HTTPError

USERNAME = "Pacman-Lab-057"
README_FILE = "README.md"

START_MARKER = "<!-- PROJECTS:START -->"
END_MARKER = "<!-- PROJECTS:END -->"

API_URL = (
    f"https://api.github.com/users/{USERNAME}/repos"
    "?type=owner&sort=pushed&direction=desc&per_page=100"
)


def fetch_repositories():
    token = os.environ.get("GITHUB_TOKEN")

    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "GitHub-Profile-Updater",
    }

    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(API_URL, headers=headers)

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))

    except HTTPError as error:
        raise RuntimeError(
            f"GitHub API request failed: HTTP {error.code}"
        ) from error


def build_project_section(repositories):
    projects = [
        repo for repo in repositories
        if not repo["fork"]
        and not repo["archived"]
        and repo["name"].lower() != USERNAME.lower()
    ]

    projects.sort(
        key=lambda repo: repo.get("pushed_at") or "",
        reverse=True
    )

    projects = projects[:6]

    if not projects:
        return "*No public projects found yet.*"

    lines = []

    for repo in projects:
        name = repo["name"]
        url = repo["html_url"]

        description = (
            repo.get("description")
            or "No description provided."
        )

        description = (
            description.replace("\n", " ")
            .replace("\r", " ")
            .replace("|", "\\|")
        )

        language = repo.get("language") or "Not specified"
        stars = repo.get("stargazers_count", 0)
        forks = repo.get("forks_count", 0)

        lines.append(
            f"### [{name}]({url})\n"
            f"{description}\n\n"
            f"**Language:** {language} · "
            f"⭐ {stars} · "
            f"🍴 {forks}\n"
        )

    return "\n".join(lines)


def update_readme(project_section):
    with open(README_FILE, "r", encoding="utf-8") as file:
        readme = file.read()

    if START_MARKER not in readme or END_MARKER not in readme:
        raise RuntimeError("Project section markers not found.")

    start = readme.index(START_MARKER) + len(START_MARKER)
    end = readme.index(END_MARKER)

    if end < start:
        raise RuntimeError("Invalid project section markers.")

    updated = (
        readme[:start]
        + "\n\n"
        + project_section
        + "\n\n"
        + readme[end:]
    )

    if updated == readme:
        print("README is already up to date.")
        return

    with open(README_FILE, "w", encoding="utf-8") as file:
        file.write(updated)

    print("GitHub profile README updated successfully.")


if __name__ == "__main__":
    repositories = fetch_repositories()
    section = build_project_section(repositories)
    update_readme(section)

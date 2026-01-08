import sys
import argparse
from pathlib import Path
from git import Repo
from datetime import datetime, timedelta
import calendar

DEFAULT_SCAN = 0


def main():

    parser = argparse.ArgumentParser()

    # TODO: Add documentation help for each arguments
    parser.add_argument("--add")
    parser.add_argument("--email")

    args = parser.parse_args()

    folder = args.add
    email = args.email

    if folder:
        print(folder)
        scan(folder)
        return

    stats(email)


def scan(path: str):
    folder = Path(path)
    if folder.is_dir():
        print("Found folder: start scanning")
        repositories = scan_folder_recursively(folder)
        dotfile_path = get_dotfile_path()
        add_repo(dotfile_path, repositories)
    else:
        raise NotADirectoryError("No folder exists at the location specified")


def parse_dotfiles(dotfile: Path) -> list[str]:
    return dotfile.read_text().splitlines()


DAYS_IN_LAST_SIX_MONTHS = 183
WEEKS_IN_LAST_SIX_MONTHS = 26
OUT_OF_RANGE = 9999


def count_days_since_date(committed_datetime: datetime) -> int:
    date_diff = datetime.now() - committed_datetime.replace(tzinfo=None)
    return date_diff.days


def calc_offset() -> int:
    offset = 0
    weekday = datetime.today().weekday()
    match weekday:
        case calendar.MONDAY:
            offset = 7
        case calendar.TUESDAY:
            offset = 6
        case calendar.WEDNESDAY:
            offset = 5
        case calendar.THURSDAY:
            offset = 4
        case calendar.FRIDAY:
            offset = 3
        case calendar.SATURDAY:
            offset = 2
        case calendar.SUNDAY:
            offset = 1
    return offset


def fill_commits(
    email: str, path: str, commits: dict[int, int] | None
) -> dict[int, int] | None:
    repo = Repo(path=path)
    commits_from_head = repo.iter_commits("HEAD")

    offset = calc_offset()
    for commit in commits_from_head:
        days_ago = count_days_since_date(commit.committed_datetime) + offset
        if commit.author.email != email:
            continue
        if days_ago != OUT_OF_RANGE and commits:
            try:
                commits[days_ago] += 1
            except KeyError:
                print(f"Key Error: days_ago: {days_ago}")

    return commits


def process_repositories(email: str) -> dict[int, int] | None:
    dotfile = get_dotfile_path()
    repos = parse_dotfiles(dotfile=dotfile)
    days_in_map = DAYS_IN_LAST_SIX_MONTHS
    commits = dict.fromkeys(range(days_in_map), 0)
    for repo_path in repos:
        commits = fill_commits(email, repo_path, commits)

    return commits


def stats(email: str):
    commits = process_repositories(email)
    if commits:
        print_stat(commits)


def sort_map(commits: dict[int, int]) -> list[int]:
    keys: list[int] = []
    for key, _ in commits.items():
        keys.append(key)

    keys.sort()
    return keys


type Column = list[int]


def build_columns(keys: list[int], commits: dict[int, int]) -> dict[int, Column]:
    columns: dict[int, Column] = {}
    col: Column = []
    for key in keys:
        week = key // 7
        dayinweek = key % 7
        if dayinweek == 0:
            col = []
        col.append(commits[key])
        if dayinweek == 6:
            columns[week] = col

    return columns


def get_beginning_of_day() -> datetime:
    return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)


def print_months():
    week = get_beginning_of_day() - timedelta(hours=DAYS_IN_LAST_SIX_MONTHS * 24)
    month = week.month
    print("         ", end="")
    print(f"{week.strftime("%b")} ", end="")
    while True:
        if week.month != month:
            print(f"{week.strftime("%b")} ", end="")
            month = week.month
        else:
            print("    ", end="")
        week = week + timedelta(days=7)
        if week > datetime.now():
            break
    print()


def print_day_col(day: int):
    out = "     "
    match day:
        case 1:
            out = " Mon "
        case 3:
            out = " Wed "
        case 5:
            out = " Fri "

    print(out, end="")


def print_cell(value: int, today: bool):
    escape = "\033[0;37;40m"

    if value > 0 and value < 5:
        escape = "\033[1;30;47m"
    elif value >= 5 and value < 10:
        escape = "\033[1;30;43m"
    elif value >= 10:
        escape = "\033[1;30;42m"
    if today:
        escape = "\033[1;37;45m"
    if value == 0:
        print(f"{escape}  - \033[0m", end="")
        return

    val_str = f"  {value} "
    if value >= 10:
        val_str = f" {value} "
    if value >= 100:
        val_str = f"{value} "
    print(f"{escape}{val_str}\033[0m", end="")


def print_cells(cols: dict[int, Column]):
    print("Printing stats")
    print_months()
    for j in range(6, -1, -1):
        for i in range(WEEKS_IN_LAST_SIX_MONTHS + 1, -1, -1):
            if i == WEEKS_IN_LAST_SIX_MONTHS + 1:
                print_day_col(j)
            if i in cols:
                col = cols[i]
                if i == 0 and j == calc_offset() - 1:
                    print_cell(col[j], True)
                    continue
                else:
                    if len(col) > j:
                        print_cell(col[j], False)
                        continue
            print_cell(0, False)
        print()


def print_stat(commits: dict[int, int]):
    keys = sort_map(commits)
    cols = build_columns(keys, commits)
    print_cells(cols)


def write_repo(dotfile_path: Path, repos: list[str]):
    dotfile_path.write_text("\n".join(repos))


def add_repo(dotfile: Path, repositories: list[str]):
    current_repos = dotfile.read_text().splitlines()
    repos = current_repos + repositories
    repos = list(dict.fromkeys(repos))
    write_repo(dotfile_path=dotfile, repos=repos)


def get_dotfile_path() -> Path:
    home = Path.home()
    dotfile = str(home) + "/.gitstats"
    dotfile_path = Path(dotfile)
    if not dotfile_path.is_dir() and not dotfile_path.is_file():
        dotfile_path.touch()
    return dotfile_path


def scan_folder_recursively(folder: Path) -> list[str]:
    git_folders = []
    folders = folder.rglob("*")
    for child in folders:
        if ".venv" in child.parts:
            continue
        if child.is_dir():
            if ".git" in child.name:
                git_folders.append(str(child))
            else:
                scan_folder_recursively(child)
    return git_folders


if __name__ == "__main__":
    main()

import csv
import time
import typing as t
from pathlib import Path

from rich.console import Console, Group
from rich.panel import Panel
from rich.rule import Rule

from . import __version__

console = Console(log_time=False)

__all__ = [
    "console",
    "export_results",
    "print_banner",
    "show_results",
]

INFO: str = "[bold blue]*[/bold blue]"
OK: str = "[bold #c7ff70]✔[/bold #c7ff70]"
WARN: str = "[bold yellow]✘[/bold yellow]"
ERR: str = "[bold red]✘[/bold red]"

def print_banner():
    console.print(
        f"""
[#FFD43B]    ▄▖▌    ▘[/]
[#306998]▛▌▌▌[/][#FFD43B]▌▌▛▌▛▛▌▌▀▌[/]
[#306998]▙▌▙▌[/][#FFD43B]▛▌▌▌▌▌▌▌█▌[/]
[#306998]▌ ▄▌[/]{__version__}
"""
    )


def show_results(search: dict, limit: int, show_all: bool = False):
    """
    Page search results to console.

    :param search: Search response object from ahmia.search
    :param limit: Maximum number of results to display
    :param show_all: Override the limit parameter and display all results
    """

    is_success = search["success"]

    if is_success:
        all_results: list = search["results"]
        sliced_results: list = all_results[:limit]

        results: list = all_results if show_all else sliced_results

        if show_all:
            console.log(f"{OK} {search['message']}")
        else:
            console.log(f"{INFO} Displaying {len(sliced_results)} of {len(all_results)} results.")

        with console.pager(styles=True):
            for index, result in enumerate(results, start=1):
                title = result["title"]
                about = result["about"]
                url = result["url"]
                last_seen = result["last_seen_rel"]

                # ----------------------------------------------------------------------- #
                content_items = [
                    # f"[bold][#c7ff70]{title}[/][/bold]",
                    # Rule(style="#444444"),
                    about,
                    f"[blue][link=http://{url}]{url}[/link][/blue]",
                    Rule(style="#444444"),
                    f"[italic]last seen[/italic], {last_seen}"
                ]
                console.print(
                    Panel(
                        Group(*content_items),
                        highlight=True,
                        border_style="dim #c7ff70",
                        title_align="left",
                        title=f"[italic]{title}[/italic]",
                    )
                )
                # ----------------------------------------------------------------------- #
    else:
        console.log(f"{WARN} {search['message']}")

def export_results(results: t.Iterable[dict], path: str) -> Path:
    """
    Exports search results to a csv file.

    :param results: A list of SimpleNamespace objects, each representing a search result.
    :param path: A path name/filename to which the results will be exported.
    :return: The pathname to the exported results file.
    """

    results_list = list(results)

    if not all(isinstance(item, dict) for item in results_list):
        raise TypeError(
            "export_results expects an iterable of dict objects (e.g., result of Ahmia.search())"
        )

    dict_rows = [item for item in results_list]

    if not dict_rows:
        raise ValueError("No results to export")

    outfile: Path = Path().home() / "pyahmia" / f"{path}-{time.time():.0f}.csv"
    outfile.parent.mkdir(parents=True, exist_ok=True)

    with outfile.open(mode="w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=dict_rows[0].keys())
        writer.writeheader()
        writer.writerows(dict_rows)

    return outfile

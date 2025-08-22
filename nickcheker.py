import asyncio
import httpx
import json
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
import pyfiglet

headers = {"User-Agent": "Mozilla/5.0"}
console = Console()

# Load sites from JSON
def load_sites(filename: str) -> dict:
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)

async def check_site(client: httpx.AsyncClient, site: str, data: dict, username: str, strict_mode: bool) -> tuple[str, str, str]:
    profile_url = data["url"].format(username)
    console.print(f"[cyan][+] Checking {site}...[/cyan]")  # live progress

    try:
        resp = await client.get(profile_url, headers=headers, timeout=5)

        # ---------- STRICT MODE ----------
        if strict_mode:
            if resp.status_code == 200:
                text = resp.text.lower()

                # 1. Check "not found" phrases
                if any(phrase.lower() in text for phrase in data.get("not_found", [])):
                    return site, "Not Found", "-"

                # 2. Check redirects
                if any(blocked in str(resp.url).lower() for blocked in data.get("redirects", [])):
                    return site, "Not Found", "-"

                # 3. Check content length
                min_len = data.get("min_length", 0)
                max_len = data.get("max_length", 0)
                if (min_len and len(text) < min_len) or (max_len and len(text) > max_len):
                    return site, "Not Found", "-"

                return site, "Found", profile_url

            elif resp.status_code == 404:
                return site, "Not Found", "-"
            else:
                return site, f"Status {resp.status_code}", "-"

        # --- FAST MODE ---
        else:
            if resp.status_code == 200:
                console.print(f"[green][✔] Found: {profile_url}[/green]")
                return site, "Found", profile_url
            elif resp.status_code == 404:
                console.print(f"[red][x] Not Found[/red]")
                return site, "Not Found", "-"
            else:
                console.print(f"[yellow][!] Status {resp.status_code}[/yellow]")
                return site, f"Status {resp.status_code}", "-"

    except Exception as e:
        console.print(f"[magenta][!] Error: {e}[/magenta]")
        return site, "Error", str(e)

async def check_username(username: str, sites: dict, strict_mode: bool):
    async with httpx.AsyncClient(follow_redirects=True) as client:
        tasks = [check_site(client, site, data, username, strict_mode) for site, data in sites.items()]
        results = await asyncio.gather(*tasks)
        return results

if __name__ == "__main__":
    # 🔥 Hacker-style banner
    banner = pyfiglet.figlet_format("NICKCHECKER")
    console.print(f"[bold cyan]{banner}[/bold cyan]")
    console.print(Panel.fit("🔥 OSINT Username Checker 🔍", style="bold green"))

    user = input("Enter username: ").strip()
    mode_input = input("Choose mode (fast/strict): ").strip().lower()
    strict_mode = True if mode_input == "strict" else False

    sites = load_sites("sites.json")
    results = asyncio.run(check_username(user, sites, strict_mode))

    # Pretty table output
    mode = "STRICT" if strict_mode else "FAST"
    table = Table(title=f"Results for: [cyan]{user}[/cyan] (Mode: {mode})")

    table.add_column("Site", style="bold")
    table.add_column("Status")
    table.add_column("Profile URL")

    for site, status, url in results:
        if status == "Found":
            table.add_row(site, f"[green]{status}[/green]", url)
        elif status == "Not Found":
            table.add_row(site, f"[red]{status}[/red]", url)
        elif status.startswith("Status"):
            table.add_row(site, f"[yellow]{status}[/yellow]", url)
        else:
            table.add_row(site, f"[magenta]{status}[/magenta]", url)

    console.print("\n[bold green]=== Final Results ===[/bold green]\n")
    console.print(table)

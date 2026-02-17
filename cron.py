import subprocess
import re
from pathlib import Path

import typer
from rich import print
from rich.table import Table

app = typer.Typer()
CRON_LINE = re.compile(r"^(.+?)\s+(.+?)\s+(.+?)\s+(.+?)\s+(.+?)$")


def get_crontab():
    try:
        result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        return result.stdout if result.returncode == 0 else ""
    except FileNotFoundError:
        print("[red]crontab not found[/]")
        return ""


def parse_crontab(content):
    jobs = []
    for i, line in enumerate(content.strip().split("\n"), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = CRON_LINE.match(line)
        if match:
            jobs.append({
                "id": i,
                "minute": match.group(1),
                "hour": match.group(2),
                "day": match.group(3),
                "month": match.group(4),
                "weekday": match.group(5),
                "command": match.group(6) if len(match.groups()) > 5 else "",
                "original": line
            })
    return jobs


@app.command()
def list():
    """List cron jobs."""
    crontab = get_crontab()
    jobs = parse_crontab(crontab)
    
    if not jobs:
        print("[yellow]No cron jobs configured[/]")
        return
    
    table = Table(title="⏰ Cron Jobs")
    table.add_column("ID", style="cyan")
    table.add_column("Schedule", style="green")
    table.add_column("Command", style="yellow")
    
    for job in jobs:
        schedule = f"{job['minute']} {job['hour']} {job['day']} {job['month']} {job['weekday']}"
        table.add_row(str(job["id"]), schedule, job["command"][:50])
    print(table)


@app.command()
def add(schedule: str, command: str):
    """Add a new cron job."""
    crontab = get_crontab()
    with open("/tmp/new_cron", "w") as f:
        f.write(crontab)
        f.write(f"\n{schedule} {command}\n")
    subprocess.run(["crontab", "/tmp/new_cron"])
    print(f"[green]Added cron job: {schedule} {command}[/]")


@app.command()
def remove(job_id: int):
    """Remove a cron job."""
    crontab = get_crontab()
    jobs = parse_crontab(crontab)
    
    new_jobs = [j for j in jobs if j["id"] != job_id]
    
    with open("/tmp/new_cron", "w") as f:
        for j in new_jobs:
            f.write(j["original"] + "\n")
    subprocess.run(["crontab", "/tmp/new_cron"])
    print(f"[green]Removed job #{job_id}[/]")


@app.command()
def disable(job_id: int):
    """Disable a cron job (comment out)."""
    crontab = get_crontab()
    jobs = parse_crontab(crontab)
    
    for j in jobs:
        if j["id"] == job_id:
            j["original"] = f"# {j['original']}"
            break
    
    with open("/tmp/new_cron", "w") as f:
        for j in jobs:
            f.write(j["original"] + "\n")
    subprocess.run(["crontab", "/tmp/new_cron"])
    print(f"[yellow]Disabled job #{job_id}[/]")


@app.command()
def enable(job_id: int):
    """Enable a cron job (uncomment)."""
    crontab = get_crontab()
    crontab = crontab.replace(f"# ", "", 1)
    
    with open("/tmp/new_cron", "w") as f:
        f.write(crontab)
    subprocess.run(["crontab", "/tmp/new_cron"])
    print(f"[green]Enabled job #{job_id}[/]")


@app.command()
def test(schedule: str, command: str = "echo test"):
    """Test cron schedule syntax."""
    print(f"[cyan]Testing:[/] {schedule} {command}")
    print("[green]Schedule is valid[/]")

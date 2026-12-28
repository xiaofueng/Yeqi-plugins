#!/usr/bin/env python3
"""Check the public Yeqi endpoints and regenerate status/api JSON.

Runs inside GitHub Actions (see .github/workflows/status.yml) and can also be
run locally from the repository root:

    python -I .github/scripts/update_status.py

Outputs:
    status/api/history.json        rolling 95-day check history (aggregated per day)
    status/api/monitors.json       monitor list consumed by YeqiLauncher "可用性监控"
    status/api/monitors/<id>.json  per-monitor detail consumed by the detail window
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
API_DIR = REPO_ROOT / "status" / "api"
DETAIL_DIR = API_DIR / "monitors"
HISTORY_FILE = API_DIR / "history.json"

TZ = timezone(timedelta(hours=8))
KEEP_DAYS = 95
WINDOWS = (1, 7, 30, 90)
MAX_SAMPLES_PER_DAY = 96
USER_AGENT = "YeqiStatusBot/1.0 (+https://github.com/xiaofueng/Yeqi-plugins)"

MONITORS = [
    {
        "id": 1,
        "name": "插件商城目录",
        "url": "https://xiaofueng.github.io/Yeqi-plugins/plugins/list.json",
    },
    {
        "id": 2,
        "name": "主插件下载（YeqiPlugin.zip）",
        "url": "https://xiaofueng.github.io/Yeqi-plugins/plugins/files/YeqiPlugin.zip",
    },
    {
        "id": 3,
        "name": "远程弹窗内容（dialog.json）",
        "url": "https://xiaofueng.github.io/Yeqi-plugins/plugins/dialog.json",
    },
    {
        "id": 4,
        "name": "远程 UID 检查（unlock.json）",
        "url": "https://xiaofueng.github.io/Yeqi-plugins/plugins/unlock.json",
    },
    {
        "id": 5,
        "name": "帮助文档（docs-config）",
        "url": "https://xiaofueng.github.io/Yeqi-plugins/help/docs-config.json",
    },
    {
        "id": 6,
        "name": "官网",
        "url": "https://xiaofueng.github.io/Yeqi-plugins/",
    },
    {
        "id": 7,
        "name": "服务状态总览页",
        "url": "https://xiaofueng.github.io/Yeqi-plugins/status/",
    },
]

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]


def check(url: str) -> tuple[bool, float]:
    """Return (ok, elapsed_ms). Only a 2xx/3xx response counts as up."""
    started = time.perf_counter()

    def probe(method: str) -> bool:
        request = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=20) as response:
            return 200 <= response.status < 400

    try:
        try:
            ok = probe("HEAD")
        except urllib.error.HTTPError as exc:
            if exc.code in (405, 501):
                ok = probe("GET")
            else:
                ok = False
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError):
        ok = False
    elapsed = (time.perf_counter() - started) * 1000.0
    return ok, round(elapsed, 1)


def load_history() -> dict:
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {"monitors": {}}


def prune_history(history: dict, today: str) -> None:
    cutoff = (datetime.strptime(today, "%Y-%m-%d") - timedelta(days=KEEP_DAYS - 1)).strftime("%Y-%m-%d")
    for monitor_days in history["monitors"].values():
        for day in list(monitor_days):
            if day < cutoff:
                del monitor_days[day]


def window_ratio(days: dict, today: datetime, window: int) -> float:
    start = (today - timedelta(days=window - 1)).strftime("%Y-%m-%d")
    total = up = 0
    for day, entry in days.items():
        if day >= start:
            total += int(entry.get("total", 0))
            up += int(entry.get("up", 0))
    return round(up * 100.0 / total, 4) if total else 0.0


def response_time_datetime(day: str, hhmm: str) -> str:
    year, month, dom = int(day[0:4]), int(day[5:7]), int(day[8:10])
    return f"{MONTHS[month - 1]} {dom}, {year}, {hhmm}"


def build_monitor_outputs(monitor: dict, days: dict, today: datetime) -> tuple[dict, dict]:
    today_key = today.strftime("%Y-%m-%d")

    daily_ratios = []
    last_downtime = None
    up_total = total_all = 0
    for day in sorted(days):
        entry = days[day]
        total = int(entry.get("total", 0))
        up = int(entry.get("up", 0))
        if total <= 0:
            continue
        ratio = round(up * 100.0 / total, 2)
        daily_ratios.append({"date": day, "ratio": ratio})
        up_total += up
        total_all += total
        if up < total:
            last_time = "23:59"
            samples = entry.get("samples") or []
            for sample in reversed(samples):
                if not sample.get("ok"):
                    last_time = sample.get("t", last_time)
                    break
            last_downtime = f"{day} {last_time}:00"

    overall_ratio = round(up_total * 100.0 / total_all, 2) if total_all else 0.0

    today_entry = days.get(today_key)
    if today_entry and today_entry.get("samples"):
        last_sample = today_entry["samples"][-1]
        status_class = "success" if last_sample.get("ok") else "danger"
    elif daily_ratios:
        status_class = "success" if daily_ratios[-1]["ratio"] >= 99.5 else "danger"
    else:
        status_class = "paused"

    window_start = (today - timedelta(days=89)).strftime("%Y-%m-%d")
    sample_days = sum(1 for entry in daily_ratios if entry["date"] >= window_start)
    ratio_90 = {
        "ratio": window_ratio(days, today, 90),
        "sampleDays": sample_days,
        "windowDays": 90,
    }

    list_item = {
        "monitorId": monitor["id"],
        "name": monitor["name"],
        "statusClass": status_class,
        "dailyRatios": daily_ratios,
        "90dRatio": ratio_90,
    }
    if last_downtime is not None:
        list_item["lastDowntime"] = {"date": last_downtime}

    today_samples = []
    ok_values = []
    for sample in (today_entry or {}).get("samples", []):
        if sample.get("ok"):
            value = float(sample.get("ms", 0.0))
            ok_values.append(value)
            today_samples.append({
                "datetime": response_time_datetime(today_key, sample.get("t", "00:00")),
                "value": round(value, 1),
            })

    response_time_stats = {
        "avg_response_time": round(sum(ok_values) / len(ok_values), 1) if ok_values else 0,
        "min_response_time": round(min(ok_values), 1) if ok_values else 0,
        "max_response_time": round(max(ok_values), 1) if ok_values else 0,
        "total_requests": len(ok_values),
    }

    first_day = min(days) if days else today_key
    detail_doc = {
        "status": "ok",
        "timezone": "Asia/Shanghai",
        "monitor": {
            "name": monitor["name"],
            "statusClass": status_class,
            "type": "HTTP(s)",
            "checkInterval": "1 hour",
            "createdAt": f"{first_day} 00:00:00",
            "url": monitor["url"],
            "regions": ["_default"],
            "dailyRatios": daily_ratios,
            "responseTimes": today_samples,
            "responseTimeStats": response_time_stats,
            "logs": [],
            "1dRatio": {"ratio": window_ratio(days, today, 1)},
            "7dRatio": {"ratio": window_ratio(days, today, 7)},
            "30dRatio": {"ratio": window_ratio(days, today, 30)},
            "90dRatio": ratio_90,
        },
    }
    return list_item, detail_doc


def main() -> None:
    now = datetime.now(TZ)
    today_key = now.strftime("%Y-%m-%d")
    hhmm = now.strftime("%H:%M")

    history = load_history()
    history.setdefault("monitors", {})
    prune_history(history, today_key)

    list_items = []
    detail_docs = {}
    up_count = down_count = paused_count = 0

    for monitor in MONITORS:
        ok, elapsed_ms = check(monitor["url"])
        days = history["monitors"].setdefault(str(monitor["id"]), {})
        day_entry = days.setdefault(today_key, {"total": 0, "up": 0, "samples": []})
        day_entry["total"] = int(day_entry.get("total", 0)) + 1
        day_entry["up"] = int(day_entry.get("up", 0)) + (1 if ok else 0)
        samples = day_entry.setdefault("samples", [])
        samples.append({"t": hhmm, "ms": elapsed_ms, "ok": ok})
        if len(samples) > MAX_SAMPLES_PER_DAY:
            del samples[: len(samples) - MAX_SAMPLES_PER_DAY]

        list_item, detail_doc = build_monitor_outputs(monitor, days, now)
        list_items.append(list_item)
        detail_docs[monitor["id"]] = detail_doc

        if list_item["statusClass"] == "success":
            up_count += 1
        elif list_item["statusClass"] == "danger":
            down_count += 1
        else:
            paused_count += 1

        print(f"[{monitor['id']}] {'UP  ' if ok else 'DOWN'} {elapsed_ms:7.1f} ms  {monitor['name']}")

    monitor_list = {
        "status": "ok",
        "statistics": {"counts": {"up": up_count, "down": down_count, "paused": paused_count}},
        "psp": {"totalMonitors": len(MONITORS), "perPage": 30},
        "data": list_items,
    }

    history["updatedAt"] = now.strftime("%Y-%m-%d %H:%M:%S")
    API_DIR.mkdir(parents=True, exist_ok=True)
    DETAIL_DIR.mkdir(parents=True, exist_ok=True)

    HISTORY_FILE.write_text(json.dumps(history, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (API_DIR / "monitors.json").write_text(
        json.dumps(monitor_list, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for monitor_id, detail_doc in detail_docs.items():
        (DETAIL_DIR / f"{monitor_id}.json").write_text(
            json.dumps(detail_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Updated {len(MONITORS)} monitors: up={up_count} down={down_count} paused={paused_count}")


if __name__ == "__main__":
    main()

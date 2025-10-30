import argparse
import hashlib
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

import requests
from bs4 import BeautifulSoup

from .config import AppConfig
from .telegram_notifier import TelegramNotifier

STATE_DIR = Path(".state")
STATE_DIR.mkdir(exist_ok=True)

def fetch_content(url: str, selector: Optional[str]) -> str:
    resp = requests.get(url, timeout=20, headers={"User-Agent": "site-change-watcher/1.0"})
    resp.raise_for_status()
    html = resp.text
    if selector:
        soup = BeautifulSoup(html, "html.parser")
        node = soup.select_one(selector)
        return node.decode() if node else ""
    return html

def content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="ignore")).hexdigest()

def state_path(url: str, selector: Optional[str]) -> Path:
    key = url + (f"|{selector}" if selector else "")
    h = hashlib.md5(key.encode("utf-8")).hexdigest()
    return STATE_DIR / f"{h}.txt"

def read_prev_hash(path: Path) -> Optional[str]:
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return None

def write_hash(path: Path, value: str) -> None:
    path.write_text(value, encoding="utf-8")

def check_once(url: str, selector: Optional[str], notifier: TelegramNotifier, show_html: bool=False) -> bool:
    text = fetch_content(url, selector)
    if show_html:
        print("=== EXTRACTED HTML START ===")
        print(text[:2000] if len(text) > 2000 else text)
        print("=== EXTRACTED HTML END ===\n")

    curr = content_hash(text)
    spath = state_path(url, selector)
    prev = read_prev_hash(spath)

    changed = prev is not None and prev != curr
    if prev is None:
        print("[init] Нет предыдущего состояния, создаю слепок...")
    elif changed:
        print("[changed] Обнаружены изменения. Сохраняю новое состояние.")
    else:
        print("[no change] Изменений не обнаружено.")

    write_hash(spath, curr)

    if changed and notifier.enabled():
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sel_info = f" selector='{selector}'" if selector else ""
        notifier.send(f"🔔 Изменения на странице:\n{url}{sel_info}\nв {ts}")
    return changed

def main():
    parser = argparse.ArgumentParser(description="Site Change Watcher")
    parser.add_argument("--url", required=True, help="URL страницы")
    parser.add_argument("--selector", default=None, help="CSS‑селектор (опционально)")
    parser.add_argument("--watch", action="store_true", help="Режим мониторинга")
    parser.add_argument("--interval", type=int, default=60, help="Интервал проверки, сек")
    parser.add_argument("--show-html", action="store_true", help="Показать извлечённый HTML")
    args = parser.parse_args()

    cfg = AppConfig(interval=args.interval)
    notifier = TelegramNotifier(cfg.telegram.bot_token, cfg.telegram.chat_id)

    if not args.watch:
        check_once(args.url, args.selector, notifier, show_html=args.show_html)
        return

    # watch-loop
    try:
        while True:
            try:
                changed = check_once(args.url, args.selector, notifier, show_html=args.show_html)
            except Exception as e:
                print(f"[warn] {e}")
            time.sleep(max(5, args.interval))
    except KeyboardInterrupt:
        print("\nBye!")

if __name__ == "__main__":
    main()

import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

@dataclass
class TelegramConfig:
    bot_token: Optional[str]
    chat_id: Optional[str]

@dataclass
class AppConfig:
    interval: int = 60
    telegram: TelegramConfig = TelegramConfig(
        bot_token=os.getenv("TELEGRAM_BOT_TOKEN"),
        chat_id=os.getenv("TELEGRAM_CHAT_ID"),
    )

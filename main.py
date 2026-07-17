"""Daily WeChat message sender.

Fetches weather for two cities, computes a couple of relationship countdowns,
and pushes a template message to one or more WeChat users through the official
account platform (works with the test/sandbox account too).

All secrets are read from environment variables:
    APP_ID              WeChat official account AppID
    APP_SECRET          WeChat official account AppSecret
    OPENWEATHER_API_KEY OpenWeatherMap API key
    USER_IDS            Comma-separated list of recipient openIDs
    TEMPLATE_ID         WeChat template message ID
"""

import os
import sys
from datetime import date, datetime

import requests

import config

WEEKDAYS_ZH = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]

TOKEN_URL = "https://api.weixin.qq.com/cgi-bin/token"
WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
SEND_URL = "https://api.weixin.qq.com/cgi-bin/message/template/send"

REQUEST_TIMEOUT = 15


def require_env(name):
    """Return the environment variable or exit with a clear error."""
    value = os.environ.get(name)
    if not value:
        sys.exit(f"Missing required environment variable: {name}")
    return value


def get_access_token(app_id, app_secret):
    """Fetch a WeChat access_token."""
    params = {
        "grant_type": "client_credential",
        "appid": app_id,
        "secret": app_secret,
    }
    resp = requests.get(TOKEN_URL, params=params, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    data = resp.json()
    token = data.get("access_token")
    if not token:
        raise RuntimeError(f"Failed to get access_token: {data}")
    return token


def get_weather(city, api_key):
    """Return a short Chinese weather string like '西雅图：22°C，晴'."""
    params = {
        "q": city,
        "appid": api_key,
        "units": "metric",
        "lang": "zh_cn",
    }
    resp = requests.get(WEATHER_URL, params=params, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    data = resp.json()

    temp = round(data["main"]["temp"])
    description = data["weather"][0]["description"]
    city_zh = config.CITY_NAMES_ZH.get(city, city)
    return f"{city_zh}：{temp}°C，{description}"


def days_between(start, end):
    """Whole days from start date to end date (can be negative)."""
    return (end - start).days


def build_message_data(token_data):
    """Assemble the WeChat template 'data' payload from computed values."""
    colors = config.COLORS
    return {
        "date": {"value": token_data["date"], "color": colors["title"]},
        "my_weather": {"value": token_data["my_weather"], "color": colors["weather"]},
        "partner_weather": {
            "value": token_data["partner_weather"],
            "color": colors["weather"],
        },
        "countdown": {"value": token_data["countdown"], "color": colors["countdown"]},
        "together": {"value": token_data["together"], "color": colors["love"]},
        "daily_quote": {"value": config.DAILY_QUOTE, "color": "#51cf66"},
    }


def send_template_message(access_token, user_id, template_id, data):
    """Send a single template message to one user."""
    payload = {
        "touser": user_id,
        "template_id": template_id,
        "data": data,
    }
    resp = requests.post(
        SEND_URL,
        params={"access_token": access_token},
        json=payload,
        timeout=REQUEST_TIMEOUT,
    )
    resp.raise_for_status()
    result = resp.json()
    if result.get("errcode") not in (0, None):
        print(f"WeChat send error for {user_id}: {result}")
    else:
        print(f"Sent message to {user_id}")
    return result


def main():
    app_id = require_env("APP_ID")
    app_secret = require_env("APP_SECRET")
    openweather_api_key = require_env("OPENWEATHER_API_KEY")
    template_id = require_env("TEMPLATE_ID")
    user_ids = [uid.strip() for uid in require_env("USER_IDS").split(",") if uid.strip()]

    if not user_ids:
        sys.exit("USER_IDS is set but contains no valid user IDs")

    today = date.today()

    # Date string, e.g. "2026-07-17 星期五"
    date_str = f"{today.isoformat()} {WEEKDAYS_ZH[today.weekday()]}"

    # Weather
    my_weather = get_weather(config.MY_CITY, openweather_api_key)
    partner_weather = get_weather(config.PARTNER_CITY, openweather_api_key)

    # Countdown to next meetup
    next_meetup = datetime.strptime(config.NEXT_MEETUP, "%Y-%m-%d").date()
    days_to_meetup = days_between(today, next_meetup)
    if days_to_meetup > 0:
        countdown = f"距离下次见面还有 {days_to_meetup} 天 💕"
    elif days_to_meetup == 0:
        countdown = "今天就是见面的日子啦 🎉"
    else:
        countdown = f"上次见面已经过去 {abs(days_to_meetup)} 天啦"

    # Days together since anniversary
    anniversary = datetime.strptime(config.ANNIVERSARY, "%Y-%m-%d").date()
    days_together = days_between(anniversary, today)
    together = f"我们已经在一起 {days_together} 天啦"

    token_data = {
        "date": date_str,
        "my_weather": my_weather,
        "partner_weather": partner_weather,
        "countdown": countdown,
        "together": together,
    }

    access_token = get_access_token(app_id, app_secret)
    data = build_message_data(token_data)

    for user_id in user_ids:
        send_template_message(access_token, user_id, template_id, data)


if __name__ == "__main__":
    main()

# WeChat Daily Message 💕

A small script that sends a daily WeChat template message with:

- Weather for two cities (yours and your partner's)
- Countdown to the next meetup
- How many days you've been together
- A little daily quote

It runs automatically every day via GitHub Actions, or you can trigger it manually.

## How it works

1. Gets a WeChat `access_token` from the official account API.
2. Fetches weather for both cities from OpenWeatherMap.
3. Calculates the meetup countdown and days-together.
4. Sends a template message to each recipient.

## Setup

### 1. WeChat official account

Use a real official account or the [test/sandbox account](https://mp.weixin.qq.com/debug/cgi-bin/sandboxinfo).
You'll need:

- `APP_ID` and `APP_SECRET`
- A template message with fields: `date`, `my_weather`, `partner_weather`,
  `countdown`, `together`, `daily_quote` — note its `TEMPLATE_ID`
- The `openID`(s) of each recipient (users must have followed the account)

### 2. OpenWeatherMap

Sign up at [openweathermap.org](https://openweathermap.org/api) and get an
`OPENWEATHER_API_KEY` (the free tier is enough).

### 3. Configure

Edit `config.py`:

- `MY_CITY` / `PARTNER_CITY` — cities for weather (add Chinese display names to `CITY_NAMES_ZH`)
- `ANNIVERSARY` — the date you got together (`YYYY-MM-DD`)
- `NEXT_MEETUP` — your next meetup date (`YYYY-MM-DD`)
- `COLORS` / `DAILY_QUOTE` — cosmetics

### 4. Secrets

All secrets are read from environment variables — nothing is hardcoded.

| Variable | Description |
|----------|-------------|
| `APP_ID` | WeChat official account AppID |
| `APP_SECRET` | WeChat official account AppSecret |
| `OPENWEATHER_API_KEY` | OpenWeatherMap API key |
| `USER_IDS` | Comma-separated recipient openIDs |
| `TEMPLATE_ID` | WeChat template message ID |

## Run locally

```bash
pip install -r requirements.txt

# set env vars (example, macOS/Linux)
export APP_ID=...
export APP_SECRET=...
export OPENWEATHER_API_KEY=...
export USER_IDS=openid1,openid2
export TEMPLATE_ID=...

python main.py
```

On Windows PowerShell use `$env:APP_ID = "..."` instead of `export`.

## Run on GitHub Actions

1. Push this repo to GitHub.
2. Go to **Settings → Secrets and variables → Actions** and add the five secrets
   from the table above.
3. The workflow runs daily at UTC 00:00 (Beijing 08:00). You can also trigger it
   manually from the **Actions** tab (`workflow_dispatch`).

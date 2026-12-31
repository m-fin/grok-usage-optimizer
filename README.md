# Grok Usage Optimizer

This is a simple helper for people who use **Grok** (chat), **Grok Bot** (your personal bots, routines, and scheduled jobs), and **Grok Build** (cloud coding agents).

It helps you:

1. See **where your weekly usage goes**
2. Find **ways to use less**
3. Find **legitimate ways to get more usage**, such as official referral programs, plan options, and prepaid credits

It is unofficial. It never asks for your password. It does not log into Grok for you.

Plans, prices, rewards, and limits change. This project does **not** invent promo codes or promise a reward amount. Always check the live pages:

- [https://grok.com](https://grok.com)
- [https://docs.grok.com/llms.txt](https://docs.grok.com/llms.txt)
- [https://grok.com/pricing](https://grok.com/pricing)
- [https://grok.com/dashboard](https://grok.com/dashboard)

## What you need

- A computer with **Python 3.10 or newer** (most Mac, Windows, and Linux machines already have it, or can install it from [python.org](https://www.python.org/downloads/))
- Optional: a web browser, if you prefer clicking instead of typing commands

No paid add-ons. No account signup for this tool.

## Quick start (the easy web page)

1. Download or clone this project.
2. Open a terminal in the project folder.
3. Run:

```bash
python3 -m grok_usage_optimizer web
```

4. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

You will see four tabs:

- **Track usage** — paste your weekly report
- **Optimize routines** — enter cron schedules and get cheaper ideas
- **Find more usage** — official checklist
- **Grok Build tips** — how to spend less on cloud agents

## Quick start (the command line)

From the project folder:

```bash
python3 -m grok_usage_optimizer --help
```

### 1. Paste a usage report

Copy what Grok Bot shows you, for example:

```text
Weekly usage: 72%
Resets: Monday 9:00 AM
Grok Bot: 85%
Starship tracker: 2%, about 56 runs a week
```

Then run:

```bash
python3 -m grok_usage_optimizer usage
```

Paste the report, then press **Ctrl-D** (Mac/Linux) or **Ctrl-Z then Enter** (Windows).

The helper ranks the biggest shares so you can see the top consumer first.

A sample file is in `samples/usage-report.txt`:

```bash
python3 -m grok_usage_optimizer usage --file samples/usage-report.txt
```

### 2. Count how often a routine runs

```bash
python3 -m grok_usage_optimizer cron "*/15 * * * *"
python3 -m grok_usage_optimizer cron "0 8 * * 1-5"
```

The five parts mean: minute, hour, day of month, month, day of week.

### 3. Get cheaper routine ideas

```bash
python3 -m grok_usage_optimizer optimize --file samples/routines.json
```

It may suggest:

- run less often
- waking hours only
- weekdays only
- switch polling to an event trigger
- merge duplicate routines

Each idea includes the trade-off, such as “updates arrive later.”

### 4. Read the official “find more usage” checklist

```bash
python3 -m grok_usage_optimizer find-more
python3 -m grok_usage_optimizer tips
```

## What “find more usage” means here

Only above-board options:

- Check your live weekly pool and reset time
- Prefer first-party models when you want work to draw from included usage
- Compare plans on the official pricing page
- Use the official referral or invite program **if you are eligible**, after reading the current terms
- Buy prepaid credits or enable extra usage if you choose to pay
- Look in your billing page for official credit grants, resets, or promotions
- Use a data-sharing setting only if your official account page offers one
- Pause expensive routines before you upgrade

This project will not help with extra accounts, fake referrals, shared logins, or unofficial codes.

## Longer guides

- [Find more usage](docs/find-more-usage.md)
- [Grok Build tips](docs/grok-build-tips.md)

## For developers

```bash
python3 -m unittest discover -s tests -v
node --test tests/web.test.mjs
```

GitHub Actions runs the same checks on every push and pull request.

## License

MIT. See [LICENSE](LICENSE).

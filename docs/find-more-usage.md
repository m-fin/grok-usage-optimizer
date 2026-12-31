# Find more usage the official way

This note is for humans. The CLI command `python3 -m grok_usage_optimizer find-more` prints the same ideas.

**Check live sources.** Rewards, regions, plan names, and credit rules change. Read:

- [Docs index](https://docs.grok.com/llms.txt)
- [grok.com](https://grok.com)
- [Pricing](https://grok.com/pricing)
- [Usage limits](https://docs.grok.com/x-subscription/usage-limits)
- [Referral program](https://docs.grok.com/x-subscription/referral-program)
- [Prepaid balance](https://docs.grok.com/x-subscription/prepaid-balance)

## 1. See what you already have

On The X Subscription, a paid seat has a weekly pool for eligible first-party usage. That pool is shared across supported Grok and Grok Build surfaces, and Grok Bot draws from the same pool on plans that include it.

Open Usage at [grok.com/dashboard](https://grok.com/dashboard). Write down:

- weekly percent used
- reset time
- which bots or routines take the biggest share

Unused included usage does not roll over.

## 2. Make the included pool last longer

Official Grok Bot docs say each routine run spends usage. Before you pay for more:

- pause routines you do not need
- run jobs less often
- keep schedules in waking hours and on weekdays when that is enough
- switch a polling watch to an event trigger when the product supports it
- keep Slack, mail, and GitHub triggers narrow

In Grok and Grok Build, smaller asks, fewer pages read, and batched questions usually spend less than a vague “look at everything” request.

First-party models draw from included usage. Third-party models in Grok Build use prepaid credit from the first request. Details: [Usage and limits](https://docs.grok.com/build/agents-window/help/models-and-usage/usage-limits).

## 3. Compare plans

Higher paid tiers include a larger weekly pool. Some plans include Grok Bot and Cloud Agents; some do not. Compare on [grok.com/pricing](https://grok.com/pricing) and the current plan docs. Do not rely on an old screenshot.

## 4. Official referral or invite programs

Grok Bot documents a Refer friends program. Who can take part, what a friend receives, and what the referrer earns are defined only by the official terms. Those terms can change, pause, or end.

Where the docs currently say to look for a link:

- Grok Bot on mobile: Invite
- Grok Bot on desktop: the gift icon
- On the web: [grok.com/dashboard/referrals](https://grok.com/dashboard/referrals)

Read the live page before you invite anyone: [Refer friends to Grok Bot](https://docs.grok.com/x-subscription/referral-program).

## 5. Prepaid credits and extra usage

When the weekly pool is used up, The X Subscription can continue from prepaid top-up credit. Auto Top-up stays off until you turn it on. A monthly additional usage limit is a separate cap.

On some older plans, extra usage is called on-demand usage.

Manage this on the billing page linked from [grok.com/dashboard](https://grok.com/dashboard). See [Prepaid balance](https://docs.grok.com/x-subscription/prepaid-balance) and [Extra usage](https://docs.grok.com/x-subscription/extra-usage).

## 6. Credit grants, resets, and promotions

Billing can show **Credit grants** from promotions. Grok Bot can list **usage limit resets** you already have. If a promotion is real, it appears in your account or on an official page. This project does not list promo codes.

## 7. Data-sharing options

Use a data-sharing or training setting only if your official account privacy page offers it. This project does not document a program that trades personal data for extra Grok usage. Treat outside offers as unofficial.

## What this project will not do

- multi-accounting
- fake or self-referrals
- shared or sold accounts
- scraping private dashboards
- unofficial “credit generators”

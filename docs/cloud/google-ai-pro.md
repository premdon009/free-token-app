# Google AI Pro for development

What a Google AI Pro subscription (for example the Jio bundle) adds to this setup, and what it
can't do. Checked 2026-12-10. Plan details: [subscriptions](../paid/subscriptions.md).

## The rule

The subscription login works **only in Google's own tools**. Antigravity's and the old Gemini
CLI's terms forbid using it from third-party tools, so it can't go behind the router or be lent to
opencode, Freehand or Orca's other agents ([ADR 0006](../adr/0006-subscription-logins.md)).
The router's Gemini lanes use a separate free **API key** from AI Studio, which is unrelated to the
subscription.

## What you get

| Benefit | Use it for | How |
|---|---|---|
| **Antigravity** (desktop and `agy` CLI) with higher quotas | A second, separate coding agent on its own quota | Sign in with the subscribed Google account |
| **$10 a month of Google Cloud and GenAI credit** | The benchmark VM ([cloud hosts](index.md)) | See below |
| **200 Colab compute units** | Trying a model on a GPU notebook | Colab, signed in with the same account |
| Antigravity **Remote Agents** (gradual rollout, personal accounts) | Agent runs in Google's cloud on a GitHub repo | Only for public or non-sensitive repos |

Antigravity quotas refresh every five hours until a weekly limit that Google doesn't publish, and
forum reports describe multi-day lockouts once it's reached
([Antigravity plans](https://antigravity.google/docs/plans)). Don't plan a week's work on it.

## Claim the Cloud credit

From [Google Developer Program benefits](https://developers.google.com/profile/help/benefits):

1. Create a Google Cloud billing account (a card check is needed) on the same Google account.
2. Open [My benefits](https://developers.google.com/program/my-benefits), find the AI Pro credit
   and pick the billing account. Tick "Always use this billing account" so later months apply by
   themselves.
3. If you're given a promo code instead, redeem it at
   [Cloud billing › Redeem](https://console.cloud.google.com/billing/redeem).

The credit arrives each month on the anniversary of your first claim. Set a **budget alert** on the
billing account: anything past the credit is charged to your card.

## Antigravity on the cloud VM

```bash
curl -fsSL https://antigravity.google/cli/install.sh | bash   # installs agy
agy                                                            # prints a sign-in URL
```

Over SSH, open the URL in your local browser and paste the code back. `agy -p "task"` runs one
prompt. It reads `AGENTS.md` and `GEMINI.md` from the repo (this repo's `GEMINI.md` is a link to
`AGENTS.md`), and its own rules under `.agents/rules/`
([rules docs](https://antigravity.google/docs/rules.md)).

Antigravity can also use a personal Gemini API key instead of the subscription (v2.39.0,
2026-12-08). It speaks the Gemini API only, so it can't use the router's OpenAI-style lanes.

**Privacy:** Antigravity's [terms](https://antigravity.google/terms) let Google use your
interactions to improve its products, with a setting to change that. Treat it like a provider that
trains on prompts: public code only, never anything for `free/private`.

## Things that have ended or will end

| What | When |
|---|---|
| Gemini CLI, replaced by Antigravity CLI | 2026-06-18 |
| Jules | shuts down 2026-12-31 |
| Firebase Studio | closes 2027-03-22 |

## When the subscription ends

A Jio bundle gives 18 months of Pro. Check the exact end date in Google One (Subscriptions) and
put a reminder a month before it. Before then:

- move benchmark runs to the free hosts or pay for the GCP VM directly;
- delete or stop any Cloud VM so the card isn't charged once the credit stops;
- Antigravity falls back to the free tier (see [coding tools](../paid/harnesses.md)); the router
  and the free API-key lanes are unaffected.

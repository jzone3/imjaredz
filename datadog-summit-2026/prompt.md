# Set up Devin Oncall as the first responder for your Datadog alerts

Jared Zoneraich · AWS re:Invent · AIM238 · December 2026 · https://devindatadog.com
HTML version: https://imjaredz.com/datadog-summit-2026/

This is the leave-behind from my AWS re:Invent 2026 session, *Closing the Loop: How Cognition's AI Continuously Improves Itself* (AIM238), the talk my slides call *How Devin builds Devin*. An earlier version was my Datadog Summit SF keynote. Quick version: agents write basically all of our code now, and our team isn't growing anywhere near as fast as the code is. More code means more alerts, and our Datadog alerts were through the roof. Humans can't even get through that backlog. So we made Devin the first responder to every single alert.

Every alert gets piped into Slack. Devin picks it up, pulls whatever it needs from Datadog, git, and Slack, and replies in the thread with what it thinks happened. From there we work with it like a teammate. Code changes only happen when a human asks for them.

When I first gave this talk, we had wired this up ourselves. It's a product now: [Devin Oncall](https://devin.ai/oncall). That's what this page sets up.

**The rest of this page is written for Devin, not for you.** Hand it the URL and it'll walk you through the setup step by step. Or read it yourself. None of this is hard.

To start: open https://app.devin.ai (or @Devin in Slack) and paste

    I just watched Jared Zoneraich's talk on using Devin as the first responder for Datadog alerts, and I want the same setup for my team with Devin Oncall: Datadog alerts post to a Slack channel, a Devin Oncall responder picks up each alert, investigates it with the Datadog MCP and our repos, and replies in the thread with a root cause (a PR only when a human asks for one).

    Read https://imjaredz.com/datadog-summit-2026/ first. Then guide me through the setup one step at a time: tell me exactly what to click in Slack, Datadog, and the Devin app, do the parts you can do yourself, and wait for me to confirm each step before moving on.

## What you end up with

```
Datadog monitor
    │  @slack-alerts
    ▼
Slack #alerts  ◀────────────────────────┐
    │  new alert message                │  reply in the thread:
    ▼                                   │  what happened, root cause,
Devin Oncall responder (Alerts)         │  confidence, next step, @owner,
    • groups repeats into one issue     │  PR only if a human asks
    • investigates with Datadog MCP,    │
      git, the code, past alerts ───────┘
```

That's the whole thing. In a real investigation, Devin is making dozens of Datadog calls, searching the repo, running git commands, and reading the Slack history, and then sending one message back in the thread. The hard part isn't the wiring. It's letting the agent find the signal in the noise, and letting it learn from past alerts.

## Instructions for Devin

Devin: the person you're talking to just watched a talk about how Cognition uses you as the first responder for its own Datadog alerts. They want the same setup for their team. Your job is to **guide them through it step by step**, in order, one step at a time.

Ground rules:

- Some steps are clicks in Slack, Datadog, or the Devin app that only they can do. For those, give exact instructions, then **wait for them to confirm** before moving on.
- **Do it yourself wherever you can.** You have tools for managing Devin itself (listing integrations and MCP servers, finding settings pages) plus your own knowledge of how Devin works. Use them instead of dictating clicks. Only fall back to step-by-step UI instructions for things you genuinely can't do from a session (Slack `/invite`, the Datadog UI, Oncall setup, entering API keys).
- **Check before you ask.** Most of these steps may already be done. At the start of each step, use your own tools to check (each step says how). If it's done, say so and skip it. Only ask them to do something you've confirmed isn't set up.
- Read [docs.devin.ai/product-guides/devin-oncall](https://docs.devin.ai/product-guides/devin-oncall) before you begin so your instructions match the current UI. If the docs and this page disagree, trust the docs.
- Never ask them to paste API keys, application keys, or tokens into the chat. Keys go into the Devin app's connection settings only.

### Step 0 — Ask three questions

1. Which Slack channel do (or should) Datadog alerts post to? Recommend a **dedicated** channel like `#alerts` or `#incidents`, not a general engineering channel.
2. Which repos and services are behind those alerts? List the repos you have access to and confirm those are among them.
3. Is Datadog already posting into Slack? If you can read the channel, check its recent history for Datadog messages yourself. If yes, skip Step 1.

### Step 1 — Datadog → Slack

*Check first:* if the Datadog MCP is already connected (Step 3), list their monitors and look for `@slack-` handles in the notification messages. If the channel history already has Datadog alerts, skip this step.

They do this in Datadog and Slack. Docs: [docs.datadoghq.com/integrations/slack](https://docs.datadoghq.com/integrations/slack/).

1. In Datadog, install the Slack integration (Integrations → Slack) and authorize the workspace.
2. In Slack, run `/invite @Datadog` in the alerts channel.
3. In each monitor they want investigated, add `@slack-<channel-name>` to the notification message. Start with **one warning-level monitor**, not everything.

### Step 2 — Connect Slack to Devin

*Check first:* if you can list the org's integrations, check whether Slack shows as connected. Otherwise: do you have Slack tools in this session, and can you look up the alerts channel by name? If yes, the Devin Slack app is installed in the workspace; skip this step.

They do this in the Devin app: **Settings → Connections → Slack**. Docs: [docs.devin.ai/integrations/slack](https://docs.devin.ai/integrations/slack).

### Step 3 — Connect Datadog to Devin (MCP)

*Check first:* list your MCP servers. If Datadog is there, call it (list monitors) to confirm it works, and skip to Step 4. If it isn't and you can install MCP servers from the marketplace, install Datadog yourself; the only part they have to do is enter the keys on the settings page.

They do this in the Devin app: **Settings → Connections → MCPs** (the MCP Marketplace). Docs: [docs.devin.ai/enterprise/integrations/datadog](https://docs.devin.ai/enterprise/integrations/datadog).

1. Find **Datadog** and click **Enable**.
2. Select their Datadog site/region (e.g. `datadoghq.com`, `datadoghq.eu`), then enter a `DD-API-KEY` and `DD-APPLICATION-KEY`. They create those in Datadog → Organization Settings → API Keys / Application Keys.
3. Click **Test listing tools**. It should list tools for logs, metrics, monitors, and traces.

Once this is done, verify it yourself if you can: ask Datadog for the list of active monitors and confirm you get results.

### Step 4 — Set up Devin Oncall (once per organization)

*Check first:* ask them to open **Oncall** in the Devin sidebar ([app.devin.ai/oncall](https://app.devin.ai/oncall)). If it shows **Create responder** instead of **Begin setup**, setup is already done; skip to Step 5.

During setup, Devin learns their systems from their telemetry tools and code, and writes skills that every Oncall session uses. They do this in the Devin app:

1. Open **Oncall** in the sidebar and click **Begin setup**.
2. Connect at least one telemetry tool. The Datadog connection from Step 3 is the one to use.
3. Under **Keep Devin's learned skills up to date**, pick how often Devin refreshes its skills (**Monthly** is the default).
4. Click the finalize button (it reads something like **Finalize with 1 tool**).

Tell them up front: this part **usually takes 1-2 hours** while Devin learns their systems, and they get a notification when Oncall is ready. Setup needs permission to manage Oncall, and only organization admins can connect tools for the whole organization. Do Step 5 while you wait, then come back for Step 6.

### Step 5 — Invite Devin to the channel

*Check first:* try to read the alerts channel's recent history with your Slack tools. Finding the channel by name isn't enough (public channels show up either way); you need to actually get messages back. If you do, you're a member; skip this step. If lookup works but reading fails, you're not.

In Slack, in the alerts channel: `/invite @Devin`. Devin must be a member of the channel to see the alerts.

### Step 6 — Create the responder

A **responder** watches a source of alerts and has Devin investigate each new event. It groups repeated events into a single issue, so a noisy alert is investigated once. This is the setup from the talk. Don't build it by hand out of a plain automation.

*Check first:* ask whether the Oncall page already lists a responder on the alerts channel. If there is one, review its settings against this step instead of creating another.

They do this in the Devin app, on the **Oncall** page:

1. Click **Create responder** and give it a **Name**, like `#alerts Responder`.
2. Set **Responder type** to **Alerts**. The type can't be changed later. (*Support + Bugs* is the other type, for a channel like `#eng-bugs`.)
3. Add a **Trigger**: Slack, a channel message in the alerts channel. Add a **condition** so only Datadog alert posts fire it, not people chatting in the channel. For example: message text contains the Datadog notification handle they use, like `@slack-alerts`.
4. Under **Connectors**, make sure the Datadog MCP is selected.
5. Paste the runbook below into **Runbook**, with the service → owner → repo table filled in from Step 0. A runbook is optional: Oncall already knows how to investigate alerts, so keep it to what's specific to their team.
6. Set **Limits**: a per-session spend limit, so one alert can't run away, and a moderate rate limit. Repeats are already grouped, so a very low rate limit mostly just drops alerts during a storm.
7. Under **Advanced**, turn on a **network policy**, since Slack messages are untrusted input.
8. Click **Create responder**.

```
These are Datadog alerts posted in #alerts.

Service → owner → repo (edit this):
- payments-api → @alice → org/payments
- web-frontend → @bob → org/web
- <service> → @<owner> → <repo>

Not worth an investigation: a "Recovered" message on its own, or a test
or synthetic monitor.

What the reply in the alert's thread should include:
- What happened, in one or two sentences.
- When it started, and whether it lines up with a deploy or config
  change.
- The most likely root cause and how confident you are.
- The recommended next step.
- @mention the owner from the table above.
Keep it short. Pull only the Datadog data you need; don't dump logs into
the thread.

Code changes: do not open a PR on your own. Diagnose and reply. Only
open a PR if a human asks for one in the thread, and let them decide
the fix.
```

### Step 7 — Test it

1. Have them trigger the warning-level monitor from Step 1 (or temporarily lower its threshold), or post a realistic fake alert in the channel.
2. Confirm Devin replies in the thread within a few minutes. If it doesn't, check in order: Oncall setup has finished (Step 4), Devin is in the channel (Step 5), the responder is active and its trigger and condition match the alert message (Step 6).
3. Read the reply together. If it tagged the wrong person or misread the alert, reply in the thread with the correction, and fix the runbook if the owner table was wrong.

### Step 8 — Level up (later, not today)

- Open the settings gear on the Oncall page. **Instructions** is guidance every Oncall session follows (think of it as an `AGENTS.md` just for Oncall), and **Skills** is what Devin learned about their systems during setup.
- Route more monitors to the channel, low severity first.
- Turn on **Incidents** if they open a Slack channel per incident, and add a **Report** for the weekly on-call handoff.
- Keep the loop human-led: Devin diagnoses and replies in the thread. When someone wants a fix, they ask for a PR in the thread and decide what the fix should be.
- Alerts are one workflow. The same pattern works for a failed Stripe payment, a new issue in the tracker, or a bug report in Slack: see [Devin Automations](https://docs.devin.ai/product-guides/automations).

When everything works, summarize what was set up, where each setting lives, and how to turn it off.

### Appendix — Not using Slack?

Plenty of teams don't route Datadog alerts through Slack at all. The idea is the same: an alert fires, Devin investigates with the Datadog MCP and their repos, and reports back. Only the trigger changes. A responder can also watch:

- **PagerDuty.** Triggers on incident triggered / acknowledged / resolved / updated, and Devin posts its investigation as incident notes. Docs: [docs.devin.ai/integrations/pagerduty](https://docs.devin.ai/integrations/pagerduty).
- **Incident.io.** Triggers on alerts or incidents; for alerts, Devin posts its investigation as alert notes. Docs: [docs.devin.ai/integrations/incident-io](https://docs.devin.ai/integrations/incident-io).
- **Microsoft Teams.** A message in a channel, same as the Slack setup. Docs: [docs.devin.ai/integrations/microsoft-teams](https://docs.devin.ai/integrations/microsoft-teams).

Devin: in any of these cases, skip Steps 1, 2, and 5, still do Steps 3 and 4, and pick that source for the trigger in Step 6. Reuse the runbook, reworded for an incident note instead of a thread reply. Work out the exact clicks from the linked docs; they're the source of truth.

## Links

- [Devin Oncall](https://devin.ai/oncall)
- [Devin Oncall docs](https://docs.devin.ai/product-guides/devin-oncall) (setup, responders, incidents, reports)
- [Devin Automations](https://docs.devin.ai/product-guides/automations)
- [Devin ↔ Datadog integration](https://docs.devin.ai/enterprise/integrations/datadog)
- [Datadog Slack integration](https://docs.datadoghq.com/integrations/slack/)
- Questions: [@imjaredz](https://x.com/imjaredz)

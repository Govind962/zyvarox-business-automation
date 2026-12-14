# ZYVAROX | Website and enquiry automation

[Visit the live website](https://www.zyvarox.com/) · [Mobile preview](mobile.jpg) · [Run the analytics demo](#run-it-locally)

I built and launched a website for a security services company in Haryana. Prospective clients request quotes, while job seekers apply for roles. Both forms feed a private tracking workflow. The team can follow up on a request without counting job applications as sales leads.

![ZYVAROX desktop homepage with quote and hiring links](desktop.jpg)

## From a website form to a follow-up

I used Python templates to generate responsive HTML, CSS and JavaScript pages, deployed the site on Netlify and connected the custom domain. I used ChatGPT for development and testing assistance.

```mermaid
flowchart LR
    A[Quote request] --> C[Netlify Forms]
    B[Job application] --> C
    C --> D[Scheduled Google Apps Script]
    D --> E[Enquiries sheet]
    D --> F[Applications sheet]
    D --> G[Sync status]
```

| Decision | Why it matters | Implementation |
| --- | --- | --- |
| Review before sending | A visitor can correct details before submission. | [Browser delivery handler](delivery.js) |
| Keep the same reference on retry | A slow connection can leave the visitor unsure whether a submission arrived. | [Receipt and timeout handling](delivery.js) |
| Check IDs and non-empty references separately for each form | A repeat import should leave existing follow-up notes intact. | [Portable sync logic](sync.js) |
| Keep flagged records for review | The team can inspect them before including them in the sales queue. | [Sync tests](test_sync.js) |

During an October 2026 launch check, a repeat sync added zero duplicate rows and preserved an existing follow-up note. That result describes a specific test. The production integration runs in Google Apps Script. This repository contains selected frontend code and a standalone adaptation of the import rules. It excludes deployment settings, account identifiers and private records.

## Which quotes need a first reply?

**The following example uses fictional records.** The 24-hour target and first-reply timestamps are demo assumptions. Actual traffic and company performance remain private.

![Synthetic queue showing three open quotes at 54, 43 and 24 hours](queue.svg)

The [sample](sample.json) contains 16 import events. Removing three repeats leaves 13 submissions. Three job applications go to hiring and one flagged quote goes to review. That leaves **nine eligible quotes**.

The [SQL query](follow_up.sql) puts three open quotes in the follow-up queue. Start with **Q02**, which has been waiting 54 hours. A late but completed reply belongs in a performance review, so it stays out of the call list.

| Edge case | Decision |
| --- | --- |
| Reply arrives exactly at 24 hours | Count the reply as on time. |
| Still unanswered at 24 hours | Add it to the queue. |
| Reply occurs after the reporting snapshot | Treat the quote as open at the snapshot. |
| Two different IDs have blank references | Keep both. |

## Run it locally

Use Python 3.9+ with SQLite 3.24+ from the standard library. No API keys, network access or package installations are needed after cloning.

```bash
python3 demo.py
python3 -m unittest -v test_demo
```

The [Python demo](demo.py) loads the sample into an in-memory database, runs the query and regenerates `queue.svg`. The expected queue is `Q02`, `Q05`, `Q07`, oldest first. On macOS, run `open queue.svg` to view the report.

Node.js 20 or later can run the separate import tests.

```bash
node --test test_sync.js
```

## Measurement limits

One submission represents one request. A person may submit more than one request. A response-time report would require reliable first-reply timestamps, and a conversion report would need confirmed outcomes. Website visits alone cannot supply either measure.

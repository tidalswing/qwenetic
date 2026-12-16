<img src=".github/branding/tidal-swing-wave.png" alt="Tidal Swing wave" width="80" height="80">

# Qwenetic

**Try a local, fictional demo of an evidence-first Salesforce field review.** Start with a fictional Budget field that has help text, no description, and references worth tracing. The evidence report shows the gap; Qwen drafts the questions a reviewer should ask.

The project was previously published as QwenForce. The original v0.1.0 release remains available for existing downloads.

## Try the sample

On macOS with Python 3.10+ and no Salesforce login (other platforms are not validated):

```sh
python3 qwenetic.py
```

To have Qwen call the tool and draft a review, start Ollama with `qwen3.6:latest` already installed, then:

```sh
python3 qwenetic.py --model qwen3.6:latest
```

Salesforce CLI is optional. If available on macOS, the one allowed tool runs exactly `sf --version` from a temporary home without org credentials, alongside the fictional evidence report. If the version check fails, the field review still runs. That check is a routing test, **not** a Salesforce org query or validation. The starter does not run deployments, accept model-generated commands, contact an org, or send metadata to a hosted model. The model’s review is a draft; check it against the displayed evidence.

## How the repos fit together

- [Salesforce Change Brief](https://github.com/tidalswing/salesforce-change-brief) inventories local metadata and distinguishes confirmed references from possible matches. Use that standalone tool to inspect your own Salesforce DX project.
- [Agentforce Field Patterns](https://github.com/tidalswing/agentforce-field-patterns) informs the guardrails: bounded actions, evidence before claims, and approvals before writes. It is not a runtime dependency.
- [Dot + Duet](https://github.com/tidalswing/dot-duet-desktop-pack) is an optional way to pass verified results and open questions to the next assistant.
- [Trailblazer Job Copilot](https://github.com/tidalswing/trailblazer-job-copilot) is a separate career tool, not part of the review workflow.

A future sandbox adapter would be a separate, explicitly authorized step. This release has no org connection, apply command, production approval flow, or AppExchange listing.

```sh
python3 -B -m unittest discover -s tests -v
```

Built by [Tidal Swing](https://tidalswing.com). Free and MIT licensed. Run Qwenetic on its own, or use its evidence report as a review step in an optional paid [Quotient](https://quotient.technology/) workflow. No integration is bundled. [Contact Gary about implementation](https://www.linkedin.com/in/garystrahle).

## Upstream

`vendor/` contains the unchanged MIT-licensed Salesforce Change Brief script, fictional sample, and license from [v0.1.0](https://github.com/tidalswing/salesforce-change-brief/releases/tag/v0.1.0), commit `8b69bbeaac268559fd4ca721233f140880a9532d`.

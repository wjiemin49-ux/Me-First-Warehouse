---
name: wechat-article-exporter
description: Guide use of the official wechat-article-exporter project for downloading and exporting WeChat public account articles. Use when the user wants to export 公众号文章 to HTML, Markdown, DOCX, JSON, Excel, or TXT; filter article lists; retrieve comment or read metrics with their own credentials; or deploy the wechat-article-exporter project locally with Node or Docker.
---

# WeChat Article Exporter

Use the official project resources:

- Hosted site: `https://down.mptext.top`
- Docs: `https://docs.mptext.top`
- Repo: `https://github.com/wechat-article/wechat-article-exporter`

This upstream repository is an application, not a standard Codex skill. Use this wrapper skill to guide safe usage, choose between hosted use and self-hosting, and avoid treating the entire app repository as a raw Codex skill.

## Default Workflow

1. Prefer the hosted site for normal article export tasks. The upstream README positions it as the easiest path and it avoids unnecessary local setup.
2. Read [references/usage.md](C:/Users/MACHENIKE/.codex/skills/wechat-article-exporter/references/usage.md) when you need step-by-step export instructions, format guidance, advanced metric collection, or local deployment commands.
3. If the user wants the site operated for them, use an available browser automation skill rather than inventing UI steps from memory.
4. If the user explicitly wants private deployment, follow the Node or Docker workflow from the reference file and keep configuration changes minimal.

## Quick Decisions

- User only wants to export articles: use the hosted site workflow.
- User needs HTML with the original layout preserved: recommend HTML export.
- User needs Markdown, Excel, JSON, TXT, or DOCX: use the format table in the reference file.
- User needs comments, read counts, or forward counts: use the advanced credentials flow from the official docs.
- User needs a private instance: use the Node or Docker deployment commands from the reference file.

## Safety Rules

- Treat cookies, tokens, `pass_ticket`, `wap_sid2`, and any captured credentials as sensitive.
- Do not request or store credentials unless the user explicitly needs authenticated export or metrics.
- Do not paste captured credentials into logs, reports, or public notes.
- Do not install or run the upstream application as a raw Codex skill. It contains full app logic for login cookies, proxying, and content rendering; keep it separate from the Codex skill system unless the user explicitly asks to deploy the app itself.

## What To Load

- Load [references/usage.md](C:/Users/MACHENIKE/.codex/skills/wechat-article-exporter/references/usage.md) for concrete steps, command lines, and format recommendations.

## Response Contract

Always make a concrete recommendation instead of listing all options equally.

Minimum structure:

1. **Recommended path** — hosted site, browser-assisted run, or self-hosted deployment.
2. **Output format** — HTML, Markdown, DOCX, JSON, Excel, or TXT, with one sentence on why it fits.
3. **Credential requirement** — state clearly whether the task is anonymous export or needs the user's own credentials/cookies.
4. **Next action** — exact site step or command the user should run next.

Example response shape:

```text
Recommendation
- Use the hosted site.

Format
- Markdown, because the user wants a clean editable draft rather than original layout fidelity.

Credentials
- Not needed for a public article export.

Next step
1. Open https://down.mptext.top
2. Paste the article URL
3. Choose Markdown export
4. Download the generated file
```

## Failure Handling

- If a required file, tool, token, permission, or network precondition is missing, say exactly what is missing and what the user needs to provide or enable.
- If the preferred path is unavailable, fall back to the closest supported workflow and explain the tradeoff.
- If the result is partial or low confidence, label it clearly instead of presenting it as complete.

## Checkpoints

- Pause for user confirmation before destructive, sensitive, high-cost, multi-target, or irreversible actions.
- For low-risk read-only or single-target work, proceed directly and summarize what was done.

## Output Format and Examples

- Prefer copy-paste-ready output instead of abstract advice alone.
- Include a short example when helpful, such as a command block, checklist, table, path list, or next-step list.
- State assumptions, blockers, limitations, and verification status explicitly.

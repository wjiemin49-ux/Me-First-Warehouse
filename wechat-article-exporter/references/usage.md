# WeChat Article Exporter Usage

## Official Resources

- Hosted site: `https://down.mptext.top`
- Docs home: `https://docs.mptext.top`
- Basic usage guide: `https://docs.mptext.top/get-started/usage.html`
- Advanced credentials guide: `https://docs.mptext.top/advanced/wxdown-service.html`
- GitHub repo: `https://github.com/wechat-article/wechat-article-exporter`

## Hosted Workflow

Use this path when the user just wants to export article content and does not need a private deployment.

1. Open the hosted site.
2. Search the public account by keyword.
3. Select the account and load the article list.
4. Apply filters such as title, author, publish time, originality, or collection.
5. Export the selected articles in the desired format.

## Export Format Guide

- `html`: best choice when the user wants the original article layout preserved as closely as possible.
- `md`: best choice for note-taking, knowledge bases, and further LLM or editor processing.
- `docx`: best choice when the user wants to continue editing in Word or WPS.
- `json`: best choice for structured processing, downstream scripts, or custom pipelines.
- `excel`: best choice for tabular review, audits, and data analysis.
- `txt`: best choice for plain-text archives or lightweight ingestion.

## Advanced Metrics And Authenticated Data

The upstream project can export comments, comment replies, read counts, and forward counts, but this requires the user's own WeChat-side credentials according to the official docs.

Rules:

- Ask for this flow only if the user explicitly needs those metrics.
- Treat the credentials as sensitive.
- Do not persist them outside the local environment unless the user clearly requests it.

## Local Deployment

Use this path only when the user explicitly wants private hosting or local development.

Requirements taken from the upstream repository:

- Node `>=22`
- Yarn `1.22.22` via Corepack

Local setup:

```powershell
corepack enable
corepack prepare yarn@1.22.22 --activate
yarn
yarn dev
```

Build and preview:

```powershell
yarn build
yarn preview
```

Docker path:

```powershell
yarn docker:build
```

Environment notes:

- Copy `.env.example` to `.env` before local deployment.
- Keep `NITRO_KV_DRIVER=fs` and `NITRO_KV_BASE=.data/kv` for local or Docker use unless the user wants a different storage backend.
- Set debug-related values only when the user is actively troubleshooting.

## Good Default Recommendations

- Prefer the hosted site before proposing local deployment.
- Recommend `html` when the user cares about layout fidelity.
- Recommend `md` or `json` when the user plans further AI processing.
- Recommend the advanced credentials flow only for comments or metrics.

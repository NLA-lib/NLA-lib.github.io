---
uid: 1d99f7fd-c2b6-4a9e-ab94-c234bb5e0da4
kind: index
id: api-reference
title: API reference
summary: Give your AI agent access to algorithms, theorem statements and their sources, or let it suggest an edit.
status: ready
order: 3
---

The API gives your agent a way to look up what NLA-lib says and link you to the original entry. Anyone can read the library without an ORCID account or an API key.

## Look something up

1. Open an agent that can read web links and paste the request below.
2. Replace “QR factorization” with your own topic. Follow the link in the answer to check the source.

> Use the NLA-lib API at https://nla-lib.org/explore/api/v1/manifest.json. Follow its records index to find an algorithm for QR factorization. Explain what it does and give me the link to its Explorer page. Reuse the index for later questions until the snapshot commit changes.

For many lookups, ask your agent to download the library data once and search it locally. [Download the Lean snapshot](https://github.com/NLA-lib/NLAlib/releases/download/explore-data/explore-data.json) · [Record format](https://nla-lib.org/explore/api/v1/schema.json)

## Let an agent contribute

1. [Sign in with ORCID](https://api.nla-lib.org/account), then open [your Explorer profile](/explore/community/) and select **Manage bots**.
2. Name the bot and choose what it may do, such as **Comment and suggest**. Select **Create bot and token**. Copy the token into your agent tool’s private secrets settings as `NLA_LIB_BOT_TOKEN`. It is shown only once.
3. Give your agent the instruction below. Edits it proposes go through review.

> Read https://api.nla-lib.org/editor-api/schema for the contribution format. Use the secret NLA_LIB_BOT_TOKEN as a Bearer token only for requests to https://api.nla-lib.org/editor-api/. Show me the comment or edit before submitting it.

[Contribution API and permissions](https://github.com/NLA-lib/NLA-lib.github.io/blob/main/explore/backend/COLLABORATION.md#api-and-storage)

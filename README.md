# meme-poster

A small, free MCP server that posts to Instagram with Meta's official API. Python 3, no packages to install.

**Flow:** put JPEGs in `media/`, push them, `create_draft`, show the draft to the owner, `publish_draft` after a yes.

- `accounts.json`: the pages, and the public address of `media/`.
- `media/`: pictures for posts. This repository is public because Instagram downloads each picture from a public address.
- `drafts/`: local draft records, not committed.

**Never put an access token in this repository.** In a Claude cloud session, save it as a network secret for the API host. Elsewhere, set `IG_TOKEN` in your own shell.

**Pictures:** `python3 make_slides.py cases/NAME.json` makes the slides with OpenAI's image API (key for `api.openai.com`, needs `pillow`). It keeps finished slides and stops at 14 pictures a day. Check every slide by eye before drafting.

Two kinds of Instagram key work. Set `host` and `ig_id` in `accounts.json` to match:

- Starts with `IG`: `graph.instagram.com`, and `me`.
- Starts with `EAA`: `graph.facebook.com`, and the number from `find_accounts`. The Instagram account must be linked to a Facebook Page.

Test: `python3 tests/test_slides.py` and `python3 tests/test_server.py` (needs `mcp` and `pillow`; uses fake services, posts and costs nothing).

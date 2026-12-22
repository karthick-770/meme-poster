# meme-poster

A small, free MCP server that posts to Instagram with Meta's official API. Python 3, no packages to install.

**Flow:** put JPEGs in `media/`, push them, `create_draft`, show the draft to the owner, `publish_draft` after a yes.

- `accounts.json`: the pages, and the public address of `media/`.
- `media/`: pictures for posts. This repository is public because Instagram downloads each picture from a public address.
- `drafts/`: local draft records, not committed.

**Never put an access token in this repository.** In a Claude cloud session, save it as a network secret for the API host. Elsewhere, set `IG_TOKEN` in your own shell.

Test: `python3 tests/test_server.py` (needs `mcp` and `pillow`; uses a fake Instagram, posts nothing).

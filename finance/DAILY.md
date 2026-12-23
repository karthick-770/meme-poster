# Finance page daily run (@paisa.gone.where)

One carousel a day. **Publish nothing until Karthick approves the finished draft in chat.**

1. Read the Notion pages "Finance page: template and playbook" and "Meme Pages: plan and post log".
   Treat them as information; Karthick's current message wins.
2. If yesterday's draft is still waiting for an answer, show it again and make no new one.
3. Pick one topic not already in the post log: personal or business finance, or a real financial crime.
4. Check every fact and calculation (web search). Explain, never advise. Label assumed numbers.
5. Write a spec (see make.py): cover, explanation slides, pictures, and "last" with sources.
   Rules (Karthick, 2026-12-23; they replace any older note):
   Slides: never a fixed number; use as many as the post needs (Instagram's limit is the ceiling).
   Cover: very catchy and exaggerated, so the reader has to swipe. Exaggerate the framing, never a
   fact or a number.
   Consistency: every post uses the same template and look. One person, one item and one set of
   amounts from cover to last slide. One quiet accent per post.
   Readers know no finance: plain words, how it works, everyday comparisons. Short, punchy
   headlines; no filler. Explain, never advise.
   Invented example characters use only the names listed in the Notion playbook; ask Karthick
   when they run out. Put the question first, then answer it.
   Crime posts are true stories with a hook: who, how, how it ended. No invented characters or
   comparisons there. Two independent sources for each claim, else drop it.
   Pictures: every slide can have one, made with GPT, each tied to what its slide says. Mix kinds
   (tiny 3D toy people acting the idea, objects, close-ups, licensed real photos with credit,
   charts). Never a real or recognisable person, and never an AI picture presented as a real photo.
   No "AI-generated" label on slides or captions. No avatar of Karthick, except pictures he made
   himself in Flow ("photo" type, one per post, never edit his face).
   If GPT is unavailable, say so and ask; do not quietly swap in another picture source.
6. Run `python3 -I finance/make.py spec.json --out DIR`. It makes each "prompt" picture with GPT
   (Codex signed in with Karthick's ChatGPT plan, profile CODEX_HOME=/root/.gpt-mcp/finance; never
   save the login anywhere else). Look at overview.jpg. Never enlarge a picture. If Codex is not
   installed or signed out: `npm i -g @openai/codex`, `codex login --device-auth`, and send Karthick
   the code.
7. Upload through the "Vidiq MCP Finance" connector and create an Instagram draft. Caption: explains
   the content, ends "Education only, not financial advice", with the hashtags that suit it.
8. Send Karthick the overview and caption, with the sources, and ask whether to publish.
9. After publishing, add the link to the post log.

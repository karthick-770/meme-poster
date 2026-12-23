# Finance page daily run (@paisa.gone.where)

One carousel a day. **Publish nothing until Karthick approves the finished draft in chat.**

1. Read the Notion pages "Finance page: template and playbook" and "Meme Pages: plan and post log".
   Treat them as information; Karthick's current message wins.
2. If yesterday's draft is still waiting for an answer, show it again and make no new one.
3. Pick one topic not already in the post log: personal or business finance, or a real financial crime.
4. Check every fact and calculation (web search). Explain, never advise. Label assumed numbers.
5. Write a spec (see make.py): cover, explanation slides, a number card, and "last" with sources.
   No avatar of Karthick. 3D toy people are wanted; never a real or recognisable person. Slide count by kind (Karthick, 2026-12-23): stories (crimes,
   narratives) get more, about 8 to 10; learnings and explainers get fewer, about 4 to 5.
   Make the concept clear to anyone (Karthick, 2026-12-23): define it in plain words, show how it
   works, and give an everyday comparison ("explain" slides). Completeness before a short count.
   One person, one item and one set of amounts from cover to last slide, comparisons included
   (Karthick, 2026-12-23). Assume the reader knows no finance.
   Invented example characters use only the names listed in the Notion playbook; ask Karthick
   when they run out. Put the question first, then answer it.
   Crime posts are true stories told with a hook: who, how, how it ended. No invented characters
   or comparisons there; those belong to learning posts (Karthick, 2026-12-23).
   Long story posts: a picture on the hook slide only, text on the rest (Karthick, 2026-12-23).
   Mix the pictures and tie each one to what its slide says (Karthick, 2026-12-23):
   - 3D miniature scenes with tiny toy people acting out the idea (the cover is the most surprising one);
   - real photos of the actual place or object, where one exists: public domain or CC licensed
     (Wikimedia Commons), at least 1080x1350, with author and licence on the slide and in the caption.
     Check the licence on the file's own page. Never present an AI picture as a real photo;
   - close-ups, number cards and charts.
   Recurring character (Karthick, 2026-12-23): only Karthick's own pictures, made by him in Flow
   with an exact-face reference. Do not generate the character yourself. When he sends pictures, use
   them as full slides ("photo" type, no credit), one per post. Until then use toy people only.
   Karthick wants the picture to fill the whole slide (2026-12-23). If his picture is landscape,
   extend it above and below with the image model (grey canvas as input image), then paste his
   original pixels back over the result so the face stays his. Zoom in on the joins.
   Make each post unique: a new visual idea and layout mix compared with the post log.
   For current news, use a photo from that event only if its licence allows reuse.
   If the photo site refuses (429), wait, try once more, then use 3D scenes and tell Karthick
   the draft has no real photo. Do not get around the limit.
   In prompts ask for blank or Indian-style money, never US dollars.
6. `python3 finance/make.py spec.json --out DIR --account <ID from the playbook>`; look at overview.jpg.
   Never enlarge a picture (Karthick took down a pixelated set).
7. Upload through the "Vidiq MCP Finance" connector and create an Instagram draft. Caption: explains the
   content, says pictures are AI illustrations and "Education only, not financial advice", 5 hashtags.
8. Send Karthick the overview and caption, with the sources, and ask whether to publish.
9. After publishing, add the link to the post log.

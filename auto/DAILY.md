# KARLH COOKS: automatic daily post

For @karlh.cooks. No pasting: Claude makes the pictures with a free service, writes the text with code, and prepares the Instagram draft. The owner only says yes. This runs beside `DAILY.md` (the older routine where the owner makes the pictures).

## Each day
1. **Pick the dish.** Read the post log in Notion and `auto/posts/` + `cases/`. Never repeat a dish. Prefer Tamil and South Indian home food, quick, popular, seasonal or tied to a festival.
2. **Take the recipe from Tamil cooking channels** (owner, 2026-12-24), not from general food blogs. Find two that make the dish the Tamil home way (Food Area Tamil, Terrace Cooking, Indian Recipes Tamil, Balaji's Kitchen and similar), and use their method: coconut milk, dum on a tawa, seeraga samba and so on. Scale the amounts, and check times and food safety. Free web search first; vidIQ search and transcripts cost 5 credits each, so at most two calls a day. Save the links in `sources` and name the channels in the caption.
3. **Find the story.** One relatable everyday feeling or situation, new each day, with two new South Indian toy characters. Love, friendship and family stories work as well as jokes: the owner asked for a love story with a real ending (2026-12-24). No jokes about religion, caste, looks, poverty, victims or any culture's food. No real people, brands or logos. Used: detective, mom vs ordering in, boss vs employee, one-sided love lunch box.
4. **Write `auto/posts/case-NN-name/post.json`**, copying `case-06-love-ghee-rice`. The owner's rule (2026-12-24): a 10 year old must be able to cook it from the slides.
   - Order: hook, ingredient tiles (6 per slide, every ingredient with its amount), all spices on their own slide with Tamil names, one action per step slide, packing or serving, **side dishes it goes well with**, a flame and time chart, ending. Use as many slides as the recipe needs, up to 20 (Instagram's limit).
   - Every step slide has `chips` (flame level and time) and a note: what to put in, how much, what to do, and how it looks when it is ready.
   - Keep the story simple: he or she is making a favourite dish. No ages, no wake-up times.
5. **Pictures.** Use the named library first: `auto/assets/INDEX.jpg` shows every asset, `auto/assets/assets.json` lists them (`char_`, `ing_`, `spice_`, `side_`, `ware_`, `pose_`, `scene_`, `set_`). Reuse what exists; add every new character, ingredient, vessel and scene with a clear name, then run `python3 auto/assets.py`.
   - Make new pictures with ChatGPT (`auto/gpt_pictures.py`, the owner's ChatGPT plan through Codex; it uses the plan's allowance). References: the character, `set_kitchen_stove`, and the ingredient. A new container needs a sign-in: `npm i -g @openai/codex`, `CODEX_HOME=/root/.gpt-mcp/cooking codex login --device-auth`, and the owner enters the code. Never store that login anywhere else. If it is not available, use `auto/pictures.py` (free Cloudflare, about 75 pictures a day, resets 5:30 am IST).
   - **Scale and physics (owner, 2026-12-24):** cookware, stove and food are real and full size, large in the frame. Only the people are miniatures. They stand or sit on the wooden block or the counter, never in or on food, on a rim, a handle or the stove. Nothing floats: tools are held, things fall straight down.
   - Look at every picture: counts match the recipe, the character and the pot match the references (ChatGPT sometimes ignores them: redo), the background is one piece without a line.
6. **Slides** (`node auto/build_slides.js auto/posts/NAME/post.json media/NAME`). `drop` moves a picture down so the headline does not cover a face. Look at every finished slide at full size.
7. **Draft.** Upload the slides with the vidIQ image upload and make one Instagram draft for karlh.cooks with the full recipe in the caption (under 2,200 characters, at most 6 hashtags, #KarlhCooks first). Never make a second draft for the same post.
8. **Show the owner** all slides and the caption, and ask one question: publish? If an earlier post is still waiting, show that one again and make no new one.
9. **Publish only after the owner's own yes to that draft.** Then check it is live, add `posted` to `post.json`, and add one line to the Notion post log.
10. Commit and push to this branch.

The owner allowed the characters Kavin and Nila to be public here (2026-12-24). Ask before committing any other character based on pictures the owner sent. Nothing secret goes in this public repository.

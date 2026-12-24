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
5. **Pictures** (`auto/pictures.py`): characters first, then every slide. Describe the exact food in each bowl or pan, and say what must not be there. Look at every picture. Remake it if the food is wrong (nuts, spices, raw or cooked), a person appears twice, or hands and faces are odd. Photograph each ingredient alone (512x512) for the tiles: the counts are then right. In a pan, count the spices against the recipe. Use a bright warm look, and food references such as `auto/ref-cashews.jpg` when a food comes out wrong. The free allowance is about 75 full pictures a day, shared with the news page, and starts again at 5:30 am IST. When it runs out, repair a picture with code or wait.
6. **Slides** (`node auto/build_slides.js auto/posts/NAME/post.json media/NAME`). `drop` moves a picture down so the headline does not cover a face. Look at every finished slide at full size.
7. **Draft.** Upload the slides with the vidIQ image upload and make one Instagram draft for karlh.cooks with the full recipe in the caption (under 2,200 characters, at most 6 hashtags, #KarlhCooks first). Never make a second draft for the same post.
8. **Show the owner** all slides and the caption, and ask one question: publish? If an earlier post is still waiting, show that one again and make no new one.
9. **Publish only after the owner's own yes to that draft.** Then check it is live, add `posted` to `post.json`, and add one line to the Notion post log.
10. Commit and push to this branch.

If characters are based on pictures the owner sent, commit no pictures of them here before the owner has approved the post. Nothing secret goes in this public repository.

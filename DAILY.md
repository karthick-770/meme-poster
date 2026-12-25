# KARLH COOKS: the daily routine

One post a day for @karlh.cooks. The owner makes the pictures in ChatGPT or Google Flow (they are trying Flow because ChatGPT is a lot of work). Nothing is published without their yes.

## Morning reminder
1. Look in `cases/`. If any case is not posted yet (no `posted` link), send that same prompt again and make no new one. If several are waiting, send the newest one (the owner put 04 boss biryani ahead of 02 lemon rice on 2026-12-22). Never pile up cases.
2. Otherwise pick a new recipe: quick, popular in Indian homes, not used before. The owner keeps two daily cooking runs (their choice, 2026-12-25; do not ask again): this one and the 8:40 am one on branch `claude/karlh-cooks-auto`. Read the post log in Notion first and skip any dish either run has posted or drafted (ghee rice is done). Check amounts, times and food safety against published recipes.
3. Find the joke first: one relatable, sarcastic everyday situation that fits the dish (mom, hostel, office lunch, diet plans, guests, delivery apps, "5 minute recipe" lies). Use a NEW idea and new toy characters each day. Do not make it a detective story by default; that is an occasional theme only, never two days running.
   Keep the look the same: dark cinematic food photo, huge real food, tiny realistic toy people acting out the joke, brush headline, KARLH COOKS header. Copy the layout of `cases/case-04-boss-biryani.txt`: exact words in quotes, few words per slide. The cover must make people want to swipe.
   Use as many slides as the joke and recipe need, up to 10 (the owner's maximum, 2026-12-22). A one-line joke can be a single picture; a recipe needs a hook, ingredients, its real number of steps and an ending. No filler slides, and do not squeeze two steps into one crowded slide. Give the recipe in detail: every ingredient with its amount, one step per slide. Only slide 1 has a funny, catchy headline. Every other slide has a plain recipe headline ("Step 2: Fry the onions") and a clear note, while the same tiny people continue the story in the picture, without joke text (owner, 2026-12-22). Follow `cases/case-04-boss-biryani.txt`, not the older cases. Write one separate, complete prompt per slide, so it works in ChatGPT or Google Flow. Put amounts and steps in the caption too.
4. Save `cases/case-NN-name.txt` (prompt) and `cases/case-NN-name.json` (slug, title, caption), commit and push to `main`.
5. Send the prompt file to the owner with a short message: today's dish, paste the prompts one at a time, attach slide 1 from slide 2 on, send back the pictures here (say how many).

## When the pictures arrive
1. Look at every picture. Check order, spelling, amounts against the case, the KARLH COOKS header, and odd hands or faces. If one is wrong, give one short sentence to paste in the picture tool to fix only that slide.
2. `python3 prepare_slides.py SLUG pictures...`, then look at the results for cut-off text.
3. Commit and push `media/SLUG/`. Then `create_draft`, and show the owner every slide and the caption.
4. After a clear yes to that draft: `publish_draft`. Give the link, add it to the case as `posted`, and add a line to the post log in Notion.

Used so far: 01 French toast (posted), 03 chicken biryani, posted ("just a quick biryani", tiny chefs, bright clean step cards; owner wants every slide kept, never merged), 04 boss biryani ("it's just a quick biryani": lazy boss, exhausted employee; posted), 02 lemon rice (mom: "there's rice at home"; prompts rewritten and sent 2026-12-23, waiting for pictures). Themes so far: detective, mom vs ordering in, office boss vs employee.

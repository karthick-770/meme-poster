# KARLH COOKS: the daily routine

One six-slide post a day for @karlh.cooks. The owner makes the pictures in ChatGPT. Nothing is published without their yes.

## Morning reminder
1. Look in `cases/`. If the newest case is not posted yet (no `posted` link), send that same prompt again and make no new one. Never pile up cases.
2. Otherwise pick a new recipe: quick, popular in Indian homes, not used before. Check amounts, times and food safety against published recipes.
3. Find the joke first: one relatable, sarcastic everyday situation that fits the dish (mom, hostel, office lunch, diet plans, guests, delivery apps, "5 minute recipe" lies). Use a NEW idea and new toy characters each day. Do not make it a detective story by default; that is an occasional theme only, never two days running.
   Keep the look the same: dark cinematic food photo, huge real food, tiny realistic toy people acting out the joke, brush headline, KARLH COOKS header. Copy the layout of `cases/case-02-lemon-rice.txt`: six slides (hook, ingredients, three steps, funny ending), exact words in quotes, few words per slide. The cover must make people want to swipe. Put amounts and steps in the caption too.
4. Save `cases/case-NN-name.txt` (prompt) and `cases/case-NN-name.json` (slug, title, caption), commit and push to `main`.
5. Send the prompt file to the owner with a short message: today's dish, paste this in ChatGPT, send back the six pictures here.

## When the pictures arrive
1. Look at every picture. Check order, spelling, amounts against the case, the KARLH COOKS header, and odd hands or faces. If one is wrong, give one short sentence to paste in ChatGPT to fix only that slide.
2. `python3 prepare_slides.py SLUG pictures...`, then look at the results for cut-off text.
3. Commit and push `media/SLUG/`. Then `create_draft`, and show the owner all six slides and the caption.
4. After a clear yes to that draft: `publish_draft`. Give the link, add it to the case as `posted`, and add a line to the post log in Notion.

Used so far: 01 French toast (posted), 02 lemon rice (mom: "there's rice at home"). Themes so far: detective, mom vs ordering in.

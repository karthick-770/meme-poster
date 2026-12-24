# KARLH COOKS: automatic daily post

For @karlh.cooks. No pasting: Claude makes the pictures with a free service, writes the text with code, and prepares the Instagram draft. The owner only says yes. This runs beside `DAILY.md` (the older routine where the owner makes the pictures).

## Each day
1. **Pick the dish.** Read the post log in Notion and `auto/posts/` + `cases/`. Never repeat a dish. Prefer Tamil and South Indian home food, quick, popular, seasonal or tied to a festival.
2. **Check the recipe** against at least two published recipes: amounts, times, water ratio, food safety. Save the links in `sources`. If sources disagree, take a middle value they support.
3. **Find the joke.** One relatable everyday situation, new each day, with two new toy characters. No jokes about religion, caste, looks, poverty, victims or any culture's food. No real people, brands or logos. Used: detective, mom vs ordering in, boss vs employee, gym diet vs Paati.
4. **Write `auto/posts/case-NN-name/post.json`**, copying `case-05-ghee-rice`. At most 10 slides: hook, ingredients, spices, one slide per step, ending. Only slide 1 is funny. Every ingredient has its amount.
5. **Pictures** (`auto/pictures.py`): characters first, then every slide. Describe the exact food in each bowl or pan, and say what must not be there. Look at every picture. Remake it if the food is wrong (nuts, spices, raw or cooked), a person appears twice, or hands and faces are odd. At most 18 pictures a day: the news page shares the free allowance.
6. **Slides** (`node auto/build_slides.js auto/posts/NAME/post.json media/NAME`). Set each `image`, and place each tag beside its own bowl (`["text", x, y]` on 1080x1350). Look at every finished slide at full size.
7. **Draft.** Upload the slides with the vidIQ image upload and make one Instagram draft for karlh.cooks with the full recipe in the caption (under 2,200 characters, at most 6 hashtags, #KarlhCooks first). Never make a second draft for the same post.
8. **Show the owner** all slides and the caption, and ask one question: publish? If an earlier post is still waiting, show that one again and make no new one.
9. **Publish only after the owner's own yes to that draft.** Then check it is live, add `posted` to `post.json`, and add one line to the Notion post log.
10. Commit and push to this branch.

Nothing secret goes in this public repository.

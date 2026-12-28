# Growth: picking ideas, the test format, publishing and reviewing

Read this before writing a script (parts 1 and 2) and after the render (parts 3 and 4).

**How sure is this?** It comes from reading about 20 posts in this niche in late December 2026: 7 from one big original channel, the rest from smaller ones, plus what YouTube and TikTok publish about ranking. That is enough to choose what to test, not enough to promise views. The numbers are from TikTok, so check them against the channel's own results (part 4) and change this file when they disagree.

## 1. Test the idea before building it

A film takes hours, so spend 10 minutes here first. Write down **5 ideas**, then drop any that fail a line:

1. **One rule, one sentence.** A 9-year-old gets it the first time.
2. **A catch that lands on the narrator in the first 8 seconds:** "Except me." "Here's the catch." "It's my fault." "If you do, you'll..." The three biggest posts we read (8M to 18M views) had theirs at about 0, 3 and 8 seconds.
3. **One picture says it with the sound off.** Someone who has never seen the channel can see what is strange or dangerous.
4. **Something to repeat:** a sound, a word or a count that comes back 4 or more times and can be copied in a comment ("clap, clap, clap").
5. **A question left over.** People finish the video and disagree about what happened.
6. **Not a late copy.** Search the rule on YouTube and TikTok, newest first. If the original is weeks old and the newest copies sit under a few thousand views, the wave has passed. A wave is worth joining only while uploads from the last 3 days still do well, and only with your own twist.

Use an existing set when two ideas are equal: a follow-up on a built set costs a fraction of a new one.

Never re-upload other people's clips or lightly edit them. TikTok makes unoriginal content ineligible for its For You feed, and YouTube's monetisation rules exclude it too.

## 2. The two formats

| | House format (default) | Growth format (a test) |
|---|---|---|
| Length | 40-48 s | 62-85 s |
| Words | 180-200 | 225-270 |
| Pace after the speed-up | about 4.2 words/s | about 3.3 words/s |
| `VOICE_SPEED` | 1.6 | about 1.3 (worked out, not tried yet: adjust to the pace above) |
| Shape | rule, 3-4 gags, turn, twist | rule, catch, one mystery that tightens, choice, open ending |
| Ending | closed twist | the answer is one step away, or the last line reopens the story |
| Render time | 1x | about 1.6x (more frames) |

The house format stays the default. The growth format **bends two of the owner's house rules** (rule 2, standalone with a closed twist, and rule 4, the very fast voice), so use it only when the user asks for it or agrees to it. Everything else in the house style still applies.

Why it is worth testing: the big channel's posts ran 64-86 s at 2.3-3.7 words a second, built on one mystery, and often stopped just before the answer. The house films fit a rule, 3-4 gags, a turn and a twist into about 45 s and close every question, which leaves less to comment on. TikTok's Creator Rewards also only counts videos over 1 minute.

**Growth beat sheet**
- **0-8 s:** the rule, then the catch that lands on the narrator. Frame 1 already shows the strange thing, large, beside a kid. No title card, no slow wide shot of the street.
- **8-25 s:** two or three signs that the rule is real, each worse than the last. The repeated sound starts here.
- **25-45 s:** the narrator breaks the rule or gets blamed. They now have something to lose: a brother, a home, their own name.
- **45-65 s:** they get close to the truth. The repeated sound is wrong this time (one count too many, one clap too few).
- **Last 5 s:** the final line opens a door instead of closing it. Cut on it, with no summary.

Leave the ending open, but **finish the scene**. Stopping mid-sentence to force a Part 2 annoys people. Plan a Part 2 only if you will really make it, and only build it once Part 1 has earned it (part 4).

Then check the script, before any voice credits are spent:
```bash
python tools/story_check.py NN_<film>/script.txt --format growth
```
It counts and flags; it doesn't predict views. A LOOK line is a reason to reread, not a rule.

## 3. Publish

Fill in `NN_<film>/publish.md` (the scaffold makes it) before uploading:
- **Read the title out loud, letter by letter.** A film has already gone out with a typo in its title.
- **Title:** the rule, plus the catch. One word in capitals. Hashtags go in the description.
- **First comment:** the question the ending leaves, asked by the narrator ("Would you have opened it?"). Pin it.
- **Cover:** the strange thing and one scared face, readable at thumbnail size.
- **Rhythm:** a steady pace beats bursts. Two or three a week you can keep up is better than daily and then two weeks of nothing.
- **AI voice or realistic AI footage:** answer the platform's disclosure question truthfully when it asks.
- Where the film also goes to TikTok, upload the clean MP4 (no other app's watermark).

## 4. Review at 48 hours

```bash
python tools/channel_check.py @Handle --log results.csv
```
This gives views against the channel's own normal. Then open YouTube Studio > Analytics on that Short, because views alone don't say what to fix:

| What Studio shows | What it means | Change next time |
|---|---|---|
| Most people swiped away | the first frame or first line lost them | frame 1, the first 8 seconds |
| They stayed, but average % viewed is low | the middle sags | cut a beat, tighten the mystery, move the turn earlier |
| Watched through, few comments or shares | nothing left to talk about | the ending and the repeated sound |
| All of it healthy, views still low | the idea reached its audience, or the topic is worn out | a different rule |

- **2x normal or more:** make the follow-up within a week, on the same set.
- **Below normal:** change **one** thing next time, so you learn which one mattered.
- **Judge the growth format after 3 films, not 1.** Compare their 48-hour views and average % viewed with the last 3 house films, tell the user the result either way, and keep whichever won.

## 5. Worked example (a draft, not made yet)

*In this town, you NEVER whistle back.* 233 words, about 71 s. It passes every line of `story_check.py --format growth`, which says the shape is right and nothing about views.

> In this town, when you hear the whistle at night, you never whistle back. My little brother did. Just once. Three notes. Dad turned off every light. Mom locked every window. Nobody would tell me why. The next night, it whistled again. Three notes. From the end of our street. The night after that, three notes. From our mailbox. So I asked Mrs. Parker what happens when it reaches your door. She showed me an old photo. Her, her husband, and a boy in a red cap. I said, "Who's that?" She looked at it for a long time. "I don't know," she said. "But there's a red cap in my hall." It doesn't just take you. It takes you out of everybody's head. I wasn't going to forget my brother. So that night, I sat on the porch, all alone, in the dark. Three notes. Right behind our gate. My legs were shaking. And I whistled back. Everything went quiet. Then it whistled again. Not from the gate. From upstairs. I ran. My brother was sitting on his bed, smiling. The window was wide open. "It's okay," he said. "It's gone now." I hugged him so hard. In the morning, Mom made pancakes. Three plates. I said, "Mom, where's mine?" She looked at me. Then she looked at Dad. "Who's that?" And my little brother smiled at me, and whistled. Three notes.

- **Rule and catch:** never whistle back; "My little brother did."
- **Repeats:** three notes, always the same three, nearer each time. Compose them once and use them as the sound effect, the score's motif and the last sound of the video.
- **Frame 1:** a boy's face at a dark window and, under the far street lamp, a very tall thin shape. Never show it any closer.
- **Planted early, paid off late:** "Who's that?" is first said about the stranger's boy, then about the narrator.
- **Left open:** what is sitting in the brother's place, and who is telling this story if nobody remembers them?
- **Comment to pin:** "Would you have whistled back?"
- **Sets:** the street, the home porch and a kitchen are already built; the brother's bedroom is the main new one.

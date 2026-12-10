# Two-minute screen recording: script and shot list

Target length: 2:00 (aim for 1:50 to 2:10). About 270 words, spoken at a calm pace. Read it out loud once before recording.

## Before you record (5 minutes)
1. Start the app so it is open at http://localhost:8000 (or 5173 in dev mode). Use the offline mode or your free key, but do not show the key.
2. Close other tabs and notifications. Zoom the browser to about 110% so text is readable.
3. Have these three questions ready to click or type:
   - `What are the library timings?` (should answer)
   - `Who won the cricket world cup?` (should refuse)
   - `Who is the principal of IIT Bombay?` (the known failure)
4. Have the **Proof** tab ready and `docs/TEST_RESULTS.md` open in VS Code in another window.

## How to record on Windows
Press **Win + G** to open Xbox Game Bar, click the record button, and press **Win + Alt + R** to stop. The video is saved in `Videos\Captures`. (OBS Studio is a free alternative.)

## Script

| Time | On screen | Say |
|---|---|---|
| 0:00 to 0:15 | The home screen | "Hi, I'm [YOUR NAME]. This is my Campus FAQ Agent for K J Somaiya Institute of Technology. It answers questions only from official KJSIT pages, and says 'I don't know' when it can't back an answer up." |
| 0:15 to 0:25 | The sidebar | "The problem: a normal chatbot can invent a fee or a date and sound sure. For a campus assistant, that's worse than no answer." |
| 0:25 to 0:55 | Ask the library question, open "Sources used" | "Here I ask about library timings. The answer comes with a citation. If I open the sources, I can see the exact passage, the link to the official page, and how strongly it matched. Retrieval finds the passage first, and the answer is only allowed to use it." |
| 0:55 to 1:15 | Ask the cricket question, open "Why I refused" | "Now something it should not know. It says 'I don't know' and shows why: the words in my question aren't in its knowledge base. That's the refusal gate." |
| 1:15 to 1:40 | Open `docs/TEST_RESULTS.md` | "To check it, I wrote 25 fresh questions and recorded every right and wrong answer. It got 17 right. It refused 12 of 13 questions it should refuse. But it also wrongly said 'I don't know' four times, and it gave one bad answer about IIT Bombay." |
| 1:40 to 1:55 | The IIT Bombay question | "This one fooled it: the words exist in unrelated sentences, so it answered with a citation that didn't actually fit. A citation shows where text came from, not that it's relevant." |
| 1:55 to 2:10 | The write-up or GitHub page | "It uses only free tools, nothing personal goes into prompts, and a person approves changes before anything is published. The code, write-up and test results are on my GitHub. Thanks for watching." |

## After recording
- Watch it once. Check no key, email or personal tab is visible.
- Upload to YouTube as **Unlisted** (or Google Drive with link sharing) and paste the link into the README under "Project documentation".
- Do not commit the video file to GitHub, because it is large. Link to it instead.

# BCN video prompts

Prompts for the videos Banks approved on 2026-10-22. Paste one into Claude (Claude Code with this repo works best, because it can take real app screenshots). Each prompt works on its own.

---

## 1. Style prompt (use with any BCN video)

```
Make a motion-graphics video for Black Catalyst Network (BCN). Make two cuts: horizontal 1920x1080 and vertical 1080x1920.

Look:
- White background; a soft mint-to-blue wash for the product section.
- Font: Outfit. Big, tight kinetic text: 90-110px headlines, one idea per scene.
- BCN palette: blue #0579ac, navy #032742, light green #65bc46, dark green #1f7b44, gold #f2af32, brown #75441b. Highlight key words with a blue-to-green gradient.
- Real app screenshots inside a clean browser frame (rounded corners, soft shadow). Never mock up fake screens.

Motion (Apple-style, not plain CSS):
- Build it as an HTML page animated with GSAP on one seekable timeline, render frames with Playwright, encode with ffmpeg.
- Spring easing: things overshoot slightly and settle. Shrinking shapes glide in without overshoot.
- Morphing transitions: one shape reshapes from scene to scene instead of cutting (dot -> ring -> logo, text card -> browser window, window -> number badge).
- Overlap scenes: the next one starts while the last is leaving. Text arrives with a soft blur. The cursor moves on a slight curve with light motion blur, and each click shows a ripple.

Sound: click sounds, soft whooshes on each morph, small pops when things land, and a quiet background chord. No music track, no voiceover.

Rules:
- No figures, salaries or names Banks hasn't cleared. Community size is "3,000+". Never invent stats.
- Banks is the sole founder. Tunde, Lami (Olamide) and Joel are NCL co-hosts, not co-founders.
- Check preview frames of every scene in both cuts before the final render.
```

---

## 2. "3 features" launch film (about 60 seconds)

Add this after the style prompt:

```
Product: the BCN Career App (careers.blackcatalystnetwork.ca). Use a demo account and a fictional resume to capture real screens.

Script:
1. Typed: "Job hunting in Canada is broken." ("broken" in blue, with a quick glitch.)
2. "Especially when your experience comes from somewhere else."
3. "Too many questions." Question cards burst out around it: What is my job called here? / Which certificates count? / Will an ATS read my resume? / Which jobs fit me? / Where do I even start? / Is my experience enough? / What do I put on my resume? / Who is hiring? Then they get pulled into a single dot.
4. The dot grows into orbit rings: "Too many places to look." Pills orbit: Job boards, Group chats, LinkedIn, Spreadsheets, Online courses, Resume builders, Forums, Google searches. Everything spirals back into a green dot.
5. "But... What if one place showed you where you fit?"
6. The dot becomes a green square, then the BCN logo. "BCN Career App" assembles letter by letter. Tagline: "Find where you fit in Canada."
7. 01 "Upload your resume." Sub: "No resume yet? Answer a few questions instead." Browser demo: the resume attaches, the cursor clicks Analyze, the skills step appears, then the cursor clicks See my matches.
8. "See your matches, with scores." Sub: "Plus the Canadian job titles to search for." The results page scrolls.
9. 02 "Skill not on your resume? Tick it." A match card: the cursor ticks two missing skills and clicks "I have these: update my score". The score bubble grows out of the card's percentage and counts from the old score to the new one.
10. 03 "Join the Talent Pool." Sub: "Free. We ask before sharing your profile for each role." The cursor ticks "Yes, include me".
11. End: logo, "Find where you fit in Canada.", "Free. Candidates never pay.", careers.blackcatalystnetwork.ca
```

---

## 3. "Our story" history video (about 48 seconds)

Add this after the style prompt:

```
A timeline video. A progress track along the bottom has stops: May 2022, Mar 2024, Mar 2025, Nov 2025, 2026, Today. Each scene folds into its dot, the dot fills, and the next dot grows into the next scene.

Script:
1. Intro: logo + "From a conversation to a community." Sub: "The Black Catalyst Network story". The logo folds into the first timeline dot.
2. May 2022: "It started with live conversations." Sub: "Nigerian Canadian Life: live audio Spaces on X about building a life and a career in Canada. Co-hosted by Banks, Tunde and Lami, later joined by Joel in July 2022." Visual: circles B (Banks), T (Tunde), L (Lami) pop in together; J (Joel) pops in a couple of seconds later, with no date under his circle. An audio waveform and a "LIVE on X Spaces" chip.
3. March 2024: "The conversation became a community." Sub: "Sector groups launched, so members could help each other by field." Pills: Tech careers, AML & legal, Customer success, Insurance & finance, Product marketing, UX/UI design. A "New member joined" chip appears twice.
4. March 2025: "Learning together, live." Sub: "Online sessions: webinars, bootcamps and resume coaching." A video-call grid with a "Live session" chip and a moving speaker highlight.
5. November 23, 2025: "Black Catalyst Network Inc." Sub: "BCN was formally incorporated in Calgary, Alberta." An incorporation card (no "founded by" stamp).
6. Now / 2026: "A certified Black business, with its own career app." Sub: "The free BCN Career App matches members to Canadian roles." An app card plus a "Certified Black Business, BEBC certificate #B8001" badge. (No year on the certification.)
7. Today: the last dot grows into a count climbing to "3,000+". "Black professionals and skilled newcomers across Canada." Sub: "Helping members land meaningful work in Canada, faster."
8. End: everything gathers into a green dot that becomes the logo. "Not new to this. New to here." blackcatalystnetwork.ca

Left out on purpose until Banks confirms: the placement count and X follower and listener numbers.
```

---

## 4. Short prompt for AI video tools (Veo, Sora, Runway, Kling)

These tools garble on-screen text, so generate the visuals with this prompt and add the exact words afterwards in CapCut.

```
Minimalist product launch film, pure white background, Apple-style motion graphics, soft shadows, spring physics with slight overshoot, morphing transitions where one rounded shape reshapes into the next element (dot to ring to logo, card to browser window). Green and blue accents (#1f7b44, #0579ac, #65bc46). Clean browser windows showing a career app with match scores and skill tags. No people, no faces, no stock footage, no dark theme, no clutter, no watermark.
```

# BCN video prompts

Prompts for the videos Banks approved on 2026-10-22 and 2026-10-23. Paste one into Claude (Claude Code with this repo works best, because it can take real app screenshots). Each prompt works on its own.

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

## 4. "The BCN Tee" lookbook (about 40 seconds)

Add this after the style prompt, and attach the lookbook PDF (Models_BCN_Tees.pdf):

```
Turn the attached BCN Tee lookbook PDF into a lookbook film. Pull each page's photos at full quality and keep each spread whole; don't slice the panels.
- Horizontal: the colourway name on the left, the photo spread in a rounded card on the right with a slow push-in.
- Vertical: the name on top, the spread filling the frame and panning across, so each model gets the frame in turn.

Script:
1. "Black Catalyst Network × Native Nature Goods", then "The BCN Tee."
2. Colourways, one scene each: White, Black, Green, Navy (close-up + back print), Cream (back print). Each scene starts as a dot in the tee's colour that grows into the photo card. A row of swatch dots shows which colour you're on.
3. The cream card swells to fill the screen behind "Not new to this. New to here."
4. "The collection": the group shot. "The back print": the big BCN backs.
5. End: the last card folds into the logo. "The BCN Tee", "Black Catalyst Network × Native Nature Goods", blackcatalystnetwork.ca.

Sound: the usual clicks, whooshes and pops, plus a soft heartbeat pulse. No price, "shop now" or store link until Banks confirms them.
```

---

## 9. "Who joins BCN" (about 55 seconds)

Add this after the style prompt:

```
Build a data story from data/member_survey.tsv (565 newer members) and the topic summary in context/community_groups_insights_2026-10.md. Each data scene has a text side and a mint panel; panels fold into a green dot and grow into the next panel. Show the source line under every data scene.

1. "Who joins BCN?" / "What 565 newer members told us when they signed up."
2. "Meet a typical new member." (a composite, not a real person): 67% mid-career (3 to 10 years), 78% in Ontario or Alberta, 55% in tech, finance or healthcare, 61% working but underemployed.
3. "Different careers. Same wall.": careers before Canada (from analysis/output/members_classified.csv, grouped into 9 fields) with each field's share and how many aren't yet working at their level (69 to 81%). Sub: "In every field, 7 to 8 in 10 aren't working at their level yet."
4. "Getting the interview.": barrier bars (getting interviews 27%, Canadian experience 21%, offers 18%, network 15%, switching careers 11%).
5. "Every kind of foot in the door.": wants bars, all the same colour (referrals 84%, events 61%, mentorship 56%, job board 47%, interview prep 46%, resumes 45%).
6. "What they ask each other." (sector groups, topics only, no counts): introductions and referrals; "Does anyone work at…?"; interview prep and online assessments; certifications worth getting; which roles fit their background.
7. "Where they're headed.": data, cybersecurity, project management, product management, cloud, IT service desk, business analyst.
8. End: "More than one way in. We'll help find yours." / "Join free, or tell us if you're hiring." / blackcatalystnetwork.ca
```

Banks's framing rule: never suggest a referral is the only way to get a job. Show referrals as one route among several, and don't use the asks-versus-offers ratio.

---

## 10. Cartoon ad series ("product benefit as physical comedy")

**The formula** (from the viral Hillary Cosmetics hairless-cat ad, 9.7M views):
1. Turn one product benefit into a short animated scene.
2. Tell it with exaggerated expressions and physical comedy, with no dialogue.
3. Finish with the product reveal.
4. Keep the same characters, and give them a new situation each episode.

**BCN rules for the series:** never suggest a referral is the only way in; never promise a job (the door opening means "come in and talk", not a hire); no real employer names or logos; any score shown in the app is a demo.

### Recurring characters (paste this at the top of every AI video prompt)

Keep "back home" generic (Banks, 2026-10-23): no country, city, flag or national passport colour, so the series speaks to every newcomer, not one nationality.

```
CHARACTERS (keep identical in every clip):
- THE NEWCOMER: a Black man in his early 30s, warm brown skin, short black hair, big expressive eyes, friendly face. Wears a plain BCN-green (#1f7b44) crew-neck t-shirt with a small white square on the chest, navy trousers, black shoes. In winter scenes he adds a red knitted scarf.
- THE BCN MEMBER: a Black woman in her early 30s, deep brown skin, hair in a high bun, small gold earrings, the same BCN-green t-shirt, dark trousers. Calm, kind, confident.
STYLE: Pixar-quality 3D animated short, soft cinematic lighting, shallow depth of field, exaggerated cartoon expressions and physical comedy. No dialogue, no spoken words, no subtitles, no on-screen text except the door signs described. No real company names or logos. Keep the characters' faces, clothes and proportions the same in every clip.
```

### Episode 1: "Every door" (Gemini / Veo script, five 8-second clips, about 40 seconds)

Generate each clip separately, pasting the character block above first, then join them in CapCut.

```
CLIP 1 - "Leaving back home" (8 s)
A sunny office somewhere warm, palm tree and blue sky through the window. The newcomer, beaming, places a signed resignation letter on his manager's desk with a little flourish, then pulls a passport and plane ticket from his pocket and does a joyful happy dance as confetti falls. Upbeat, bright, warm colours. Sound: cheerful plucked guitar, confetti pop.
```

```
CLIP 2 - "The flight" (8 s)
A clean animated travel map: a dotted line draws itself from a pin labelled "Home" across the ocean to a pin labelled "Canada" as a small cartoon plane flies along it. Then cut to a cold Canadian office hallway in winter: snow falling past the windows, the newcomer in his red scarf shivering, teeth chattering, then smiling hopefully at a row of three office doors with gold "HIRING" signs. Sound: plane whoosh, winter wind.
```

```
CLIP 3 - "Winter and spring" (8 s)
Winter: the newcomer knocks on the first door. A small hatch opens and a yellow sticky note slaps onto his forehead; he peels it off, deflated. The windows change to spring: rain on fresh green grass, scarf off. He slides his resume under the second door; it shoots straight back out and smacks him in the face, little cartoon stars circling his head. Sound: knock, slap, boing, light rain.
```

```
CLIP 4 - "Summer and fall" (8 s)
Summer: bright sun and birds outside the windows. Hopeful again, he reaches for the third door's handle; its sign flips from "HIRING" to "CLOSED" and a lock clicks. He slumps, a tiny grey rain cloud appearing over his head. The windows change to fall: orange leaves drifting down. The BCN member walks up, taps his shoulder and shows him a career app on her phone, smiling. His eyes go wide. Sound: birdsong, lock click, sad trombone, rustling leaves.
```

```
CLIP 5 - "The door opens" (8 s)
Close-up of the phone: a clean green-and-white career app scans his resume and a large circular match score fills up, then three green check marks appear. Back in the hallway his resume glows with a soft gold outline. The third door's sign flips to "COME IN" and the door swings open, warm golden light pouring out. He does a small happy hop with his arms up while the BCN member cheers. The light fills the frame to clean white (leave 2 seconds of white for the logo). Sound: rising chime, door creak, happy plucked guitar.
```

End card (add in CapCut over the white): BCN logo, "BCN Career App", "See where your experience fits in Canada.", "Free. Candidates never pay.", careers.blackcatalystnetwork.ca

### Episode 2: "The puzzle piece" (AI video prompt)

```
[Character sheet above]
The newcomer holds a big jigsaw piece labelled with his job title from back home and tries to push it into slots on a giant job board on the wall. It won't fit any slot: he twists it, sits on it, tries a hammer; the board wobbles. He checks his phone; the career app glows and hands him a new piece in a different shape (the Canadian title for the same job). He slots it in with a satisfying click and the board lights up green. He dusts his hands off, proud. End on white for the logo.
```

### Episode 3: "The skeptical uncle tries it" (the "hairless cat" twist)

```
[Character sheet above, plus THE UNCLE: a Black man in his 60s, grey hair, glasses, patterned shirt]
The uncle laughs at the newcomer for using a phone app to find work and waves it away. That night, alone in the dim living room, the uncle looks left and right, then secretly opens the same app on his phone with reading glasses on his nose. The match score fills up and his face lights up in disbelief, then pure joy; he does a little victory dance in his slippers and freezes when the newcomer switches on the light, catching him. Both burst out laughing. End on white for the logo.
```

### Making them in code instead (2D)

Episode 1 also exists as a 2D cartoon built in code (same story: back home, the flight, four seasons of closed doors, the BCN member, the app, the door opens): flat vector characters in BCN colours, spring motion, cartoon sound effects and a plucked tune that turns minor during the search; both cuts, 34 seconds. Ask Claude to "make Episode 2 of the BCN cartoon series in the same 2D style as Episode 1" to continue the series.

---

## Upgrades from the Opus 5.5 video collection

Techniques from the strongest motion prompts in github.com/yihui-dev/awesome-opus5-5-videos (MIT licence), reworded for BCN. Add any of these lines to the style prompt for a more polished cut.

**Structure the prompt in labelled blocks:** `<inputs>` (what to ask Banks for first: brand colours, screens, real data, formats, a song), `<direction>` (look and feel plus a banned list), `<structure>` (the scene order), `<build>` (how to code it) and `<export>` (render and checks).

```
- Every frame is a pure function of time inside seek(t): no CSS transitions, no timers, nothing carried between frames.
- Springs are closed-form, with a tiny overshoot at most. When a value changes target several times, add one spring per change.
- Content enters after its container starts morphing and leaves before the next morph, so text never overlaps.
- Put the two edges of a sliding indicator on different springs, so the leading edge stretches ahead.
- Zoom the camera so each moment fills the frame, and scale the cursor with it.
- Music: a royalty-free track around 120 BPM (for example from Mixkit). Measure the beat grid, start on a downbeat, make something happen on every beat, and place each click and pop on a beat.
- Before the full render, make a contact sheet with one frame per beat, then fix anything cramped or broken.
- Render at 60fps and blend 4 to 6 subframes per frame for real motion blur, then encode H.264, yuv420p.
- Make the last frame match the first, so the video loops cleanly on Instagram and TikTok.
- Banned: bouncy easing, particle bursts, glows, holds longer than 1 second, anything that looks like a template.
```

Note: our approved videos use short blur-ins and crossfades when a card hands over to a window. Keep them unless Banks wants the stricter "no crossfades" look.

---

## 5. Short prompt for AI video tools (Veo, Sora, Runway, Kling)

These tools garble on-screen text, so generate the visuals with this prompt and add the exact words afterwards in CapCut.

```
Minimalist product launch film, pure white background, Apple-style motion graphics, soft shadows, spring physics with slight overshoot, morphing transitions where one rounded shape reshapes into the next element (dot to ring to logo, card to browser window). Green and blue accents (#1f7b44, #0579ac, #65bc46). Clean browser windows showing a career app with match scores and skill tags. No people, no faces, no stock footage, no dark theme, no clutter, no watermark.
```

---

## 6. Infographic to animated explainer

Attach the infographic (for example a "How to use the BCN Career App" step-by-step), then add:

```
Turn this infographic into a polished motion-graphics video. Animate each section one at a time in a clear, logical order: headings, icons, numbers, pictures and descriptions arrive with smooth movement and clean transitions. Use subtle zooms and carefully timed reveals to guide the eye. Keep the original design, colours and information exactly as they are, and make the whole thing feel lively and professional. Make a horizontal and a vertical cut.
```

---

## 7. Chart to animated data visualisation

Attach the chart, then add:

```
Bring this chart to life with clean, professional data animation. Bars rise smoothly, lines draw themselves, data points appear in order, and numbers count up to their final values. Highlight the key insight with subtle emphasis, gentle camera moves and smooth transitions. Keep every value, label and source exactly as in the original. It should feel like a premium business presentation or a documentary data graphic. Make a horizontal and a vertical cut.
```

BCN rule: only use figures Banks has confirmed (for example "3,000+"), always show the source, and never invent or round up numbers.

---

## 8. Whiteboard explainer

```
Make a storyboard-style whiteboard animation that explains [topic]. Handwritten text and simple line drawings appear as a drawn hand writes them, one idea at a time, on a clean white board. Use BCN green (#1f7b44) for highlights. Make a horizontal and a vertical cut.
```

Tip from the creator: name the whiteboard/storyboard style outright, or the model guesses and you end up re-prompting. The Lemo-Opuscar toolkit below also has a ready-made `whiteboard` style.

---

## Reference toolkits

- **github.com/yihui-dev/awesome-opus5-5-videos** (MIT): 703 prompts for videos made with Claude Opus 5.5. The techniques worth borrowing are summarised in "Upgrades" above.
- **github.com/lemomo-ai/lemo-opuscar** (code MIT, demo films CC BY 4.0): a Claude Code toolkit with 59 film styles, original music scoring and optional narration. It can also save a custom style ("make a style your own"). The best fits for BCN are Living Screencast (app walkthroughs), Swiss Motion Graphics (closest to our approved look), Whiteboard, Data Storytelling, Silkscreen Poster (merch) and Constructivist Montage (history). To install it on a Mac:
  ```
  claude plugin marketplace add lemomo-ai/lemo-opuscar
  claude plugin install lemo-opuscar@lemolab
  ```
- **github.com/petergyang/video-short** (MIT): a skill that turns a raw talking-head recording into a vertical short. It transcribes the recording on your computer, cuts retakes and dead air, and adds word-for-word captions, motion-graphic cards, B-roll and optional music. It gives you a review page where you pause on any frame and leave notes for the next version. Good for Banks speaking to camera: community updates, webinar highlights, career tips.
  - Install: paste `Install the /video-short skill globally from https://github.com/petergyang/video-short` into Claude Code, then run `/video-short edit my video at [path/to/video.mp4]`. It needs about 1 GB of disk (ffmpeg, Python, Node and a local speech model).
  - BCN look: copy `marketing/video-short-style.json` to `~/.config/video-short/style.json`. It has a white background, navy caption boxes, green emphasis and light-green cards, and keeps the bundled Inter font. For Outfit, add `"font"`, `"title_font"` and `"body_font"` paths to an Outfit .woff2 file.
  - BCN rules: use our own footage, app screens and photos for B-roll. Only pull clips from the web when we have the rights, and never show member messages or employer names from the groups. The AI video and music step needs a paid Gemini key and is optional.
- **github.com/kajisho5/ffmpeg-skill** (MIT): a skill that edits filmed footage with local FFmpeg and then checks its own output. No cloud and no API keys. Use it once we film real footage, for example the live-action "I Eat Bad Days" short. It is not needed for our animated videos, which are built in code and put together with ffmpeg directly.
  - What it does: cuts and joins clips, removes silences, makes the vertical cut from a horizontal recording (or the other way round), burns in captions (including word-by-word highlight), evens out loudness for Instagram and TikTok, and checks the file before delivery.
  - How we use it: Banks sends the raw clips and Claude runs it in the session, so Banks installs nothing. On a computer with ffmpeg and Python, it runs with `npx ffmpeg-skill`.
  - BCN rules still apply: always make both cuts, keep captions to the approved script, and add no figures or names Banks hasn't cleared.

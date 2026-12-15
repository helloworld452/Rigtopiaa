Rigtopia landing page

index.html         Single file with the font and all images embedded. Upload this one file anywhere.
index-linked.html  Same page, loads images and font from the assets folder. Easier to edit. (Edit this one, then copy changes into index.html.)
assets/            logo.png (your logo, transparent background), rig.gif, rigs/ (six rigs), 04b03.ttf (font)
source/generate_rigs.py   Draws the six rigs. Needs Python and Pillow:  python3 generate_rigs.py OUTPUT_FOLDER

SETUP (near the bottom of the page, the first <script> block, in BOTH html files):
  LIKE_URL    link to your post (people click it to like). Full address starting with https://
  REPOST_URL  link to your post (people click it to repost)
  FOLLOW_URL  your X profile, e.g. https://x.com/yourhandle (also used by the footer X link)
  SUBMIT_URL  your Google Apps Script web app URL (ends in /exec). Entries go to the "Whitelist" tab of your sheet.
             Until this is set the form runs in preview mode and only saves in the visitor's browser.

NOTE: A website cannot see whether someone really liked or reposted. The form unlocks after the visitor opens each X link and ticks "I did it".
Check likes and reposts against your X post before finalising the list.

Background: animated pixel scene drawn by the script that starts with "Animated pixel background". It follows the scroll from sky to deep water and pauses for visitors who prefer reduced motion.
Music is generated in the browser by the script at the bottom of the page. No audio file needed.

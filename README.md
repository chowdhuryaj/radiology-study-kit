# Radiology Study Kit

Practice a blind read, explain what you saw, check the source, and turn a missed clue into tomorrow’s question.

**[Try the interactive walkthrough in your browser](https://chowdhuryaj.github.io/radiology-study-kit/)** — no download or sign-in needed.

[Download the complete study kit](https://github.com/chowdhuryaj/radiology-study-kit/releases/latest/download/Radiology-Study-Kit.zip) · [Download just the skill](https://github.com/chowdhuryaj/radiology-study-kit/releases/latest/download/radiology-study.zip)

## Start with a file or link

For a first session, choose **Copy without installing** on the walkthrough and paste into an approved chat with your resource. Use only material you are allowed to share with that assistant. For local-only processing, use a local environment. “Library only” restricts searches and cannot change how a cloud service processes files.

After the one-time setup below, attach a permitted teaching PDF, slide deck or image, or paste a public article link. Send **`$radiology-study`** in Codex or **Use radiology-study on this** in Claude. No form or separate prompt is required.

Give your read in your own words. The coach responds to the most important gap, waits for a revision, then checks the source and tests a variation. Say **hint**, **show me**, **next**, **misses** or **wrap**. To resume elsewhere, bring the wrap-up and original resource. No background tracking.

## Find a teaching image or article

1. Give your assistant access to a specific folder of permitted teaching material. Open it as your study project in Codex, select it in [Claude Cowork](https://support.claude.com/en/articles/13345190-get-started-with-claude-cowork), or use it as the working folder in [Gemini CLI](https://geminicli.com/docs/cli/skills/). If the app cannot read folders, attach a permitted file or use public sources. A pasted path alone cannot grant access.
2. Say **Use radiology-study. Find a CT example of pulmonary infarction in my teaching folder. If needed, find an open article. Show me the image before explaining it.**
3. Say **library only**, **web only**, or **both** to control the search. During a case, say **show me a comparison image** to keep your place.

The skill searches the selected material first. It checks the caption and actual panel before teaching from it. Public results include a figure or section link. If the image cannot be checked or reused, the coach should give viewing directions and state the limitation. The website generates instructions only. Folder access and browsing happen in your assistant.

The optional library helper searches text-layer PDFs, Markdown and text files. Standalone images are matched by filename only. A folder of scans may require manual review. Keep patient files and private records outside the selected folder. The helper runs locally. Your assistant's own data handling settings still apply.

### Optional local image tools

With Python and PyMuPDF available, the installed skill can locate candidate numbered cases followed by report pages, render individual embedded figures and mark a verified area after commitment. It does not upload the file. Other layouts, scans and image-only files require visual verification or a native viewer. Text-only assistants can guide you to the original page. The skill cannot give an assistant access it lacks.

## [Study my material](https://chowdhuryaj.github.io/radiology-study-kit/Radiology-Study-Kit/study.html)

1. Paste a public link, choose a PDF or slides, or describe a topic. Try the built-in chest X-ray example first.
2. Pick a guided lesson, visual study sheet, blind readout, interactive drill or Anki drafts.
3. Copy the prompt into an approved assistant. For files, **attach the permitted document separately**. The browser only checks the filename extension.

The page builds a prompt on your device. The selected assistant performs source review and lesson generation. Its access to files, images, websites and export tools determines the result. With the installed skill, you can also say “Study this using radiology-study” alongside your material.

## First session

1. Open the [walkthrough](https://chowdhuryaj.github.io/radiology-study-kit/) or extract the offline kit and open **START HERE.html**.
2. Select **Try the practice grid**. You can copy the coach instructions into your chat whenever you’re ready.
3. Follow the walkthrough to practice a teaching case. Open **Setup and resources.html** for books, app links and troubleshooting.

## Choose one setup

- **Any approved AI chat** — attach [Coach.txt](Radiology-Study-Kit/Coach.txt) or paste its contents into a fresh chat.
- **Claude** — upload the smaller **radiology-study.zip** via [Customize → Skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude). Leave this ZIP compressed.
- **Gemini CLI** — extract the skill ZIP into `~/.gemini/skills/` or `~/.agents/skills/` and ask “Use radiology-study.” Other Gemini interfaces may require the plain chat version.
- **Codex** — copy [radiology-study](radiology-study/) into your home directory under `.agents/skills/`. Start a fresh session and invoke `$radiology-study`. [Skill locations](https://developers.openai.com/codex/skills/)

Send this first message.

> Run the radiology-study demo. Ask one question and wait for my answer.

## Keep your own review history

Open the **Radiology Study** folder in the full release as an Obsidian vault. Start with **Start here.md**, then duplicate the session template. Anki is optional. The skill can draft a card for a missed distinction. You can also keep the question in your notes.

## Privacy and scope

For education only. Verify explanations against the original reference. Use teaching resources permitted for your assistant and your own summaries. Keep patient data, restricted questions and licensed material out of unapproved tools. No textbooks, clinical images, paid question banks, decks or private plugins are included.

The walkthrough uses the [Visual Explainer rendering kit](Radiology-Study-Kit/THIRD-PARTY-NOTICES.txt). The source is [first-session.src.html](first-session.src.html).

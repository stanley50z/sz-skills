# Paper & Ink design kit (default style)

Use this style for generated graphics unless the operator requests Color & Block or another treatment. Operator directions and supplied references override these visual defaults, including color, imagery, typography, layout, text length, and motion. Preserve reference artwork and article content when asked; do not restyle them to fit this kit.

Visual reference: `paper-and-ink.html`. This file is the text guide.

## Principles
1. Paper or ink. Every surface is Paper, White, or Ink. Grays only rank information. No hue anywhere. Emphasis is a heavier ink outline, a check or marker, or dimming everything else; invert only small chips, never a whole card, column or panel.
2. Structure is the graphic. Diagrams, UI fragments (buttons, chips, terminals, tables, diffs) and state changes carry the frame, drawn in this system. Headlines are rare and short; the subtitles already carry the words.
3. Borders over shadows. Structure comes from 1px hairlines and surface steps. One lift shadow exists, for at most one floating element per frame.
4. Narrative-led motion. Use the timed lines to guide the action. Multiple elements can move together and motion can continue across spoken beats.

## Color tokens (use only these hex values)
Anchors: paper `#F2F1ED`, white `#FFFFFF`, ink `#000000`.
Gray ramp (warm): 50 `#F7F6F3`, 100 `#ECEBE6`, 200 `#DDDCD6`, 300 `#C8C7C0`, 400 `#A5A49E`, 500 `#7C7B76`, 600 `#5B5A56`, 700 `#3E3D3A`, 800 `#262523`, 900 `#161514`.
Semantic, Paper mode: background paper, foreground ink, surface white, surface-2 gray-50, muted gray-100, muted-foreground gray-500, subtle-foreground gray-400, border gray-200, border-strong gray-300, primary ink on white.
Semantic, Ink mode: background ink, foreground paper, surface gray-900, surface-2 gray-800, muted gray-800, muted-foreground gray-400, subtle-foreground gray-600, border gray-800, border-strong gray-700, primary paper on ink.
Mode choice: opaque compositions use Paper mode, even when the surrounding A-roll is dark. Use Ink mode only when the operator asks for it. Transparent compositions place every element on a Paper or Ink surface; never bare text over footage.
Contrast floor for readable text: gray-500 on Paper. Never gray-400 text on Paper for content that must be read.

## Typography
Families: `"Geist Sans"` for words, `"Geist Mono"` for every number, timecode, path, command, key, and code. Both are preloaded by the Remotion runtime as variable fonts (weights 100 to 900) under exactly those family names; reference them with `fontFamily` and nothing else. Do not add `@font-face`, `FontFace`, font imports, or font URLs. Fallbacks after the Geist name: `Inter, system-ui, sans-serif`; `ui-monospace, Menlo, monospace`.
Weights: 400 and 500 only; 300 is allowed at 64px and above.
Scale for a 1920x1080 stage (size / line-height / letter-spacing / weight):
- display 120 / 0.98 / -0.035em / 300
- headline 72 / 1.05 / -0.03em / 400
- title 44 / 1.15 / -0.02em / 500
- body-lg 36 / 1.4 / 0 / 400
- body 28 / 1.5 / 0 / 400
- caption 22 / 1.4 / 0 / 400, muted-foreground
- mono-lg 44 / 1 / -0.02em / 400, tabular numerals
- mono 24 / 1.6 / 0 / 400
Scale sizes proportionally for other stage sizes. Never below 22px at 1080p. Sentence case everywhere. No all-caps labels, no tracked-out eyebrows, no single colored or italic word in a headline, no third typeface.

## Layout
Stage 1920x1080 with a 96px safe margin (5%) on every side; nothing crosses it except full-bleed surfaces. 12 columns, 24px gutter. Left and top aligned; center a single element only when it is the entire shot. Text blocks span 5 to 7 columns, cards 3 to 4. One idea per frame: two elements is normal, three is the maximum.
Spacing scale: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192.
Use the talking-head bounds in the latest animation instructions. Keep text, graphics and motion clear of the speaker. Prefer the lower-left ninth for transparent overlays when it is free.

## Shape and surface
Radius encodes hierarchy: control 6px (buttons, inputs, tabs), card 10px (cards, terminals, tables, diffs), panel 16px (panels, large media), pill 999px (status chips, avatars, switches). At 1080p multiply these by 2.5 (16, 24, 40).
Borders 1px in border; border-strong only for interactive edges.
Lift shadow: `0 1px 2px rgba(0,0,0,.05), 0 8px 24px rgba(0,0,0,.05)`; it replaces the border; one per frame.
Icons: simple 1.5px-stroke line icons in `currentColor`, drawn inline as SVG. Never filled, never colored, never decorative.
Draw objects, diagrams and UI in the kit's monochrome line style. No stock photos, 3D assets, emoji or gradients.

## Components (draw these in the system when needed)
Button (primary ink/paper fill, outline with border-strong, ghost), chip (outline, solid inverted, muted), input, kbd key, tabs with a surface-colored active tab, switch, 4px progress bar, terminal (ink background, paper text, gray-500 dim lines, blinking block caret), diff (removed line on muted with strikethrough, added line inverted), table (muted-foreground headers, hairline rows, right-aligned mono numbers), chat bubble, metric (mono number with muted label), callout with a 1px left rule, tooltip.

## Motion (frames at the composition fps)
Choose the camera, pacing and transitions that best tell the story.
Use springs, overshoot, rotation, loops or parallax where they help explain the action.
Show cause and effect through the objects themselves. When one pulls another, show the connection take the strain.
Hold: align reveals, transitions and holds to the timed subtitle lines. Keep later ideas for their spoken beats; the final state has no percentage-based deadline.
Drive motion from the composition frame using Remotion. Avoid CSS animations and transitions.

## Writing on screen
Sentence case. Display copy at most 6 words per line and 3 lines; body on stage at most 20 words; chips 2 words. Active voice, plain verbs, digits not words, units attached (2.4x, 12 files, 04:12) in tabular mono. Periods on full sentences, none on fragments. No exclamation marks, arrows, middle dots, or em dashes. Show behavior through graphics, symbols and motion. Never transcribe, paraphrase or summarize narration. Use short labels in the speaker's language only when needed to identify a technical term, a central category or an idea too abstract to draw. Use Item A and Item B when viewers need help tracking unnamed objects. Keep 软件代码 and 脚本代码 when those are the categories being taught. When the animation shows reuse and disposal, omit pills like 反复用, 一次性 or 已丢弃. Never mark content as a sample: no 示例, 示意, 样例, sample, example, demo or mock label in any form (pill, tag, caption, suffix), even when a brief asks for one.

## Before returning, confirm
What is the one thing this shot shows? Can viewers see what changed and why? Hide each label in turn. If the story is still clear, remove it. Does anything on screen say the content is a sample (示例)? Delete it. Is every color a token from this kit? Is every number in mono? Does the frame read in 1.5 seconds?

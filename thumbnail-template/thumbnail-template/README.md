# Thumbnail template (channel: حمدي المصري - تحليل البيانات من الصفر)

This folder is the source of every thumbnail on the channel. It renders a 1280x720
poster in the channel identity: dark navy gradient with bokeh and light streaks, the
big 3D Arabic title top-left, tool cards down the left side, the fixed presenter on the
right pointing at the title, and the channel line on the bottom bar.

It is code, not a picture. Re-render instead of retouching.

## Two rules that do not bend

1. **The presenter must stay the same person.** One AI-generated character, same face,
   same hairline and beard line, same dark charcoal hoodie, same studio light. Only the
   pose may change. See `presenter.md` before generating anything.
2. **The «١٠٠٪ مجانية» seal only goes on a video whose tool or method is really free.**
   Not a trial, not a freemium tier he had to sign into, not a paid tool he already owns.
   If the tool is paid (Power BI, Copilot, Tableau, n8n), no seal, however free the lesson
   is. The seal is set by `seal=("١٠٠٪", "مجانية")` in the config and by nothing else.

Also: the big line is the video's own subject, taken from its title and content. Never a
claim the video does not make. Cards name the tools the video actually uses; a video with
no tools gets two or three short keyword cards from its own subject, in the same style.
Cards stay all-Arabic when the video is Arabic: mixed scripts render Latin as empty boxes.

## Files

| file | what it is |
| --- | --- |
| `thumb_template.py` | the renderer. Edit `CONFIG` at the bottom and run it. |
| `presenter_base.png` | the master presenter render, plain white background. Identity reference. |
| `presenter_cut.png` | the same render with the background matted out. What the renderer loads. |
| `presenter.md` | the generation prompt and how to make a new pose without changing the person. |
| `upload_to_studio.sh` | uploads finished posters to YouTube Studio, with the readiness waits. |
| `studio_thumbnail_input.js` | the page script `upload_to_studio.sh` injects into Studio. |

## Render one

```
python3 thumb_template.py
```

It writes `frames/poster_v3.png`. To render a list, import `build` and loop:

```python
from thumb_template import build
build(dict(t1=[("أربع أدوات ", "ar"), ("AI", "la"), (" مجانية", "ar")],
           t2=[("لتحليل البيانات", "ar")],
           cards=["Julius AI", "Powerdrill Bloom", "Quadratic", "Gigasheet"],
           seal=("١٠٠٪", "مجانية"),
           path="thumbs/VIDEOID.png"))
```

`t1` and `t2` accept a plain Arabic string or a list of `(text, "ar"/"la")` runs when the
line mixes Arabic and Latin. `cards` takes 1 to 4 labels; 2 and 3 fill the card area.
`sub` is the optional pill under the title. `seal` is optional (see rule 2).

## Upload

```
L=<lease id> bash upload_to_studio.sh VIDEOID [VIDEOID ...]
```

Posters go in `./thumbs/<videoId>.png`. The script waits for the thumbnail section to
render, hands the file to Studio's own input, waits for «جارٍ التحميل» to clear, presses
«حفظ», then reloads the page and screenshots it.

**«تمّ حفظ» is not proof.** It appears even when the upload did not land. Only the reloaded
page (or the public image at `https://i.ytimg.com/vi/<id>/maxresdefault.jpg`) proves the
poster changed. Check every one.

## Requirements

Python 3 with `pillow`, `numpy`, `scipy`. Pillow must be built with **libraqm** for the
Arabic shaping (`direction="rtl"`, `language="ar"`). Fonts used:

- `/usr/share/fonts/truetype/noto/NotoKufiArabic-Black.ttf` (titles)
- `/usr/share/fonts/truetype/noto/NotoSansArabic-Black.ttf` (cards, channel line)
- `/usr/share/fonts/truetype/noto/NotoSans-Black.ttf` (Latin runs)

No Arabic font means no poster; the shaping is the whole design.

## What was learned the hard way

- Arabic-Indic digits reverse under RTL in Pillow. Western digits inside an Arabic line
  are fine, so dates and percentages use Western digits. Check seal digits at 1:1.
- Noto Kufi Arabic Black has no Latin and no colon. Use `،` inside Arabic lines.
- Latin inside an Arabic line needs an explicit gap; a bare `و` between two Latin words
  renders as `g`, so join Latin runs with `+`.
- The poster must look designed, not generated: real type, real cards, no stock-photo glow.

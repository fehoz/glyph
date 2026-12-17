# glyph
Type a sentence into glyph, pick a size, and flip through every font family that Tk can find on your machine.

## Why bother?

Picking a typeface from a name alone is a guessing game. System font menus show one line in a tiny size, and design tools are heavy when all you want is to see whether "Georgia" or "Palatino" looks better in the headline you are about to ship. glyph does one thing: you type a sentence, you pick a size, and you flip through the fonts on your machine until something feels right.

## A quick tour

Start it and the left column fills with every family reported by `tkinter.font.families()`, sorted without regard to case. Click one and the right side draws your sample text in it. Change the size spinner, tick Bold or Italic, or edit the sample box, and the preview redraws as you type.

Type in the filter box to narrow the list. Typing `mono` shows every family with those letters in the name, which is a fast way to find coding fonts. The count underneath tells you how many matched out of the total.

### Comparing

Found two candidates? Press Ctrl+Enter (or the button) to pin the selected family to the comparison stack. You can pin up to four, and the preview shows all of them stacked, each labelled in small grey type, so you can judge letter shapes at the same size. Whatever you click next is shown on top of the pinned ones without being pinned itself. "Clear compare" empties the stack.

### Favourites

Press Ctrl+D to mark the selected font. Favourites get an asterisk in the list, and the "Favourites only" box hides everything else. The list is written to disk straight away, so a crash cannot lose it.

## Install

glyph needs Python 3.8+ with the Tk bindings. On Debian or Ubuntu those come from a separate package:

```
sudo apt install python3-tk
```

Run from source:

```
python3 app.py
```

Or download `glyph.pyz` from the Releases page and run it directly:

```
python3 glyph.pyz
```

## Shortcuts

- Ctrl+F: focus the filter box
- Ctrl+D: add or remove the selected font from favourites
- Ctrl+Enter: add the selected font to the comparison stack

## Choosing well: a few habits

Preview at the size you will really use. A face that looks elegant at 72 points can turn muddy at 12, so set the spinner to your body-text size before judging anything. Then paste a paragraph from your actual document into the sample box rather than the default pangram, because real text has the capital letters, digits and punctuation that expose awkward shapes.

When two fonts look close, pin both and bump the size up to 48. Differences in the lowercase "a" and "g", the height of the x-letters, and the width of the spacing are far easier to spot when they are large. Switch back down afterwards to confirm the decision holds at reading size.

Keep a short favourites list. Ten fonts you have actually considered are more useful than the entire system menu, and the list survives restarts, so next month you can start from where you stopped.

## How the pieces fit

The left list is a plain Tk listbox fed by the filter, and the right pane is a read-only text widget. Each previewed family gets its own tag with its own font, which is how several fonts can sit in a single widget at once. The whole program is one file with no dependencies, so you can read it in a few minutes if you want to change something.

## Where things are saved

Favourites live in `favourites.json` inside `~/.config/glyph/` on Linux and macOS, or inside `%APPDATA%\glyph` on Windows. It is a plain sorted JSON list of family names, so you can edit it by hand or copy it to another computer. Sample text, size and the comparison stack are not remembered between runs.

## What it cannot do

Tk draws text with whatever the operating system provides, which sets the boundaries here.

- It lists installed families only. There is no way to preview a font file you have not installed.
- Weight is a two-way choice, normal or bold. Intermediate weights such as Light or Semibold are only reachable if the font publishes them as separate family names.
- If a family lacks a bold or italic face, the system may fake one or ignore the request, and glyph cannot tell you which happened.
- Ligatures, OpenType features and variable-font axes are not exposed.
- Colour fonts and emoji rendering depend on your Tk build and may show as blank boxes.
- Some platforms list hidden or duplicate names, and glyph shows them all rather than guess.

## Common questions

**Why is a font in the list but the preview looks like the default?** Some families are listed even though Tk cannot load them. The system silently substitutes a fallback.

**Does the filter match on the style too?** It matches on the family name only, because Tk reports families and not individual faces.

**How many fonts will I see?** Anywhere from a few dozen on a fresh Linux install to several hundred on a designer's Mac.

## Ideas for later

- Pin a custom string per font.
- Export the favourites as a CSS `font-family` stack.
- Dark background toggle for preview.
- Load a `.ttf` file temporarily where the platform allows it.

## Licence

MIT.

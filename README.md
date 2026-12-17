<p align="center"><img src="img/cover.png" alt="livery: a calm, dark interface that only speaks when it has something to say" width="100%"></p>

# livery

**livery** is a personal design system: dark first, calm, and quiet until something changes. It ships as design tokens in the [W3C DTCG](https://www.designtokens.org/tr/2025.10/format/) format, with ready-made CSS custom properties, GTK colours and a flat JSON file.

> Version 0.1 · draft. Values can still change before 1.0.

- [Philosophy](#philosophy)
- [Themes](#themes)
- [Colour](#colour)
- [Components](#components)
- [Install](#install)
- [Tokens](#tokens)
- [Build](#build)
- [Writing](#writing)
- [Accessibility](#accessibility)
- [License](#license)

## Philosophy

<img src="img/principles.png" alt="Four principles: Asphalt, Light is state, Colour is a flag, Racecraft" width="100%">

A calm interface that only speaks when it has something to say, and adapts to where it is.

1. **Asphalt.** A calm, matte, textured ground. Depth comes from light and shadow, never from coloured borders.
2. **Light is state.** Nothing glows for decoration. Lit means active, busy or alert, and it means the same in every component.
3. **Colour is a flag.** Red is critical, yellow is caution, green is ok, blue is a question or something new, purple is selection and focus. No signal, no colour.
4. **Racecraft.** Components adapt to the space and context they are in, and keep the same identity everywhere.

Motion exists only for a change of state: short and decisive, 330 ms on a single curve, `cubic-bezier(0.2, 0.9, 0.1, 1)`.

## Themes

<img src="img/themes.png" alt="The same panel in the Dark, Light, High contrast, Night and OLED themes" width="100%">

| Theme | Status | What it is |
|---|---|---|
| `dark` | default | Asphalt ground with grain, smooth panels. |
| `light` | ships | A calm mirror: chalk ground, lighter floating panels, darker flags of the same hue. |
| `high-contrast` | ships | Pure black, text at 7:1 or more, visible control edges, a 3 px focus ring. |
| `night` | variant | A warmer, dimmer dark for late hours. An amber point says it is on. |
| `oled` | variant | Pure black at rest, depth from a hairline instead of shadow. |

Every theme sets the same 35 semantic colours and nothing else. Space, type, motion, layers and sound are shared.

## Colour

<img src="img/signals.png" alt="Six signal colours and the neutral ramp" width="100%">

| Token | Dark | Job |
|---|---|---|
| `signal-critical` | `#F2462E` | something is wrong and needs you |
| `signal-caution` | `#F5C518` | check this before it gets worse |
| `signal-ok` | `#2FD67A` | done, safe, connected |
| `signal-ask` | `#3D8BFF` | new, or waiting for an answer |
| `signal-select` | `#A86BFF` | selected, and where focus is |
| `signal-night` | `#F2B84B` | night light is on, nothing else |

Neutrals run from asphalt `#0B0B0C` to chalk `#ECEAE4`. Names always describe the job (`signal-critical`), never the colour (`red`), outside the `base` layer.

## Components

<img src="img/components.png" alt="Buttons, switch, segmented control, field, list and toast in the dark theme" width="100%">

- One primary button per view. Primary is neutral (chalk on asphalt), never a flag colour.
- A lit row, field or control gets a 1.5 px ring in its signal colour; nothing fills with colour.
- Destructive actions use **hold to confirm**: the first press arms the button for 3 s, then you hold for 1.82 s while it fills. Undo stays for 5 s afterwards.
- Heights: 22 key, 28 dense, 32 default, 36 field, 44 touch.

## Install

Copy `dist/` into your project, or add this repository as a submodule.

```html
<link rel="stylesheet" href="dist/livery.css">
<html data-theme="dark">
```

```css
.card {
  background: var(--livery-bg-panel);
  color: var(--livery-text-primary);
  border-radius: var(--livery-radius-card);
  box-shadow: var(--livery-elevation-raised);
  font: var(--livery-type-body-pointer);
}
```

With no `data-theme` attribute, `livery.css` follows the system: `prefers-color-scheme: light` picks the light theme and `prefers-contrast: more` picks high contrast. `prefers-reduced-motion` sets the morph durations to 0 ms.

For GTK, import one theme file and use the named colours:

```css
@import url("dist/gtk/livery-dark.css");
window { background-color: @livery_bg_ground; color: @livery_text_primary; }
```

Fonts: [Geist and Geist Mono](https://vercel.com/font) (SIL Open Font License), not bundled.

## Tokens

Three layers. Components point to semantic tokens, semantic tokens point to primitives.

| Layer | File | Says | Example |
|---|---|---|---|
| Primitive | `tokens/primitives.json` | the raw value | `base.color.red`, `base.space.16` |
| Semantic | `tokens/semantic.json`, `tokens/themes/*.json` | the job | `bg.ground`, `signal.critical`, `duration.hold` |
| Component | `tokens/component.json` | where it is used | `button.primary.bg`, `focus.ring`, `data.1` |

Naming: `group.role.variant` in JSON, `--livery-group-role-variant` in CSS, `@livery_group_role_variant` in GTK.

<details>
<summary>What is in the semantic layer</summary>

| Group | Tokens |
|---|---|
| Colour | `bg.*` (ground, float, panel, group, control, hover, inverse, danger), `text.*`, `line.*`, `signal.*` |
| Space | chip 4, icon-label 8, controls 12, panel 16, group 24, section 40, page 72 |
| Radius | key 6, control-s 8, control 10, control-l 12, card 20, pill |
| Type | display, section, title, body, caption, label (mono), each with a pointer and a touch size |
| Elevation | none, raised, floating, overlay |
| Layer | base 0, raised 10, sticky 100, popover 1000, toast 2000, modal 3000, osd 4000, overlay 5000 |
| Duration | morph 330 ms, content-delay 120 ms, content-fade 200 ms, hold 1820 ms, armed 3000 ms, undo 5000 ms |
| Sound | arrive, critical, finished, unlock, plug-in, volume-step, volume-max, test, arm-reset |

</details>

Sounds are short synthesised tones between 250 and 600 Hz, mastered quiet (−24 LUFS). Each `sound.*` token holds a file path and its recipe in `$extensions.livery.synth` (wave, notes, loudness). Only a change of state makes a sound, and "system sounds" can always be switched off.

## Build

```sh
python3 build.py
```

No dependencies. Reads `tokens/`, writes `dist/`:

| File | For |
|---|---|
| `dist/livery.css` | the web: custom properties for all five themes |
| `dist/gtk/livery-<theme>.css` | GTK: `@define-color`, one file per theme |
| `dist/livery-gtk.css` | all GTK themes in one file, for reference |
| `dist/livery.json` | scripts and SVG generators: flat values per theme |

Any DTCG tool (Style Dictionary 5, Terrazzo, Tokens Studio) can read `tokens/` too.

## Writing

- English by default, Portuguese when asked. Left to right only.
- Interface copy is lowercase, except names. One sentence per message, no final full stop.
- Buttons say what happens ("save changes"), never "OK".
- The name is always **livery**, lowercase, even at the start of a sentence.

## Accessibility

- Text is 4.5:1 or more on every surface in every theme; high contrast is 7:1.
- A state is never shown by colour alone: it always has a point, a ring, an icon or words.
- Focus is always visible and looks the same everywhere (`signal-select`).
- Esc closes the top layer and never clears what you typed.
- Reduced motion is honoured; sound is a separate switch.

## License

Code and tokens: MIT. See [LICENSE](LICENSE).

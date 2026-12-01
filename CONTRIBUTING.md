# ℹ️ Introduction

> Feel free to ask for help on [the Discord server](https://discord.gg/F9RFqHN) if anything is unclear

Hi! I see you've decided to contribute. That's great and there are a few ways to do so:

If you know how to make cool icons but don't know how to work with [git](https://git-scm.com/), [GitHub](https://github.com), and other tech stuff, just read [Design Guidelines](#-design-guidelines) carefully, make some icons and submit them on our Discord in the [icon review channel](https://discord.com/channels/743783969216135198/743784395856412782).

If you don't know how to make icons but you are tech-savvy, you can help improve our CI/CD, add missing ComponentInfos, and do other things. Read [Contributing](#-contributing) for more info.

If you can handle tech and design stuff, then please read this guide completely.

If you don't know any of that but want to try to make icons, we can help with some advice on our Discord. There are many tools, instructions, and guides for them that it’s impossible to describe everything, so the only thing you can do is search for information on the Internet and try it out.

In short, the suggested skills are:

- Basic knowledge of [git](https://git-scm.com/) and/or [GitHub](https://github.com).
- Some experience with vector editors.
- A little bit of a design sense.

We'll be happy to see you participate!

# 📝 Design Guidelines

## General Tips

- Keep it simple: fewer details and small elements, because the end result will only be a small element on the users screens.
- Your icon doesn't have to be a 1:1 copy of the original; improve and simplify where possible but at the same time try to maintain a recognizable appearance.
- Avoid outlining, otherwise the icon will stand out from the general style.
- Make the icon free-form if you can — it helps keep Delta a little more diverse.
- You can search for app logos online (they're often found on official websites; avoid icons with non-free licenses) and adapt them. If the original icon is too complex, you can use another recognizable element (an item, a faction icon, etc.) — this applies to any complex icon, not just games.
- Be sure to double-check that icons are centered and aligned, sized and exported correctly.

## Icon Template

### Rules

- Canvas size must be 192x192px. The template from [Resources](#resources) is correctly configured, just download it and you should be good to go.
- The icon size does not exceed template dimensions. Check out [the visual explanation](./resources/templates/template_tutorial.svg).
- If the original logo is simple and doesn't fill most of the template as a shape (circle, square, etc.), keep the logo size between 73–80px.
- The rounded corners of squares and rectangles have a corner radius of 10px.
- The template must be properly centered on the canvas.

### Tips

- If you're having trouble deciding whether to use geometric or optical centering, you can discuss it on Discord. Mostly it depends on the icon, but optical centering is usually your choice.
- If you have any doubts about the design of your icon, you can also discuss it on Discord.

### Resources

> You can also check out the [Figma icon template](https://www.figma.com/design/02aiFRSLkikcw8mpBAnoDA/Delta-Icon-Template?m=auto&t=qyLH05AMDzZwAI2s-1), if you're using Figma.

<img src="./resources/templates/template.svg" width="177" height="177">

## Colors

### Rules

- Use <span>$\textcolor{#56595B}{\textsf{⬤}}$ <code>#56595B</code> <b>Davy's grey</b></span> as default black.

- Use <span>$\textcolor{#FF837D}{\textsf{⬤}}$ <code>#FF837D</code> <b>Coral pink</b></span> as default red and <span>$\textcolor{#BA6561}{\textsf{⬤}}$ <code>#BA6561</code> <b>Fuzzy Wuzzy</b></span> as default dark red. Shades of red are specifically for shading purposes and complex arrangements (if we're honest it's mostly complex anime / game icons overusing pink).

- Transparencies can be used as an overlay for additional shading. Please keep the use of them to a minimum. Try to get by with basic colors and greys as much as possible. If you do use transparency, it should be an overlay, never a background (the overall shape of the icon should not contain any semi-transparent areas).

- Gradients are more acceptable than transparencies, but the usage should still be kept to a sensible minimum (as noted above).

### Palette

<table>
  <thead>
    <tr>
    <th>Greys</th>
    <th>Basic</th>
    <th>Reds</th>
    <th>Skintones</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td valign="top">
        <p>$\textcolor{#FFFFFF}{\textsf{⬤}}$ <code>#FFFFFF</code> <i>White</i></p>
        <p>$\textcolor{#ECECEC}{\textsf{⬤}}$ <code>#ECECEC</code> <i>Isabelline</i></p>
        <p>$\textcolor{#D8D8D8}{\textsf{⬤}}$ <code>#D8D8D8</code> <i>Timberwolf</i></p>
        <p>$\textcolor{#D2D2D2}{\textsf{⬤}}$ <code>#D2D2D2</code> <i>Light gray</i></p>
        <p>$\textcolor{#CCCCCC}{\textsf{⬤}}$ <code>#CCCCCC</code> <i>Pastel gray</i></p>
        <p>$\textcolor{#B1B5BD}{\textsf{⬤}}$ <code>#B1B5BD</code> <i>Ash grey</i></p>
        <p>$\textcolor{#A0A5AF}{\textsf{⬤}}$ <code>#A0A5AF</code> <i>Dark gray</i></p>
        <p>$\textcolor{#979797}{\textsf{⬤}}$ <code>#979797</code> <i>Manatee</i></p>
        <p>$\textcolor{#83868C}{\textsf{⬤}}$ <code>#83868C</code> <i>Taupe gray</i></p>
        <p>$\textcolor{#56595B}{\textsf{⬤}}$ <code>#56595B</code> <i>Davy's grey</i></p>
        <p>$\textcolor{#4A4A4A}{\textsf{⬤}}$ <code>#4A4A4A</code> <i>Quartz</i></p>
        <p>$\textcolor{#000000}{\textsf{⬤}}$ <code>#000000</code> <i>Black</i></p>
      </td>
      <td valign="top">
        <p>$\textcolor{#FFD6D4}{\textsf{⬤}}$ <code>#FFD6D4</code> <i>Pastel pink</i></p>
        <p>$\textcolor{#FF837D}{\textsf{⬤}}$ <code>#FF837D</code> <i>Coral pink</i></p>
        <p>$\textcolor{#BA6561}{\textsf{⬤}}$ <code>#BA6561</code> <i>Fuzzy Wuzzy</i></p>
        <p>$\textcolor{#D3B69A}{\textsf{⬤}}$ <code>#D3B69A</code> <i>Tan</i></p>
        <p>$\textcolor{#8E6F60}{\textsf{⬤}}$ <code>#8E6F60</code> <i>Shadow</i></p>
        <p>$\textcolor{#FCECDC}{\textsf{⬤}}$ <code>#FCECDC</code> <i>Antique white</i></p>
        <p>$\textcolor{#F8C18C}{\textsf{⬤}}$ <code>#F8C18C</code> <i>Pale gold</i></p>
        <p>$\textcolor{#FDF5D9}{\textsf{⬤}}$ <code>#FDF5D9</code> <i>Cornsilk</i></p>
        <p>$\textcolor{#F9DE81}{\textsf{⬤}}$ <code>#F9DE81</code> <i>Jasmine</i></p>
        <p>$\textcolor{#C39A54}{\textsf{⬤}}$ <code>#C39A54</code> <i>Camel</i></p>
        <p>$\textcolor{#E0F4E0}{\textsf{⬤}}$ <code>#E0F4E0</code> <i>Platinum</i></p>
        <p>$\textcolor{#98DC9A}{\textsf{⬤}}$ <code>#98DC9A</code> <i>Granny Smith Apple</i></p>
        <p>$\textcolor{#71A372}{\textsf{⬤}}$ <code>#71A372</code> <i>Asparagus</i></p>
        <p>$\textcolor{#96DFD3}{\textsf{⬤}}$ <code>#96DFD3</code> <i>Pale robin egg blue</i></p>
        <p>$\textcolor{#73ADA4}{\textsf{⬤}}$ <code>#73ADA4</code> <i>Cadet blue</i></p>
        <p>$\textcolor{#9ABEFF}{\textsf{⬤}}$ <code>#9ABEFF</code> <i>Baby blue eyes</i></p>
        <p>$\textcolor{#728DBE}{\textsf{⬤}}$ <code>#728DBE</code> <i>Dark pastel blue</i></p>
        <p>$\textcolor{#54688C}{\textsf{⬤}}$ <code>#54688C</code> <i>UCLA Blue</i></p>
        <p>$\textcolor{#ABABFF}{\textsf{⬤}}$ <code>#ABABFF</code> <i>Baby blue eyes</i></p>
        <p>$\textcolor{#BD9AFF}{\textsf{⬤}}$ <code>#BD9AFF</code> <i>Bright lavender</i></p>
        <p>$\textcolor{#8C72BD}{\textsf{⬤}}$ <code>#8C72BD</code> <i>Ube</i></p>
      </td>
      <td valign="top">
        <p>$\textcolor{#FFB0AC}{\textsf{⬤}}$ <code>#FFB0AC</code> <i>Melon</i></p>
        <p>$\textcolor{#F58F8A}{\textsf{⬤}}$ <code>#F58F8A</code> <i>Light coral</i></p>
        <p>$\textcolor{#F4806D}{\textsf{⬤}}$ <code>#F4806D</code> <i>Coral pink</i></p>
        <p>$\textcolor{#E85E5C}{\textsf{⬤}}$ <code>#E85E5C</code> <i>Terra cotta</i></p>
        <p>$\textcolor{#DC505E}{\textsf{⬤}}$ <code>#DC505E</code> <i>Dark terra cotta</i></p>
        <p>$\textcolor{#B02A3C}{\textsf{⬤}}$ <code>#B02A3C</code> <i>Deep carmine</i></p>
        <p>$\textcolor{#7A1B1C}{\textsf{⬤}}$ <code>#7A1B1C</code> <i>Falu red</i></p>
        <p>$\textcolor{#511119}{\textsf{⬤}}$ <code>#511119</code> <i>Dark scarlet</i></p>
      </td>
      <td valign="top">
        <p>$\textcolor{#F1E9E0}{\textsf{⬤}}$ <code>#F1E9E0</code> <i>Eggshell</i></p>
        <p>$\textcolor{#D6C8BA}{\textsf{⬤}}$ <code>#D6C8BA</code> <i>Pastel gray</i></p>
        <p>$\textcolor{#D4C6B8}{\textsf{⬤}}$ <code>#D4C6B8</code> <i>Pale silver</i></p>
        <p>$\textcolor{#D7D0B8}{\textsf{⬤}}$ <code>#D7D0B8</code> <i>Pastel gray</i></p>
        <p>$\textcolor{#E2C9B0}{\textsf{⬤}}$ <code>#E2C9B0</code> <i>Desert sand</i></p>
        <p>$\textcolor{#D4B79A}{\textsf{⬤}}$ <code>#D4B79A</code> <i>Tan</i></p>
        <p>$\textcolor{#BF9E73}{\textsf{⬤}}$ <code>#BF9E73</code> <i>Camel</i></p>
      </td>
    </tr>
  </tbody>
</table>

### Resources

#### Vector Palettes

- <details>
  <summary>Simplified Palette</summary>
  <br>
  <center><img src="./resources/palettes/palette_simplified.svg"></center>
</details>

- <details>
  <summary>Full Palette</summary>
  <br>
  <img src="./resources/palettes/palette.svg">
</details>

#### Vector Editors

- [Adobe Swatch Exchange Palette](./resources/palettes/palette.ase) (Illustrator)
- [GPL Palette](./resources/palettes/palette.gpl) (Inkscape, Karbon)

## Font

### Tips

- If the original icon consists of just one or two letters, you may trace that letter instead of using these fonts.
- Fonts can be a little tricky to align/center in different vector editors, which you can mitigate by either converting them to paths or in the case of Figma: the text box trim.
- You can use a custom font if it matches the font from the original icon very closely, for the rest use fonts from [Resources](#resources-2).

### Resources

- [Now](https://www.1001fonts.com/now-font.html?text=Delta%20Icons) — main Sans-serif font; Now Alt from the same family can be used for an alternate lowercase 'a' letter.
- [Aleo](https://www.1001fonts.com/aleo-font.html?text=Delta%20Icons) — when Serifs are needed.

# 📥 Contributing

## Overview

### Key Terms

- **Icon images** — your exported PNG/SVG icons.
- **ComponentInfo** — an app identifier (e.g. `com.example/com.example.MainActivity`) that launchers use to match an installed app to its icon in the icon pack. You can use these tools to get ComponentInfos from your installed apps:

  - [Icon Pusher](https://iconpusher.com/) by [V01D](https://v01d.uk)
  - [Icon Request](https://github.com/Kaiserdragon2/IconRequest/releases) by [Kaiserdragon2](https://github.com/Kaiserdragon2)

- **Drawable name** — an internal name of an icon (e.g. `app_name`). It's used to include an icon image to the icon pack, and in combo with ComponentInfo(s) it links the icon with the target app. The drawable name must be in alphanumeric lowercase with underscores only and icon image names must match the drawable name exactly (e.g. `new_icon.png` and `new_icon.svg`).
- **Standalone icon** — an icon that isn't linked to any app. They can be non-app icons like `adobe`, or folder icons and be used for web shortcuts, app folders, etc. Users can select them via their launcher if it supports that feature.
- **Alternative icon** — an alternative version of an app icon. Mainly used when the app rebrands: the old icon becomes an alternative (e.g. `app_name_alt_1`), and a new icon takes its place. However, you can create alternative icons for any app without linking them to any ComponentInfo, and they will be standalone. Users can select them via their launcher if it supports that feature.
- **Categories** — categories within [`app/src/main/assets/drawable.xml`](./app/src/main/assets/drawable.xml) to organize icons. Description of categories:

  - `New` — new icons for the current release. If [manually](#manual) adding icons, you must also add the entry to this category.
  - `Alts` — alternative icons.
  - `Calendar` — calendar icons.
  - `Folders` — folder icons.
  - `Google` — Google apps (Chrome, YouTube, etc.).
  - `System` — system icons (Camera, Contacts, Settings, etc.).
  - `#` — icons whose name starts with a number (e.g. `_2048`). If [manually](#manual) adding icons, drawable names that begin with a number must have a leading underscore and be placed in this category.
  - `A–Z` — everything else, sorted by the first letter of the drawable name.

### Rules

- Keep [LF](https://en.wikipedia.org/wiki/Newline) line endings in edited files. Git has a setting for this.

### Notes for Contributors

Want to help close user requests? Check [`contribs/requests.yml`](./contribs/requests.yml) — it contains all pending icon requests and is updated periodically.

If you wish, you can add yourself to [`app/src/main/res/xml/contributors.xml`](./app/src/main/res/xml/contributors.xml) to shine in the app's contributors section!

## Adding / Managing Icons

Your new app icon will have two important identifiers:

- `icon_name` (and derivatives of it) will be used as a drawable name
- `com.example/com.example.MainActivity` (and derivatives of it) will be used as a ComponentInfo

<details>
  <summary>Example</summary>
  You have an app called "Delta Icon Delivery". A sensible name for your drawable would be <code>delta_icon_delivery</code>. The component info would be dictated by the app itself and be akin to something like <code>com.delta.delivery/com.delta.delivery.Actvities.MainActivity</code>.
</details>

So, you made an icon then exported it as `new_icon.png` and `new_icon.svg`. Now you needto select which way to manage icons. Here are two ways:

- [**Automatic**](#automatic) — an automatic and declarative way of managing icons via the file [`contribs/icons.yml`](./contribs/icons.yml) in the repo, processed by scripts and GitHub Actions. This is the recommended approach.
- [**Manual**](#manual) — this is how icons were managed before [**Automatic**](#automatic) was implemented. Directly editing XMLs and placing icon images into the appropriate directories. More control, but also more prone to errors. Try to avoid it unless [**Automatic**](#automatic) can't handle what you need.

### Automatic

This is an automatic and declarative method of managing icons via [`contribs/icons.yml`](./contribs/icons.yml), driven by scripts and GitHub Actions.

Place your icon images (the `new_icon.png` and `new_icon.svg` files both) in the [`contribs/icons`](./contribs/icons) directory and add an entry in the following format to [`contribs/icons.yml`](./contribs/icons.yml):

```yaml
new_icon: com.example/com.example.MainActivity
```

And that's all. This is the easiest and most common method for adding a new icon and linking it to an app. [`contribs/icons.yml`](./contribs/icons.yml) will be processed by scripts and cleared automatically every release.

That entry can be extended with more options, for example:

```yaml
new_icon:
  action: rewrite
  category: google
  compinfo:
    - com.example/com.example.MainActivity
    - com.example/com.example.SplashActivity
```

Check [Options](#options) below to get an explanation of each option and [Examples](#examples) for more examples.

#### Options

- `action` — describes what to do with the icon. It can take one of the following values:

  - `add` — add a new icon. This is the default action if the option is not explicitly set.
  - `rewrite` — overwrite icon images of an existing icon with new ones from [`contribs/icons`](./contribs/icons).
  - `rebrand` — move an existing icon to `alt_x` (`x` will be automatically calculated), add a new icon and use it as the main one. If you pass any ComponentInfo, existing ComponentInfos will be attached to `alt_x` (for backward compatibility with older versions of the app), otherwise `alt_x` will be a standalone alternative icon.
  - `remove` — remove an existing icon.
  - `rename > name` — rename an existing icon (where `name` is a new name of the existing icon).
  - `move > category` — move an existing icon to a different category (where `category` is the category name).

- `category` — overrides the automatic category assignment, e.g. if you want to assign a Google app icon to the Google category. If not set, the category is assigned based on the following logic:

  - if the drawable name starts with `_[0-9]` (e.g. `_2048`), the category will be `#`
  - if the drawable name ends with `_alt_[0-9]+` (e.g. `telegram_alt_23`), the category will be `Alts`
  - else the category will be `A–Z` based on the first letter of the drawable name

- `compinfo` — a list of ComponentInfos to link to the current icon. It can be a string or a list (see more in [Examples](#examples)).

#### Examples
```yaml
# a new icon with a single ComponentInfo
# without adding icon images it will only link a ComponentInfo with new_icon
new_icon: com.example/com.example.MainActivity
# or with multiple ComponentInfos
new_icon:
  - com.example/com.example.MainActivity
  - com.example/com.example.SplashActivity

# new alternative icons
# will be automatically assigned to Alts category
new_icon_alt_1: com.example/com.example.MainActivity
new_icon_alt_2: com.example/com.example.SplashActivity
# or new standalone alternative icons
new_icon_alt_1: {}
new_icon_alt_2: {}
# if you're not sure if there's no alts with these names, you can use this:
#   _alt_x<N> will be automatically resolved to the next available alt number, e.g.:
#     new_icon_alt_x1 > new_icon_alt_4 (if _alt_1, _alt_2, _alt_3 exist)
#   use different numbers after x to add multiple alts in one file
new_icon_alt_x1: com.example/com.example.MainActivity
new_icon_alt_x2: com.example/com.example.SplashActivity
new_icon_alt_x3: {}
new_icon_alt_x4: {}

# a new standalone icon
new_icon: {}

# add a new Google app icon to Google category
google_app:
  category: google

# rewrite the icons of an existing icons without touching XMLs
# existing_icons.png and existing_icon.svg must be in contribs/icons
existing_icon:
  action: rewrite

# rebrand an existing icon and make the previous icon a standalone alternative icon \
# as existing_icon_alt_x (x will be automatically calculated)
existing_icon:
  action: rebrand

# rebrand an existing icon with attaching previous ComponentInfos \
# to a existing_icon_alt_x (x will be automatically calculated)
existing_icon:
  action: rebrand
  compinfos:
    - com.example/com.example.MainActivity

# rename an existing icon
# will be automatically moved to the appropriate category
existing_icon:
  action: rename > new_icon

# move an existing icon to a different category, e.g. google
existing_icon:
  action: move > google

# remove an existing icon from XMLs and image directories
existing_icon:
  action: remove

```

### Manual

This is how icons were managed before [**Automatic**](#automatic) was implemented. Avoid it unless [**Automatic**](#automatic) can't handle what you need.

There are two `drawable.xml` and two `appfilter.xml` files to edit (stored in [`app/src/main/assets`](./app/src/main/assets) and [`app/src/main/res/xml`](./app/src/main/res/xml)). It's better to edit the XMLs in [`app/src/main/assets`](./app/src/main/assets), then copy them to [`app/src/main/res/xml`](./app/src/main/res/xml) to keep all files identical. You can do it however you want (e.g. editing all files at the same time), just keep them identical.

#### Adding a new icon

1. Add `new_icon.svg` to [`resources/vectors`](./resources/vectors) directory.

2. Add `new_icon.png` to [`app/src/main/res/drawable-nodpi`](./app/src/main/res/drawable-nodpi) directory.

3. Append the line `<item drawable="new_icon" />` to both the `New` and the appropriate letter category in [`app/src/main/assets/drawable.xml`](./app/src/main/assets/drawable.xml). Here's how it should look:

    ```xml
    <!-- lines omitted -->
    <category title="New" />
    <!-- lines omitted -->
    <item drawable="latest_entry" />
    <item drawable="new_icon" />

    <category title="Alts" />
    <!-- lines omitted -->

    <category title="N" />
    <!-- lines omitted -->
    <item drawable="latest_entry" />
    <item drawable="new_icon" />

    <category title="O" />
    <!-- lines omitted -->
    ```

4. Append the line `<item component="ComponentInfo{com.example/com.example.MainActivity}" drawable="new_icon" />` to [`app/src/main/assets/appfilter.xml`](./app/src/main/assets/appfilter.xml). Here's how it should look:

    ```xml
        <!-- lines omitted -->
        <item component="ComponentInfo{com.google/com.google.MainActivity}" drawable="latest_entry" />
        <item component="ComponentInfo{com.example/com.example.MainActivity}" drawable="new_icon" />
    </resources>
    <!-- end of file -->
    ```
5. Copy edited XMLs from [`app/src/main/assets`](./app/src/main/assets) to [`app/src/main/res/xml`](./app/src/main/res/xml).

6. Repeat the process for more icons.

#### Alternative Icons

If an existing icon has been rebranded, don't overwrite it with a new one — do the following:

> `old_icon` will be used as an existing drawable name.<br>
> `old_icon_alt_1` will be used as an alternative icon name for the existing drawable name.

1. Determine if alternative icons exist for the target app by checking `Alts` category in [`app/src/main/res/xml/drawable.xml`](./app/src/main/res/xml/drawable.xml). If no alternative icons exist, start numbering from `1` (e.g. `old_icon_alt_1`), otherwise continue numbering based on the latest alternative icon number (e.g. `old_icon_alt_2`).

2. Rename `old_icon.svg` to `old_icon_alt_1.svg` in [`resources/vectors`](./resources/vectors) directory (if SVG is not found there, just skip this step).

3. Rename `old_icon.png` to `old_icon_alt_1.png` in [`app/src/main/res/drawable-nodpi`](./app/src/main/res/drawable-nodpi) directory.

4. Add `old_icon_alt_1` to `Alts` category and `old_icon` to `New` category in [`app/src/main/assets/drawable.xml`](./app/src/main/assets/drawable.xml).

5. If the ComponentInfo also changed after rebranding, replace `old_icon` with `old_icon_alt_1` in [`app/src/main/assets/appfilter.xml`](./app/src/main/assets/appfilter.xml) (the alternative icon will be linked with the old ComponentInfos for backward compatibility).

6. Copy edited XMLs from [`app/src/main/assets`](./app/src/main/assets) to [`app/src/main/res/xml`](./app/src/main/res/xml).

#### Other Manipulations

The rest of the things are more or less obvious like moving drawable names between categories, renaming, etc. Just ask for help in Discord if something isn't clear.

# 🏗️ Build

## Docker

Run `docker compose run --rm --build delta-build` from the repository root. The build processes pending icons from `contribs/` inside the container and saves the APK to `out/delta-foss-<unixtime>.apk`.

## GitHub Actions

In your fork, enable Actions if prompted. Open **Actions → Builder → Run workflow**, select your branch and the `foss` build type, then run it. Download `delta-foss-…` from **Artifacts** on the completed run and unzip it to get the APK.

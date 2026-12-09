# Staging Plan - Native Block Theme and Elementor Necessity Test

**Purpose:** Test, on staging only, whether WordPress 7.2 with the Ipsum block theme, BetterDocs, WP Data Access and Essential Blocks can present the existing site well enough that Elementor is no longer necessary for most or all of the site.

## Ground rule

This is a **survival-and-replacement experiment, not a redesign**. Do not reproduce the Elementor site pixel-for-pixel. Start with the existing content, make as few changes as possible, and ask one question throughout:

> **What important capability would we actually lose without Elementor?**

Use three statuses during the first inspection:

- **GREEN** - survives and is usable.
- **AMBER** - content/function survives but presentation needs attention.
- **RED** - important functionality is genuinely lost.

---

# 1. Theme upgrade on staging

## 1.1 Establish the baseline

Before changing the staging theme:

- Confirm staging is a sufficiently current copy of live.
- Record the active theme and Elementor / Elementor Pro versions.
- Export the existing ACF configuration as JSON as the configuration baseline.
- Verify a staging backup.
- Check representative content before the theme change: Home, a feature-heavy individual Page, a representative ACF-driven Post, FAQ / Multiple KB, and one Single Docs page.

## 1.2 Activate Ipsum on staging only

Activate Ipsum properly on staging rather than relying on Theme Preview. Do not activate it on live.

## 1.3 First run: deliberately do almost nothing

Before customising Ipsum, inspect what survives naturally. Do **not** immediately:

- recreate Elementor headers or footers;
- chase the old site's exact widths or spacing;
- rebuild every failed widget;
- copy the current design;
- add CSS merely because something looks different.

A different appearance is not a failure. The first question is whether the content and function survive.

## 1.4 Only then establish a light global baseline

Where needed, use native Global Styles for genuinely site-wide presentation:

- content and wide widths;
- typography;
- H1-H6;
- colours and backgrounds;
- block spacing;
- restrained shadows where helpful.

Do not move presentation rules into the converter merely to reproduce theme styling. The converter should continue to express content semantics; WordPress should own presentation wherever practical.

---

# 2. First look - survival status

Make a first-pass inspection before rebuilding anything.

## Home

Check header, navigation, main content, images, links/buttons, footer and responsive behaviour. Ask whether WordPress can present a satisfactory homepage without Elementor, not whether Ipsum exactly reproduces the current homepage.

## Navigation

Check the existing hierarchy, nested menus, account links, desktop, tablet, mobile, keyboard and touch behaviour.

## Representative individual Page

Use a genuinely feature-heavy Page. Make a short list of what:

1. survives natively;
2. has a straightforward block replacement;
3. is genuinely Elementor-dependent.

Specialist widgets that cannot sensibly translate to blocks should be recorded, not immediately rebuilt.

## Responsive pass

For representative pages check desktop, tablet portrait/landscape and mobile. Rotation should not create clipping, horizontal overflow or unusable navigation.

---

# 3. Three priority content systems

These are the three decisions most likely to tell us whether Elementor remains necessary.

## 3A. Individual Pages - test them as individuals

Pages are not one uniform content system. Do not impose a single replacement pattern merely because Elementor currently renders them.

### Test

Choose several materially different Pages, including at least one feature-heavy example. For each, determine whether it can be handled satisfactorily by:

- Core blocks;
- an Ipsum template;
- a reusable Pattern;
- Essential Blocks for genuinely advanced behaviour.

### Success criterion

An individual Page passes if it can deliver its purpose cleanly without Elementor, even if its layout is not pixel-identical to live.

### Record

For every tested Page, record only: **GREEN / AMBER / RED**, plus the exact missing capability if one exists.

---

## 3B. Posts - preserve the ACF-driven architecture

**This may be the most important opportunity in the experiment.** The structured post data already exists independently of Elementor. Separate the questions of data ownership and presentation:

- **ACF owns the structured post data.**
- The theme/template determines how that data is presented.

### Test

Export the ACF configuration first, then select one representative ACF-driven travel Post. Do not redesign the ACF field model.

Test whether a native Single Post template can satisfactorily present the existing:

- title;
- featured image;
- body content;
- travel/location metadata;
- taxonomy information;
- galleries and images;
- other meaningful ACF fields already used by the post.

### Success criterion

If the structured ACF content survives and can be presented cleanly by the block-theme/template system, Elementor ceases to be the owner of the post architecture and becomes only one possible presentation layer.

That would be a materially stronger result than successfully replacing a handful of ordinary Pages.

---

## 3C. BetterDocs FAQ and documentation - likely ultimate survivor

BetterDocs is the strongest candidate for a native block-theme route because the current authoring/converter direction is already block-oriented, and the staging test can use BetterDocs' own templates rather than the current Elementor BetterDocs templates.

### Multiple KB / FAQ

Temporarily use the BetterDocs-native Multiple KB template on staging. Examine the available native layouts before designing a replacement. Test desktop, tablet and mobile.

### Single Docs

Use the native BetterDocs Single Docs template with a real complex/test document. Check the existing working components, including:

- Merpress;
- WP Data Access;
- Essential Blocks Slider;
- Image Comparison;
- Timeline;
- Filterable Gallery;
- generated/converter content where applicable.

### Docs archives

Inspect BetterDocs' native Docs Page, Docs Category, Docs Tag and other relevant templates before rebuilding their Elementor equivalents.

### Success criterion

BetterDocs passes if its native templates plus Global Styles and the existing block ecosystem provide a clean documentation experience without requiring Elementor templates.

If this succeeds, BetterDocs becomes the leading candidate for the first part of the site to become genuinely Elementor-independent.

---

# 4. Essential Blocks versus the Elementor ecosystem

Do not ask whether Essential Blocks can reproduce every Essential Addons or Unlimited Elements feature. Ask which **important site functions** still lack a satisfactory native/block solution.

The candidate lean stack to test is:

**WordPress Core + Ipsum + BetterDocs + Essential Blocks + WP Data Access + ACF**

Compare that with the functionality currently supplied by the Elementor-related layer. Retain Elementor only where the test identifies a specific capability that remains important and genuinely lacks a satisfactory replacement.

---

# 5. Decision record

At the end of the staging experiment, complete this small matrix.

| Area | Status | Native/block solution satisfactory? | Still needs Elementor? | Exact reason / missing capability |
|---|---|---|---|---|
| Home | | | | |
| Navigation / header / footer | | | | |
| Individual Pages | | | | |
| ACF-driven Posts | | | | |
| BetterDocs Multiple KB / FAQ | | | | |
| BetterDocs Single Docs | | | | |
| Galleries / media | | | | |
| Specialist widgets | | | | |

## Decision rule

Do not retain Elementor because the block version looks different. Retain Elementor only where staging demonstrates an important capability that the native/block stack cannot satisfactorily provide.

---

# Recommended order of work

1. Refresh and back up staging; export ACF JSON.
2. Capture the existing staging baseline.
3. Activate Ipsum on staging.
4. Conduct the untouched GREEN / AMBER / RED survival pass.
5. Apply only a light Global Styles baseline.
6. Test several individual Pages.
7. Test one representative ACF-driven Post without changing the ACF model.
8. Test BetterDocs using its native Multiple KB and Single Docs templates.
9. Review specialist widget gaps and Essential Blocks replacements.
10. Complete the decision matrix.
11. Only then consider Elementor/Elementor Pro/Essential Addons/Unlimited Elements licence and renewal implications.

## Expected value of the experiment

The staging test is successful even if Elementor is ultimately retained. Its purpose is to replace assumptions with evidence: identify which parts of the current site genuinely depend on Elementor, which merely happen to use it today, and which are now better served by WordPress's native block-theme architecture.

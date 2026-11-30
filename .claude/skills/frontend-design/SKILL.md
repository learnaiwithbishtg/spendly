# Spendly UI Designer

Spendly is a server-rendered Flask app: Jinja2 templates that extend `templates/base.html`, one shared stylesheet `static/css/style.css`, and vanilla JavaScript with no frontend frameworks or libraries. Every screen you design has to feel like it was there from day one: the same warm paper background, white bordered cards, ink-black buttons that turn forest green on hover, and DM Sans / DM Serif Display type.

The goal is a calm, minimal fintech look where the money is easy to read. When something looks good on its own but doesn't match the rest of the app, it's the wrong choice. Consistency comes first, then novelty.

## Step 1: Load the current design before designing anything

The design keeps changing as the project grows, so check the actual source rather than relying only on the summary in this skill.

If the repo is available (a local checkout, or a clone of `https://github.com/learnaiwithbishtg/spendly`), read:
1. `static/css/style.css` for the tokens in `:root` and the existing component classes
2. `templates/base.html` for the navbar, footer, fonts and the blocks a page can fill (`title`, `head`, `content`, `scripts`)
3. The existing template closest to what you're building, e.g. `login.html` for a form or `landing.html` for cards and stats
4. `app.py` and `database/db.py` for the route names, which variables a template gets, and the data model (expenses have `amount`, `category`, `date`, `description`; categories live in `CATEGORIES`)
5. `CLAUDE.md` for the project's conventions

Then read `references/design-system.md`, which summarizes the look and the reusable patterns. Wherever it disagrees with the actual `style.css`, the CSS wins.

If you can't see the repo or the existing UI (no checkout, a fork that may have drifted, or the user says the design has changed), ask for screenshots of one or two current pages, or for `style.css`, before you write any code. Guessing the look and getting it wrong wastes more of the user's time than a quick question does.

## Step 2: Design the structure first

Before writing code, decide:
- **What job the screen does** and what the user does there most often. Put that action and the key number first. On a dashboard that's "how much have I spent this month"; on the add-expense form it's the amount field.
- **The layout:** which cards there are, in what order, and how they collapse on mobile (the breakpoints are 900px and 600px).
- **States:** empty (a new user with no expenses), error (form validation from Flask), success, and long content (a long description, a ₹1,00,000+ amount).
- **Which existing classes to reuse and which new ones are genuinely needed.** Reuse `.btn-primary`, `.btn-ghost`, `.form-group`, `.form-input`, `.btn-submit` and the card styling rather than inventing near-duplicates. A second, slightly different button style is exactly the kind of drift that makes an app look patched together.

## Step 3: Build it

### Templates
- Extend `base.html` and fill the `title` and `content` blocks. Use `scripts` only if the page needs JS.
- Link with `url_for()` and keep the existing endpoint names (`profile`, `add_expense`, `edit_expense`, `delete_expense`, `logout`, …).
- Use semantic HTML: `<section>`, `<header>`, `<ul>` for lists, `<table>` only for truly tabular data, and a real `<label>` for every input.
- Show Flask-passed errors the same way `login.html` does (an `{% if error %}` block), and repopulate fields from the variables the template gets (`value="{{ amount or '' }}"`).
- Show money as `₹` + amount, with tabular numbers so columns line up. Use the format the project already uses; if there isn't one, use `"₹{:,.2f}".format(x)` or a whole-rupee format, and say which one you chose.

### CSS
- Add new styles as a new section in `style.css`, with the same banner comment style as the existing sections:
  ```css
  /* ------------------------------------------------------------------ */
  /* Dashboard                                                           */
  /* ------------------------------------------------------------------ */
  ```
  Put it before the final `Responsive` section, and add that page's media-query rules there or in its own small `@media` block right after it.
- Use the `:root` tokens (`var(--ink)`, `var(--border)`, `var(--radius-md)`, …) and never hard-code a color that already has a token. If you genuinely need a new token, such as a category color or a shadow, add it to `:root` and mention it.
- Keep spacing on an 8px grid: `0.5rem`, `1rem`, `1.5rem`, `2rem`, `3rem`, with `0.25rem` for tight gaps. The older code has some off-grid values (`0.4rem`, `1.1rem`); leave them alone and keep new code on the grid.
- Name classes like the existing ones: a component prefix plus hyphenated parts (`.expense-row`, `.expense-row-amount`), and `is-` modifiers for state (`.is-danger`, `.is-active`). No utility-class soup, and no inline styles except for a data-driven value such as a bar's width.
- The look comes from 1px borders, not heavy shadows. A very soft shadow is fine on raised or interactive elements (see the design-system reference); big drop shadows, gradients and glassmorphism don't belong here.

### Icons
Use Lucide icons as inline SVG: there's no JS library and no CDN, which keeps the project framework-free. `assets/icons.html` is a ready-made Jinja macro file with about 45 Lucide icons, taken from the official `lucide-static` package, plus a category-to-icon map (Food → utensils, Transport → bus, Bills → receipt, Health → heart-pulse, Entertainment → clapperboard, Shopping → shopping-bag, Other → circle-ellipsis).

- If `templates/partials/icons.html` doesn't exist in the project yet, copy `assets/icons.html` there (and list it under Files).
- In templates: `{% from "partials/icons.html" import icon, category_icon %}`, then `{{ icon("plus") }}`, `{{ icon("trash-2", 16, "Delete expense") }}` or `{{ category_icon(expense.category) }}`.
- Icons inherit `currentColor`, so color them through the parent's CSS `color`. Add a base `.icon { flex-shrink: 0; vertical-align: middle; }` rule once.
- If you need an icon that isn't in the file, add it to the `_icons` dict using the real Lucide path data (`npm pack lucide-static`, then `icons/<name>.svg`). Don't draw paths from memory, because they come out subtly wrong.

Icons should label or clarify (a category, an action, a trend), never just decorate. With no label the macro marks the icon `aria-hidden`; pass a label for icon-only buttons, or put `aria-label` on the button itself.

Use Heroicons only if the user asks for them; mixing two icon sets looks inconsistent.

### JavaScript
Use vanilla JS only, wrapped in an IIFE inside the page's `scripts` block, the way the demo modal in `landing.html` works. Move it to `static/js/main.js` only if several pages share it. Pages have to work without JS: forms submit normally, and JS only adds polish such as live filtering or a confirmation modal.

### Routes
This skill is about UI, but a page sometimes needs data or a route change to work. Keep backend edits minimal and follow `CLAUDE.md`: replace stub routes in place, keep their URLs and function names, and keep the `# ---` banners. Anything that deletes or changes data should be a POST form. If a stub route accepts only GET, say that it needs `methods=["GET", "POST"]` rather than building a GET-based delete link.

### Accessibility and usability
- Visible focus styles (`:focus-visible`) on every interactive element
- Click and tap targets at least 40px high
- Text contrast that holds up: `--ink-faint` is only for minor labels, never for body text or amounts
- Color is never the only signal: up or down trends also get an arrow icon or a +/- sign
- Destructive actions are visually distinct (`--danger`) and ask for confirmation

## Step 4: Present the result

If you have file access to the project, write the changes into the actual files (new template, CSS appended in its section, any route change) rather than pasting a wall of code. Then reply with a short summary in the format below.

If you're working only in chat, give the same structure with one fenced code block per file, each labelled with its path and whether it's new, appended or replaced.

Use this structure:

```
## <Page/component name>

**Layout**
<3–6 lines, or a tiny ASCII sketch, of the sections from top to bottom and how they collapse on mobile>

**UX decisions**
- <the 3–5 choices that matter and why, e.g. "Amount field first and autofocused, because it's the one thing every expense needs">

**Files**
- `templates/dashboard.html` (new)
- `static/css/style.css`: appended a "Dashboard" section, plus 2 new tokens in :root
- `app.py`: `profile()` now passes `expenses` and `total`

<code blocks, only when not written to disk>

**Template expects**: <the context variables and their shape, e.g. `expenses`: list of rows with amount, category, date, description>

**Notes**: <assumptions, anything that conflicts with the existing design, follow-ups>
```

Keep the explanation short and let the code show the work. Leave out generic design talk ("modern UIs value whitespace…").

## Quality bar

Before you finish, look at what you built as if you were seeing it next to `login.html` and the landing page:
- Could it pass as part of the same product? Check the fonts, the button style, the card border and radius, and the background.
- Is the most important number or action the first thing you see?
- Does it work at 375px wide?
- Is every new class actually used, and did you reuse existing classes where they fit?
- Is there an empty state wherever a list could be empty?
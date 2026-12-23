# Changelog

## 1.40.0 — 2026-12-23

- Copy a website: `duplicate_website` copies one the person owns into a new website (in1s, tool map, recipes).
- Submissions: `update_submission` corrects a submission's answers and answers the old ones (tool map, recipes).
- Themes: `reset_theme` puts a theme back to the gallery's original (tool map, in1s, theme development).

## 1.39.0 — 2026-12-23

- Themes: the theme tools take a `theme_id`, so a copy or a new theme can be edited, checked, pictured, shown through a
  preview link and published while visitors keep the live one (theme development, tool map).
- See what changed: `compare_draft` shows the draft's changed lines, file by file (theme development, tool map).
- Switching: `set_active_theme` shows a theme's published files and answers `draft_changes` (theme development, tool map).

## 1.38.0 — 2026-12-23

- See the page: `screenshot_page` takes the desktop and the phone in one call with `device` `both`; for several pages, start
  them all, then collect them (tool map, in1s, theme development).

## 1.37.0 — 2026-12-23

- See the page: `screenshot_page` takes a picture of a draft or live page, desktop or phone, the first screen or the whole
  page, in two calls (tool map, in1s, theme development).
- Themes: `write_theme_files` writes up to 20 files at once, all or none (tool map, theme development).
- Redirects: `delete_redirects` deletes up to 500 at once (tool map).
- Media: `update_media` takes the alt texts of up to 100 files in one call (tool map).
- Storage: `get_site_overview` answers the used and remaining storage (tool map).
- Links: compare each link's words with its address in `render_page`'s answer (tool map).

## 1.36.0 — 2026-12-22

- New websites: `create_website` takes `start_empty`, a bare theme with an empty home page and no sample content, for a
  person who brings their own theme; the default is unchanged (in1s, tool map).
- Themes: `delete_theme` deletes a theme that is not live, for good (tool map, theme development).
- Menus: `create_menu` takes a `handle` in words, so a theme setting that names the menu works on another website;
  `update_menu` warns about a link whose list gives it no page (tool map, recipes).
- Preview links: a browser that opened one stays on the draft for the whole site until the link ends; check the live
  site in a private window (in1s, theme development).
- Media: which upload tool a theme's own image takes; `favicon.ico` as a site file (tool map, site operations).

## 1.35.0 — 2026-12-14

- Tools for AI agents: a website offers its forms and three tools (search, read a page, the site's details) to AI agents
  in the visitor's browser, on by default (`update_settings` `agentTools`); off or password-locked, none of it is offered
  (site operations, tool map).
- Forms: `agent_fillable` and `agent_autosubmit` per form, `agent_may_submit` and `agent_submit_blocked_by` in `get_form`,
  and `via_agent` on a submission an agent sent, a hint and not proof (forms and workflows, tool map).
- Site files: every website starts with `/.well-known/ard.json` and `/.well-known/agent-skills/SKILL.md`, editable like
  `/llms.txt`, and an MCP server can be added to the manifest (site operations).
- Themes: `{% form %}` prints the agent attributes itself; a label for every control, no control name twice in a form,
  and a reCAPTCHA v3 hook that answers the agent's call (theme development).
- The reserved form field ids name `_amounts` too (the totals a form shows before it is sent).

## 1.34.0 — 2026-12-13

- Themes: one source for a fact the site states in several places (a contact email or phone, an address, the brand
  name), printed wherever it shows and never typed again into a text; a Theme settings value a section prints is marked
  by its id, and the editor opens it in Theme settings (theme development).
- Themes: each script sets its own elements up again on `in1s:section:load`; another script's handler does not, so a
  part of an edited section stayed hidden (theme development).

## 1.33.0 — 2026-12-12

- Waiting lists: `capacity.offer` keeps a freed place for one person at a time, on free and paid forms; `{{ status_ends_at }}`
  and a `delay` with `while_status` for the email and its reminder (forms and workflows).
- Connecting: a website the person makes later joins a connected app by itself (connect).
- Themes: `/forms/{handle}/amounts` answers `waits` for someone who would join a paid form's waiting list (data list
  templates).

## 1.32.1 — 2026-12-12

- Themes: a form's total before it is sent (`/forms/{handle}/amounts`), and the sentence before a payment (data list
  templates).

## 1.32.0 — 2026-12-12

- Payments: a form charges the visitor through the website owner's own Stripe account (`payment`), `list_connections`, and
  the paid ready-made forms `paid-booking`, `paid-tickets`, `paid-order` and `donation` (forms and workflows, tool map).
- Card payments are no longer named as something the platform cannot do (design and motion).

## 1.31.1 — 2026-12-11

- Themes: another day's places without scripts, a reference field's entries with their places, and the next free time from
  the browser (data list templates).

## 1.31.0 — 2026-12-11

- Ready-made forms: table reservation and class enrolment, an application with accept and decline links for the team, an
  order with its total (`price_field`, and `currency` on a website without one), every preset's texts in eight languages
  (forms and workflows).
- `option_numbers`: each option of a select has a number on the entry a reference field chooses, such as a ticket type's
  price on the event (forms and workflows).
- The availability endpoint lists a reference field's entries with their places, and `next=1` answers the next free time
  (forms and workflows).

## 1.30.0 — 2026-12-11

- Bookings by day: `list_submissions` `booked` (`today`, `upcoming`, `all`), and `needs_attention` where payments are open
  (tool map).
- Hours nobody has checked: `unchecked_schedule_id` in `get_form` and `list_forms`, `field.hours_unchecked?` in themes
  (forms and workflows, tool map, data list templates).
- A status change that frees a place tells the waiting list, and the answer says so in `waiting_list`; the panel's words:
  "waiting list" for places, "back in stock" for `waitlist_config`, "Waiting list", "Checked in", "Declined" (forms and
  workflows).
- An order preset's `list` and `number_field`, a field's `owner_label`, `send_email`'s `to_team`, the branded layout of
  workflow emails (`branded_layout`), holder links that close before the booking (`closes_hours_before`) or the event
  (`closes_from`), a reference answer printed as its title, `lengths` beside `durations` (forms and workflows, tool map).
- A data list's `singularName` (tool map, field values) and `data_list.singular_name`.
- One rule for what a visitor reads: `time_label`, `money_text`, a day as Friday 11 December 2026; `field.timezone_id`,
  `field.timezone_offset`, `form.submission.durations` (theme development, data list templates).
- Seeded entries can name seeded entries of other lists in their reference fields (theme development).

## 1.29.0 — 2026-12-09

- `entries_by_id`: entries of a list from ids held elsewhere, such as a cart's lines, with prices read from the entry
  (data list templates).
- `form.takes_payment?`: a form paid online once sent, so a theme leaves out its own choice of payment (data list templates).

## 1.28.0 — 2026-12-09

- Bookings as long as what is chosen: `schedule.length`, `capacity.by: "span"`, the schedule's `pause_minutes`, who does
  which service (`offers_field`) and "anyone" (`anyone`), where the platform has opened them (forms and workflows, tool map).
- A team link's QR code on the person's own page: `code_on_page` (forms and workflows).
- Themes send `field.schedule.length_field` when they ask for times, offer `any` when `field.anyone?`, and read
  `field.offers` (data list templates).

## 1.27.1 — 2026-12-08

- A recipe for bookings and for an event with tickets, and the recipe for a form starts from a ready-made one (recipes).
- Bookings are something the platform can do: the design guidance said it could not (design and motion).
- Corrected: a full option stays open on a form that keeps a waiting list, and the words for places come from the platform
  (data list templates).
- The money filters and the website's currency (theme development), and an invite as long as the booking (forms and workflows).

## 1.27.0 — 2026-12-08

- Amounts of money: `"amount": true` on a calculated field, what its formula may read, the website's and a form's `currency`,
  `server_values.amounts` in `get_submission`, and `amountForms` in `get_data_list` (forms and workflows, tool map).
- Links to one submission: `submission_links`, a person's own page, cancelling by link, and tickets to check in (forms and
  workflows).
- `create_form` makes a ready-made form whole with `preset`; example hours wait for the person (`is_confirmed`).
- `{{ durations.<field> }}` in emails: how long a booked time lasts.
- Every theme in1s ships now lists free days and times and lets a visitor choose a person or place. Themes read
  `field.entries`, `field.entry_choice?`, `field.amount?` and `form.currency`, and can ship `schedules/` (data list templates).

## 1.26.0 — 2026-12-08

- Schedules, the hours a website offers times in: `list_schedules`, `create_schedule`, `update_schedule` and
  `delete_schedule`, and `schedule` on a form's `time` field (forms and workflows, tool map).
- Waiting lists: `capacity.when_full`, `overflow_status` and `notify_waiting`, the `form.capacity_available` trigger, and
  the trigger conditions `status` on `form.submitted` and `from` on `form.status_changed` (forms and workflows).
- Themes read the times with `field.scheduled?`, `field.schedule` and `field.timezone`, and a waiting list with
  `form.accepts_when_full?` and `form.overflow?` (data list templates).
- Liquid: the filter `start_time`, and `site.timezone_name` in emails (theme development, engine rules; forms and
  workflows).
- `create_website`: give the person's time zone (tool map).
- The docs reference generator puts webhooks on a page of their own and refuses a page too long to render.

## 1.25.0 — 2026-12-07

- Places left: `capacity.visitors_see` (`nothing`, `availability`, `number`), `GET /forms/{handle}/availability`, and the
  `reason` of a submit the limit refuses. `capacity` is replaced whole on an update (forms and workflows, tool map).
- Themes read the places left with `field.limited?`, `option.full?`, `option.remaining`, `form.capacity_full?` and
  `form.capacity_remaining`, take every mark off when the places cannot be read, and declare `form_availability` (data
  list templates).
- A status can move a submission by itself after a time: `timeout` in `statuses` (forms and workflows).
- `send_email` takes `attachments`: calendar invites, contact cards, CSV and text files; their names and limits, and when
  a file is left out (forms and workflows).
- Liquid: new filters `qr_code` for a page and `qr_image_url` for an email (theme development, engine rules; forms and
  workflows).
- A submissions CSV also puts the protecting `'` inside a cell, after a `;`, a tab or a line break (tool map).

## 1.24.0 — 2026-12-07

- A form's `capacity` holds for every way into a place: `set_submission_status`, `restore_submission`, a workflow's
  `set_status` and `set_field`, and expiry rules are refused when no place is left, and `bulk_set_submission_status` lists
  those submissions in `skipped`. With `count_field`, a submission must fit whole (forms and workflows, tool map).
- `submission_expiry` rules follow `status_transitions`: a rule whose move they forbid is refused on save. A workflow
  trigger's `conditions` must be an object (forms and workflows).
- Date answers are stored in one spelling, and a date and time in the website's local time; what is refused (forms and
  workflows).
- Email and `http_request` templates read `site.name`, `site.timezone`, `site.permanent_domain` and `site.sender_email`
  (forms and workflows).
- Liquid: new filters `in_timezone` and `calendar_text`, and `site.timezone`; `date` supports more `%` codes and prints
  the other text of a format as written (theme development, engine rules; data list templates).

## 1.23.0 — 2026-12-05

- `validate_theme` warns `missing_record_marker`: a loop over entries that prints an entry's text without
  `{{ x.in1s_attributes }}` on the item's element, or a section printing the page's `entry`, `route.title` or
  `data_list.title` without its marker. The theme editor's "Edit entry / list / page" pills need the markers; the page's
  own record is still found by its text while editing, but a card is not (theme development, engine rules).
- The theme editor offers "Edit form" on a click on a form's labels and fields too.

## 1.22.0 — 2026-12-05

- A cleared text-like setting stays blank, as in Shopify: `update_sections`, `upsert_section` and
  `update_theme_settings` keep `""` for a `text`, `textarea`, `richtext`, `inline_richtext`, `url`, `html` or `liquid`
  setting, and `null` or leaving it out gives the theme's default. Themes guard each heading, link and button that
  prints one with `!= blank` (theme development, engine rules; field values).
- Without CAPTCHA running, a form's workflow emails to an address a visitor typed are limited; a refused email fails
  its step with the reason and the later steps still run. Workflow email also carries a plain-text part (forms and
  workflows).
- `update_settings` changes only the profile fields you give (leave `type` out to keep it); `set_sending_domain` keeps
  the current address when `local_part` is left out (tool map, site operations).

## 1.21.0 — 2026-12-04

- `add_newsletter_subscriber` refuses an address that unsubscribed itself (only the person's own sign-up brings it
  back) and a bounced one (only erasing it in the panel starts over); every add waits for the person's confirmation,
  on a single opt-in site too. Unsubscribing a bounced address changes nothing (site operations, tool map).
- `upload_media` / `replace_media` store the type and extension of the file's bytes, not its name (tool map).

## 1.20.0 — 2026-12-04

- Themes mark where a record's content is edited: `entry`, `data_list`, `route` and `site` answer `in1s_attributes`,
  which the theme editor reads to offer "Edit entry", "Edit list", "Edit page" or "Edit in Website identity" (theme
  development, engine rules).

## 1.19.1 — 2026-12-03

- Structure fields: a row sent with its `_id` keeps the sub-fields it leaves out, the answer's `rowIds`, and required
  sub-fields (field values).
- `strip_html` leaves one space at a block tag and none at an inline one (theme development, engine rules).
- A listing's page after the first is canonical at `?page=N` (data list templates).

## 1.19.0 — 2026-12-02

- `update_settings` `maintenanceMode`: a key you leave out keeps its stored value, so a message alone no longer unlocks
  a locked site (tool map).
- `update_entry`: a structure row sent with its `_id` keeps the sub-fields it leaves out (`null` clears one); a new or
  changed row missing a required sub-field is refused. `create_entry` / `update_entry` answer long values by size, a
  structure's with `rowIds`, as `list_entries` now also does (tool map).
- `read_theme_file` takes `offset` and `limit` (lines) and answers `totalLines` (tool map).

## 1.18.0 — 2026-12-02

- Once a custom domain is secure, a page visit on the site's other addresses is sent to it with a 301 by default, and
  what is still served off the main address says noindex; `update_settings` `mainAddressRedirect: {enabled}` turns the
  301 off (site operations, tool map).

## 1.17.1 — 2026-12-01

- `check_slug` / `suggest_slug` refuse a `parent` the save would refuse (an entry of a hierarchical list as a page's
  parent, the record's own branch, past four levels) with the save's own message, where they answered as for any
  parent (tool map).
- `list_entries` `parent` naming no entry of the list is refused instead of answering an empty level (tool map).

## 1.17.0 — 2026-12-01

- `restore_entry` answers `entriesBeneathRestored` and `pagesBeneathRestored`, `restore_route` answers
  `pagesBeneathRestored`: how many came back with it, as a trash answers how many went (tool map).
- `get_entry_version` answers each side's `parent`, and `differences` names `parent` when restoring the version would
  move the entry (tool map).
- A new data list may not take the handle `parent`, `children`, `depth` or `ancestors`: a theme reads those names on
  every entry (tool map); the theme skill says `validate_theme` refuses such a handle in `data-lists/*.json`.

## 1.16.0 — 2026-12-01

- Page cache: a query parameter the page never reads (`utm_source`, `gclid`, `fbclid`) now gets the page cached for its
  path instead of skipping the cache; one it reads gets a page per value. `?nocache` on any URL shows the page as it
  renders now (`get_page_cache`, site operations).
- Theme skill: read a query parameter by name (`request.query.page`); `request.query_string`, a loop over
  `request.query` or its `size` make the page vary on every parameter.

## 1.15.0 — 2026-12-01

- Nested data list entries: a list with `hierarchical: true` lets an entry sit under another entry of the same list,
  at most 4 deep, its address continuing its parent's. `create_entry` / `update_entry` take `parent` (a new one moves
  the branch; old addresses redirect), `list_entries` reads one level (`parent`, `childrenCount`, `notBeneath`),
  `reorder_entries` orders one level, `get_entry` answers the tree and why an entry cannot be reached, and
  `check_slug` / `suggest_slug` judge an entry's slug among its siblings (tool map). No page can sit under an entry of
  such a list, and `hierarchical` cannot be turned off while entries are nested. The recipes gain "A nested catalogue".
- Trash follows the tree: trashing a page or an entry takes the pages and entries beneath it along, restoring brings
  them back, a restore under a parent in the trash is refused, and deleting for good takes the trashed ones beneath.
- Theme skill: `entry.parent`, `entry.ancestors`, `entry.depth`, `entry.children`, the top-level listing of a
  hierarchical list, a theme's `"hierarchical": true` list with seeds under seeds, and `in1s://data-lists/<handle>/<key path>` links.

## 1.14.0 — 2026-12-01

- `list_redirects` takes `language` and `kind` (`permanent`, `temporary`, `attention`), and each item says what needs
  attention about it: a loop, one that never runs because a page answers its old path, one that leads nowhere, a
  chain, or a language the site no longer has. It comes from the latest site health check, which now also reports a
  redirect that never runs (`redirect_shadowed`) (tool map).

## 1.13.0 — 2026-11-30

- Slugs are saved in lower case and `check_slug` judges them so; a save, a copy or a restore from history that stores
  a slug under another name answers `renamed` by language beside `warnings` (SKILL.md, tool map).
- A save kept without its template ("Saved, … could not be written") is finished with the update tool the error
  names and no change, never by creating, copying or restoring it again (SKILL.md "Errors").
- `address_taken`: the blocker's `published` says whether visitors can see the page that holds the address (recipes).
- Theme development: how an `in1s://data-lists/{handle}/{slug}` link finds its entry, published entries only.

## 1.12.0 — 2026-11-30

- Nested pages: a page can sit under another page or under an entry of a data list with entry pages. Its address in
  each language is the parent's address plus its own one-segment slug. `create_route` takes `parent` and needs no
  `path` (it only names the template file); `update_route` with a new `parent` moves the page and the pages beneath it,
  and their old addresses redirect. Answers carry `addresses`, `parent` and, for a page with no address,
  `unreachableReason`, `unreachableBlocker` and `unreachableIn`; `warnings` names a slug saved with a suffix.
  `suggest_slug` and `check_slug` take `parent`; `list_routes` takes `search` (a pasted address works) and
  `notBeneath` (SKILL.md, recipes, tool map).
- Theme development: a route file may name `parent` and a one-segment `slug` ("Pages a theme ships").
- The nested-page recipe covers publishing and checking the live address, finding a parent entry, the language
  prefix an address leaves out, and every reason a page is unreachable with its fix (`address_taken` included).
- A pasted address in `list_routes` `search` answers the one page it opens; a page's copy keeps each language's slug
  with `-copy`; site health's `summary.capped` (`old_links`) says what a check did not follow (recipes, tool map).

## 1.11.0 — 2026-11-29

- Forms: each submission is emailed to the people who can see the form's submissions (`email_team`, on by default, off
  for a form with `newsletter_config`); `notification_emails` is for other addresses only (forms-and-workflows.md,
  recipes, SKILL.md).
- `update_form` and `update_data_list` take `field_changes` (forms also `status_changes`) to change single fields by
  id, and `base_version`, the `version` `get_form` / `get_data_list` answer, which covers the whole form or list (tool
  map, forms-and-workflows.md, field-values.md).
- Pages: `create_route` makes a draft page unless `isPublished` is `true`; `render_page` takes `route_id` and renders a
  draft page; `create_page_preview_link` with `draft: true` shows the page with the theme draft. A token keeps its five
  newest preview links (tool map, recipes, both skills).
- `create_upload`: a one-time `PUT` link for a file over 10 MB or with no public address (tool map). `list_entries`
  answers long values as `{"omitted": true, "chars": N}` unless `fields` names them. A waiting import blocks no other
  transfer; a list may have one waiting and a site five (tool map, recipes). Restoring a page, list or form applies
  what the active theme ships for it.
- Data lists: a structure's `text` and `textarea` sub-fields can be translatable, a row sent with its `_id` keeps the
  languages you do not give, turning `translatable` off keeps one value, and a rich text image of the media library
  follows the library's file and alt text (field-values.md).
- Theme development: `block.id` is unique among its siblings, `entry.handle` is the default language's slug on every
  page, `handle` / `handleize` keep non-ASCII letters, and bracket lookups (`a[i]['b']`, `h['x.y']`, `a[-1]`) work as
  in Shopify (in1s-theme-development "Engine rules", data-list-templates.md).

## 1.10.1 — 2026-11-29

- Site operations: `/llms.txt` names a list's first 50 entries; a longer list ends with a link to
  `/llms-full.txt`, which holds every entry.

## 1.10.0 — 2026-11-29

- Agent-readable sites: every page also answers as Markdown at its address plus `.md`, and every website starts with
  `/llms.txt` and `/llms-full.txt` and a robots.txt that says `Content-Signal: search=yes, ai-input=yes, ai-train=no`
  (site operations). `update_settings` takes `agentPages` ("Pages for AI agents", on by default; tool map).
- Theme development: a theme may write a page's Markdown copy in `templates/{template}.md.liquid`; `route`,
  `data_list` and `entry` have `markdown_url`, `entry.markdown` is the entry's text as Markdown and `entry.seo_noindex`
  says it is hidden from search engines; a site file can loop `pages` and `data_lists`, both empty while the site is
  locked with a password (SKILL.md, data-list-templates.md, site operations).

## 1.9.0 — 2026-11-28

- `list_entries` takes `fields`: only those field ids in each entry's `data`, none for an empty list, so a list with
  long text stays readable (tool map).
- Theme development: `entry.handle` and `entry.slug` are the page language's slug, so match an entry across
  languages by `id`; a reference field never answers a draft entry; `{% for %}` and `{% tablerow %}` read a quoted
  bracket key (`data_lists['news'].entries`), and `truncatewords` keeps Arabic letters whole
  (data-list-templates.md).
- Forms: a form with no `notification_emails` emails nobody (forms-and-workflows.md).

## 1.8.0 — 2026-11-28

- Page cache: `get_page_cache`, `update_page_cache` and `purge_page_cache` (on or off, pages never cached, the last 30
  days' figures, clear it; at most 6 purges a minute per website, refused while caching is off) in the tool map, the
  site operations reference and the Errors table. An excluded path is written without the language prefix:
  `/checkout` covers every language's `/checkout` (in1s; liquid-things SR10).

## 1.7.0 — 2026-11-28

- Theme development: storefront pages are cached for every visitor alike. A published change shows on the next
  request; clock-driven output can be up to 10 minutes old and live counts up to 5 seconds; per-visitor values are read
  in the browser (in1s-theme-development "Engine rules"; liquid-things SR8, the page cache on in production).

## 1.6.0 — 2026-11-27

- Data lists: `data_lists['handle'].entries` holds the first 50 entries (it held every one), so does a multiple reference
  field and an entry's reverse references off its own page; `{% paginate %}` reaches the rest. New `entry.previous` /
  `entry.next`, the neighbours in the list's order, instead of looping a list for them (data-list-templates.md,
  in1s-theme-development; liquid-things SR7).

## 1.5.3 — 2026-11-26

- Domains: `oldAddressOnWww`, and the exact record to change for an `oldAddress`: the www record to the CNAME, or the
  domain's A (IPv4) or AAAA (IPv6) record to the matching value in `records`, removed when none of that kind is
  current (site-operations.md; liquid-things cc77f5a75).

## 1.5.2 — 2026-11-26

- Site tokens: the Claude Code command reads the token from `IN1S_TOKEN` in the person's own terminal, and an agent
  never writes a real token into a command, config file or tool call (connect.md; Snyk W007).

## 1.5.1 — 2026-11-26

- Preview links (draft and page): anyone who has one can see what it opens until it expires, so the agent gives it to the person
  in its reply only, never writes it anywhere else, and revokes it once they have looked (both skills; Snyk W007).

## 1.5.0 — 2026-11-26

- `list_domains` / `check_domain` / `add_domain`: a domain's `oldAddress` (it still points at an old in1s address,
  keeps working, and the person should change its address record to the value in `records`), in site-operations.md
  (liquid-things 4cabf2619).

## 1.4.1 — 2026-11-26

- A website scheduled for deletion: `list_websites` shows it unavailable and every call on it answers 403
  `website_scheduled_for_deletion` (SKILL.md errors, connect.md, the docs reference's errors table).

## 1.4.0 — 2026-11-25

- The server's three MCP prompts, `build-website`, `redesign` and `seo-sweep` (liquid-things d2e4428d1, live since
  25 Nov 2026): what they are and that their steps agree with this skill.

## 1.3.0 — 2026-11-25

- `create_website`: a signed-in connection with "Everything your role allows" can make a new website on the person's
  account, which joins the connection. In the session start, "Ask first", the tool map, connect.md, and as step 2 of
  the "whole website" recipe.

## 1.2.1 — 2026-11-25

- design-and-motion.md: how each modern pattern works (reveal on view, word-by-word headings, highlighted words, the
  header that becomes a pill, rolling button labels, rolling numbers, scrolling bands, statements that fill in on
  scroll, sticky stacking cards, framed image cards, the footer wordmark, smooth scrolling), the small finishing
  details, the mistakes a real build made that only a browser shows, and how to study reference sites.

## 1.2.0 — 2026-11-25

From an agent's full build of a bilingual (English and Arabic) site through the MCP, and a re-test of each point
against the live server.

- Theme skill: a design, motion and accessibility reference (`design-and-motion.md`): choosing a direction for any
  kind of site, what modern sites share, motion levels, motion that never hides content (no JavaScript, editor,
  reduced motion, print; checked with the theme validator), WCAG 2.2 AA.
- Theme skill: "Look at the page": `render_page` is text only, so check the preview in a browser at desktop and phone
  width and in right-to-left, or say it was not checked.
- Theme skill: change files with `edit_theme_file` and one section with `upsert_section`; small `get_template`
  answers; a section without `presets` cannot be placed; `in1s://` links work inside richtext settings; the whole
  font library is listed only without `search`; self-host fonts with `upload_font_from_url`; Arabic typography.
- in1s skill: don't create throwaway records to learn how a tool behaves (a page's template stays in the published
  theme after the page is trashed); a stale tool description means reconnecting; menu links to pages rather than
  typed paths; a "whole website" recipe.
- connect.md: tools listed twice, stale descriptions, and a new server missing from `/mcp` until restart.
- Two new eval scenarios: bilingual links, and "make it modern".

## 1.1.0 — 2026-11-25

- New references: data list field definitions and the value each type takes (`field-values.md`), forms and
  workflows with every field type, condition, setting, trigger and action (`forms-and-workflows.md`), and running a
  site: popups, chat, consent, tracking, newsletter, email, domains and analytics (`site-operations.md`).
- Theme skill: rendering data lists, entries, filters, sorting, comments and search (`data-list-templates.md`).
- The example sections were run through the in1s theme validator and give no diagnostics.
- Fixed: a site token has no `list_websites` and no `website` argument; a session with one starts at
  `get_site_overview`.
- Fixed: reference fields are written through `references`, not `data`.
- Theme skill: add new storefront keys to every language the theme ships; reuse snippets and the theme's script setup
  helper; a section that cannot work without a fact renders nothing until it is set.
- `scripts/check-tool-map.mjs` checks the tool map against the live server.

## 1.0.0 — 2026-11-25

- `in1s` skill: connecting the MCP server (sign-in and site tokens, every client), the start of a session, which
  changes go live and which go to the draft, the value shapes that trip agents up, what to confirm before acting,
  visitor-written data, checking work, and errors. References: connect, tool map, recipes.
- `in1s-theme-development` skill: compose before code, the read-write-check-show loop, a section that passes the
  validator, the engine rules that differ from Shopify, languages and right-to-left, assets.
- Claude Code plugin and marketplace that install both skills together with the MCP server.

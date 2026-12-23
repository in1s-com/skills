# in1s MCP tool map

Every tool the in1s MCP server can offer, grouped by job. A connection only lists the tools its access allows, so some
of these may be missing for a given website. Calling one that is missing returns an error that names the permission
it needs. With a signed-in connection, every tool except `list_websites` takes `website`, the id `list_websites`
returns. A site token is bound to one website: it has no `list_websites` and no `website` argument.

Legend: **live** = visitors see it at once · **draft** = goes to the theme draft · **gated** = also needs a token that
may publish · **irreversible** = cannot be undone from in1s.

## Start

| Tool | What it does |
|---|---|
| `list_websites` | Signed-in connections only. The websites you may work on: id, url, role, `permissions`, `may_publish`, `unavailable`. Call first. |
| `create_website` | Signed-in connections with "Everything your role allows" only. A new website on the person's own account (name, first language, contact email; optional subdomain, theme from `list_theme_gallery`, or `start_empty` for a bare theme with no sample content, `timezone`: give the person's, and ask when you do not know it, because bookings, invites and hours are read in it and the default is UTC), added to the connection with the same access. Counts toward the plan's websites; the subdomain is permanent. Ask first. **live** |
| `duplicate_website` | Offered like `create_website`, and only the website's owner may. Copies the whole website named into a new one on their account (`name`, optional `subdomain`, permanent) and adds it to the connection. Runs in the background: every call on the copy is refused until `list_websites` gives its `unavailable` as null; if that says the copy stopped, the owner tries again in the panel. Not copied: drafts, domains, members, submissions, subscribers, webhooks, CAPTCHA keys, payment connections; workflows arrive switched off. Ask first. **live** |
| `get_site_overview` | One website at a glance: languages, active theme, template names, data lists, forms, your permissions, and with media `edit` the owner's `storage` in bytes (used, limit, remaining; null without that permission), shared by all their websites. |
| `get_settings` / `update_settings` | Store details, languages, site SEO, maintenance mode (a key you leave out keeps its stored value: a message alone keeps the site locked), profile (only the fields you give change; leave `type` out to keep it), CAPTCHA, embedding, HSTS, Pages for AI agents (`agentPages`: each page's Markdown copy at `.md`), Tools for AI agents (`agentTools: {enabled}`: the forms and site-wide tools offered to AI agents in the visitor's browser, on by default), sending visitors to the main address (`mainAddressRedirect`, on by default). One section per call. **live** |
| `list_activity` | Who changed what, newest first. |

## Content: data lists and entries

| Tool | What it does |
|---|---|
| `list_data_lists` / `get_data_list` | Collections (posts, products, team…) with their fields, URL settings, SEO, `canTrash`, `singularName` (what one entry is called, null for none); from `get_data_list`, `amountForms` (forms that take a price from it); `hierarchical` (entries can sit under entries of the list) and, from `get_data_list`, `nestedEntriesCount`. |
| `create_data_list` / `update_data_list` | Make or change a collection. `singularName` ("Service" for "Services") names an entry's template in the theme editor. `fields` replaces the whole set; `field_changes` changes single fields by id. Pass `get_data_list`'s `version` as `base_version`. `hierarchical: true` lets entries sit under entries of the same list (4 deep); turning it on is refused while pages sit under the list's entries, turning it off while any entry sits under another (both count the trash); changing it changes no address. A new list may not take the handle `parent`, `children`, `depth` or `ancestors` (a theme reads those on every entry). **live** |
| `check_data_list_handle` / `suggest_data_list_handle` | Is a handle free / which one would it get. `parent`, `children`, `depth` and `ancestors` are never free; a name like "Parent" gets `parent-1`. |
| `trash_data_list` / `restore_data_list` | Trash (pages go offline) and bring back with its entries. A restore adds what the active theme ships for that handle; a theme switch or update leaves a trashed list in the trash. |
| `list_entries` / `get_entry` | Entries of one list; `data` is keyed by the list's field ids. `list_entries` answers long values (rich text, HTML, multi-line text, structure rows) as `{"omitted": true, "chars": N}`, structure rows with `rowIds`: name the field ids you need in `fields` (`[]` for none) for their full values, or read the entry with `get_entry`. In a hierarchical list: `list_entries` `parent` (`"top"` or an entry id) reads one level in its own order (an id that is no entry of the list is refused, on `parent`; a trashed entry's level reads), each row with `childrenCount`, and `notBeneath` leaves an entry and its branch out (the valid new parents); `search` reaches every level. `get_entry` answers `parent`, `depth`, `addresses`, `url`, `unreachableReason` / `unreachableBlocker` / `unreachableIn`, `entriesBeneathCount` and `pagesBeneathCount`. |
| `create_entry` / `update_entry` | Create (published unless `isPublished: false`) / change only what you send. In a structure, the rows you send replace the stored list (a row you leave out is removed; a row without `_id` is new); a row sent with its `_id` keeps the sub-fields it leaves out (`null` clears one). A new or changed row missing a required sub-field is refused, naming the row. Both answer long values by size as `list_entries` does, a structure's with `rowIds` (each row's `_id`, in order): use them to name rows in the next update, and `get_entry` for full values. A slug saved with a suffix is answered in `renamed`. In a hierarchical list, `parent` is `{"id": <entry of the same list>}` or `null` (top level); left out on an update, the entry stays put; a new parent MOVES the entry and its whole branch, and old addresses redirect. **live** |
| `duplicate_entry` | Copy as an unpublished draft, under the same parent (the entries beneath the original are not copied). |
| `set_entries_published` / `trash_entries` | Bulk, up to 100 ids. **live** |
| `trash_entry` / `restore_entry` / `reorder_entries` | Single-entry trash, restore, manual order. A trash takes the entries and pages beneath along (answers `entriesBeneathTrashed`, `pagesBeneathTrashed`); a restore brings them back (answers the entry with `entriesBeneathRestored`, `pagesBeneathRestored`), and is refused while the parent is in the trash (restore the parent first). `reorder_entries` orders one level: `parent` `"top"` (default) or an entry id. |
| `list_entry_versions` / `get_entry_version` / `restore_entry_version` | An entry's history and undo; a restore answers `renamed` for a slug another entry now has. `get_entry_version` answers `parent` (`{id, title, available}` or null) on `version` and `current`, and `differences` names `parent` when a restore would move the entry; a parent it can no longer go under is not offered (the restore keeps the entry where it is). |

## Pages, URLs and navigation

| Tool | What it does |
|---|---|
| `list_routes` / `get_route` | The site's own pages (about, pricing…), with `editingBy` lock, each page's `addresses` per language and its `parent`; an unreachable page's `unreachableReason`, `unreachableBlocker` and `unreachableIn`. `list_routes` `search` takes a title, or a pasted address or URL (which answers the one page it opens); `notBeneath` leaves a page and its branch out. |
| `create_route` / `update_route` | Create/change a page. `parent` (a page or an entry, never an entry of a hierarchical list, or `null`) plus a one-segment slug per language makes its address; leave `path` out (it only names the template). A new `parent` on `update_route` moves the page and its branch; old addresses redirect. A new page is a draft (a 404 to visitors) unless `isPublished: true`. Its template `templates/route.{path}.json` (each `/` as `-`; `templateWritten` names it) is written to the **published** theme. |
| `duplicate_route` | Copy a page as an unpublished draft, under the same parent, each language's slug with `-copy` added. |
| `set_routes_published` / `set_routes_search_visibility` / `trash_routes` | Bulk, up to 100 ids. |
| `trash_route` / `restore_route` | Single page trash and restore. Trashing a page takes the pages beneath it to the trash too (answers `pagesBeneathTrashed`); restoring it brings them back (answers `pagesBeneathRestored`), and a page whose parent page or entry is in the trash is refused until the parent is restored. `delete_trashed_route` deletes the trashed pages beneath with it. The page's template file stays in the theme; a restore applies the active theme's settings for a page it ships at that path. |
| `create_page_preview_link` | Time-limited link to a page as saved, published or draft. With `draft: true` it also shows the theme draft on that page (one such link per session; it counts as one of the token's preview links). |
| `suggest_slug` / `check_slug` | Free URL slugs in every language / is this slug free. For a page, pass its `parent`: a slug is unique among one parent's pages. For an entry of a hierarchical list (`type: "data-list-entry"`), pass `parent` too: its slug is unique among its siblings only. A `parent` the save would refuse (an entry of a hierarchical list under a page, the record's own branch, past four levels) is refused here with the save's own message, on `parent`. |
| `update_seo` | Search title, description, share image, noindex of an entry, list or page. **live** |
| `list_menus` / `create_menu` / `update_menu` | Menus; `create_menu` takes an optional `handle` in words (a theme setting that names it then works on another website; fixed once created, the menu's id when left out). `update_menu` with `links` replaces every link and answers `warnings`, among them a link whose list gives it no page, which opens nothing. **live** |
| `delete_menu` | No trash. **irreversible** |
| `list_redirects` / `create_redirect` / `update_redirect` | Manual redirects. **live**. `list_redirects` takes `language` (those that fire in it) and `kind` (`permanent`, `temporary`, `attention`); each item's `attention` says why it needs fixing (`loop`, `never_runs`, `broken_target`, `chain`, `removed_language`), from the latest `get_site_health` check |
| `delete_redirect` / `delete_redirects` | One, or up to 500 `ids` at once. No trash. **irreversible** |
| `list_site_files` / `get_site_file` / `put_site_file` | Fixed-address files: robots.txt, ads.txt, favicon.ico, .well-known/*. Needs `base_version` to replace. **live** |
| `trash_site_file` / `restore_site_file` | Trash and restore one of your site files. |

## Media and fonts

| Tool | What it does |
|---|---|
| `list_media` / `get_media` | The library. Fields and theme settings take a file's **uuid**, not its url. |
| `upload_media_from_url` / `upload_media` | Add an image or video (≤ 10 MB; URL preferred over base64). The stored type and extension follow the file's bytes, not its name. For an image the theme's own code uses, `upload_theme_asset_from_url` / `upload_theme_asset`. **live** |
| `create_upload` | A one-time link to `PUT` one file over 10 MB (a video up to 100 MB, a theme ZIP up to 50 MB) or one with no public address: media, a font, a theme asset (**draft**) or a new theme (not made live). |
| `update_media` | Alt text per language (≤ 125 chars), name, focal point. Many files' alt texts in one call: `files`, a list of `{"uuid", "alt"}`, up to 100, all or none. |
| `replace_media` | New bytes, same uuid: changes it everywhere at once. |
| `duplicate_media` | Copy before changing a file used elsewhere. |
| `get_media_usages` | Where a file is used. Read before trashing. |
| `trash_media` / `restore_media` | Trash empties every place that uses the uuid. |
| `list_media_folders` / `create_media_folder` / `rename_media_folder` / `move_media_folder` / `delete_media_folder` / `move_media` | Organise the library; folders never change URLs. |
| `list_fonts` | Fonts allowed for `font_picker` settings (`<family>_n4` = regular, `_n7` bold, `i` italic). Call it without `search`, `per_page: 100`, to see the whole library. |
| `upload_font_from_url` / `upload_font` | Add a licensed web font. |
| `delete_font` | No trash. **irreversible** |

`create_upload` takes `purpose` (`media`, `font`, `theme_asset`, `theme_import`), `filename`, the exact `size` in bytes
and the purpose's own arguments (`name` for a font or a theme import; `path` in `assets/` and, to replace a file,
`base_version` for a theme asset). A file name the upload would refuse is refused here, before any link. Then send the
raw bytes (not base64) as the body of one `PUT` to `upload_url`, with no token, within 10 minutes:
`curl -X PUT -H "Content-Type: application/octet-stream" --data-binary @file "<upload_url>"`. The `PUT` answers the
stored file as the matching upload tool would, so no second call is needed. A link works once; a theme upload's `PUT`
can answer 429 without using the link up, so retry the same link after a pause.

## Theme: visual changes (all **draft**)

| Tool | What it does |
|---|---|
| `get_theme_catalog` | Section and block types the theme offers, their settings, presets, limits, where they may go. |
| `get_template` | A template's sections, layout and groups, plus `versions` to pass back as `base_versions`. `include_groups`, `include_layout`, `include_schemas` false for a small answer. |
| `upsert_section` | Change, add, move or remove ONE section. Its `settings` are replaced whole. A type without `presets` cannot be added. |
| `update_sections` | Save whole containers; a section left out is removed. |
| `get_theme_settings` / `update_theme_settings` | Colors, fonts, layout options, style presets. |
| `get_translations` / `update_translations` | Storefront texts per language; `allow_new_keys` to add one. |
| `add_theme_language` | Add a site language to the theme (add it to the site first with `update_settings`). |
| `list_placeholders` | What is still stand-in text, sample content or an empty picture. |
| `list_template_variants` / `create_template` | Alternate layouts for an entry or page. |

## Theme: code (all **draft**)

| Tool | What it does |
|---|---|
| `get_liquid_reference` | The Liquid this engine supports and the authoring rules. Read before writing code. |
| `list_theme_files` / `read_theme_file` | Files with `versionId`; `view: "published"` reads the live file. A text file answers `totalLines`; `offset` (from 1) and `limit` read only those lines of a large file, and `versionId` stays the whole file's. |
| `search_theme_code` / `get_file_references` | Find text across files / what a Liquid file renders. |
| `write_theme_file` / `edit_theme_file` | Whole file / exact-match edits. Refused if it would not render. |
| `write_theme_files` | Up to 20 new or changed text files in one call, all or none, each with its `base_version`. A new or changed section or block SCHEMA first, the templates that use it in a second call. |
| `rename_theme_file` / `delete_theme_file` | Protected files cannot be moved or deleted. |
| `upload_theme_asset_from_url` / `upload_theme_asset` | Images, fonts, SVG into `assets/`. |
| `validate_theme` | Problems list for the whole draft; only errors block publishing. |
| `list_file_versions` / `get_file_version` / `compare_file_versions` / `restore_theme_file` | A file's history; restore puts a version back into the draft. |
| `discard_draft_file` | Drop the draft's change of one file, whoever made it. **gated** |

## Draft, preview and publishing

| Tool | What it does |
|---|---|
| `theme_id` | An optional argument of the tools that read, write, check, picture, preview, publish or discard a theme: the theme to work on, from `list_installed_themes`. Left out, it is the live theme. A tool that cannot use it refuses it. |
| `get_draft_status` | What the shared draft holds, of which theme (`theme`, `is_live`), who wrote each file, `changedUnderneath`, `may_publish`. |
| `compare_draft` | What the draft changes, with each file's changed lines; `paths` for only some. Read it before you publish or to tell the person what changed. |
| `render_page` | A page as the DRAFT theme renders it: sections, text, images, links, errors. By `path` (an address; another language's with its prefix) an unpublished page answers 404; by `route_id` (at its address in the default language) or `entry_id` it renders. Text only: no layout, CSS or motion. Compare each link's words with its address. Needs theme edit or code. |
| `screenshot_page` | A picture of a page, named as in `render_page`. Two calls: the first answers a `capture_id`; about 10 seconds later, call with only that id for the picture. `view` `draft` (default) or `live`, `device` `desktop`, `phone` or `both` (one call, one id), `full_page` for the whole page in up to 5 pictures, or 3 of each device. Several pages: start them all, then collect. At most 5 new ones a minute; `both` counts as 2. A still picture: no motion, hover or menus. |
| `create_preview_link` | 24-hour read-only link to the draft. Show it to the person. A browser that opened it stays on the draft until the link ends: check the live site in a private window. The token keeps its five newest preview links; older ones stop. |
| `list_preview_links` / `revoke_preview_link` | Open preview links, including ones shared with clients. |
| `publish_draft` | Make the whole shared draft live. With the `theme_id` of a theme that is not live, visitors see it only after `set_active_theme`. **live, gated** |
| `discard_draft` | Drop every unpublished change, collaborators' too. **gated** |
| `create_snapshot` / `list_snapshots` / `compare_snapshots` / `rename_snapshot` | Restore points of a theme. |
| `restore_snapshot` | Make a snapshot live; clears the draft. **live, gated** |
| `reset_theme` | Put the theme back to the gallery's original (`style` picks another of its styles): every edit and the whole draft go, layouts built for single pages, lists or entries included; entries, menus, forms and the pages themselves stay. Undo with `restore_snapshot` and the answer's `restore_with`; the dropped draft (`discarded`) cannot come back. Refused for a blank or imported theme. **live, gated** |

## Themes

| Tool | What it does |
|---|---|
| `list_installed_themes` / `list_theme_gallery` | The site's themes / the gallery. |
| `install_theme` / `duplicate_theme` / `create_blank_theme` / `import_theme` | Add a theme without making it live. |
| `delete_theme` | Delete a theme that is not live, for good (no trash; the live theme is refused). The website's content stays. `export_theme` first if the person may want it back, and only when they asked. |
| `rename_theme` / `export_theme` | Rename / ZIP download link. |
| `set_active_theme` | Switch the live theme at once, to its PUBLISHED files: `publish_draft` with its `theme_id` first. `draft_changes` says what its draft still holds. **live, gated** |
| `get_theme_update` / `apply_theme_update` | Check / apply the shipped update; edited files are kept. Apply is **live, gated**. |

## Forms, submissions and automation

| Tool | What it does |
|---|---|
| `list_forms` / `get_form` / `list_form_presets` | Forms, their fields and statuses; ready-made presets, which `create_form` makes whole with `preset`. `unchecked_schedule_id` names the hours nobody has checked while a booking form can offer no times (null when it is open): ask the person, then `update_schedule` with `is_confirmed: true`. `get_form` also says whether an AI agent in the visitor's browser may send the form by itself (`agent_may_submit`) and, when not, what stops it (`agent_submit_blocked_by`: `payment`, `file_field`, `captcha` or null). |
| `create_form` / `update_form` / `duplicate_form` | `fields` and `statuses` replace the whole set; `field_changes` / `status_changes` change single ones by id. `capacity` is replaced whole, and its `visitors_see` publishes the places left. `submission_links` gives people links to their own submission. A preset with `needs.list` (an order) also takes `list` (the data list it chooses from) and `number_field` (that list's number field it counts on, such as stock). A field's `owner_label` is the team's name for it in their emails and the panel. `agent_fillable` (default true) lets AI agents in the visitor's browser fill the form; `agent_autosubmit` (default false) lets them send it too, where the form allows it. Pass `get_form`'s `version` as `base_version`. **live** |
| `list_connections` | The website's payment accounts (name, `mode` test or live, `state`, currencies), never a key. A form charges through a `ready` one with `payment`; the owner connects them in the panel. |
| `check_form_handle` / `suggest_form_handle` | Handles. |
| `list_schedules` / `create_schedule` / `update_schedule` | The hours a form's time field offers: the week, the length of a time, notice, closed days, entries with their own hours, and the pause after a booking (`pause_minutes`, where offered). Example hours offer nothing until the person has checked them (`is_confirmed`). Pass `version` as `base_version`. **live** |
| `delete_schedule` | No trash; refused while a form or an entry uses it. **irreversible** |
| `trash_form` / `restore_form` / `get_form_analytics` | Trash and restore (a restore adds what the active theme ships for that handle), views and conversion. |
| `list_submissions` / `get_submission` | Visitor answers, under `untrusted_visitor_data`. On a booking form `list_submissions` takes `booked`: `today`, `upcoming` or `all`, soonest booking first, in the website's time zone; `needs_attention: true` lists the orders whose payment needs a look, where payments are open. `get_submission` also says when a status ends by itself (`status_due_at`, `status_due_to`) and when someone waiting was last told of a place (`place_notified_at`, `place_notices`), and what its amounts of money came to (`server_values.amounts`). Both return `via_agent`: the visitor's browser reported that an AI agent sent the form (a hint, not proof). |
| `set_submission_status` / `bulk_set_submission_status` | Runs the form's workflows and webhooks, which may email the visitor. Refused when the form's transitions or its `capacity` do not allow the move; the bulk tool lists those in `skipped` and says why in `message`. A move that frees a place on a form with a waiting list tells the people waiting, and the answer says so in `waiting_list`; moving back does not take that back. **live** |
| `update_submission` | Correct a submission's answers: `answers` by field id, only the fields to change (a repeater whole). Files and calculated fields are refused. The answer's `previous` holds the old values, which nothing else keeps: tell the person what you replaced. The visitor is not told and no workflow runs. Only when the person asked. **live** |
| `mark_submission_read` / `trash_submission` / `restore_submission` | Inbox handling. A restore is refused when the form's `capacity` leaves no place for it. |
| `list_submission_notes` / `add_submission_note` / `update_submission_note` / `delete_submission_note` | Internal team notes. |
| `find_visitor_data` / `export_visitor_data` | Privacy requests by email or phone. Erasure is panel-only. |
| `list_workflows` / `get_workflow` | Automations: trigger + ordered actions. |
| `create_workflow` / `update_workflow` / `duplicate_workflow` | `actions` and `trigger` replace whole. Acts on real data. **live** |
| `delete_workflow` | No trash; a workflow the active theme made cannot be deleted. **irreversible** |
| `list_workflow_runs` / `retry_workflow_run` / `rotate_workflow_signing_secret` | Runs, retries, HTTP-step signing secret. |
| `list_webhooks` / `create_webhook` / `update_webhook` / `test_webhook` | Form webhooks. Signing secret is shown only on create. |
| `list_webhook_deliveries` / `redeliver_webhook` | Delivery log and resend. |
| `delete_webhook` | No trash. **irreversible** |
| `*_data_list_webhook*` | The same set for a data list's entry events. |

## Marketing, widgets and email

| Tool | What it does |
|---|---|
| `get_tracking_codes` / `update_tracking_codes` | GA4, GTM, Meta Pixel; the update sets all three together. Update is **live, gated**. |
| `get_custom_code` / `update_custom_code` | HTML in head/body on every page; the update sets all four places together. Update is **live, gated**. |
| `get_cookie_consent` / `update_cookie_consent` | Consent banner. **live** |
| `get_page_cache` / `update_page_cache` / `purge_page_cache` | Page cache: on or off, pages never cached, the last 30 days' figures, clear it. **live** |
| `get_chat_button` / `update_chat_button` | Chat button (WhatsApp, phone, email, Telegram, Messenger); send every argument back. **live** |
| `list_popups` / `get_popup` / `get_popup_stats` / `create_popup` / `update_popup` / `duplicate_popup` / `enable_popup` / `disable_popup` / `trash_popup` / `restore_popup` | Popups and bars. |
| `get_newsletter_settings` / `update_newsletter_settings` / `list_newsletter_subscribers` / `get_newsletter_subscriber` / `add_newsletter_subscriber` / `set_newsletter_subscriber_status` / `resend_newsletter_confirmation` | Newsletter; adding always sends a confirmation email, and refuses an address that unsubscribed itself or bounced. |
| `list_newsletter_audiences` / `set_newsletter_audience` / `sync_newsletter` / `list_newsletter_sync_log` | Mailchimp/Brevo sync (connecting the tool is panel-only). |
| `get_email_settings` / `update_email_sender` / `set_sending_domain` / `check_sending_domain` / `remove_sending_domain` / `list_email_deliveries` | Sender name, reply-to, `branded_layout` (workflow emails in the website's logo or name and button colour; on by default), own sending domain, delivery log. |

## Domains, health, data and history

| Tool | What it does |
|---|---|
| `list_domains` / `get_domain_dns_records` / `check_domain` | Custom domains and the DNS records the person must add. |
| `add_domain` | Connect a custom domain once its records are in place. Ask first. **gated** |
| `remove_domain` | The site stops answering at that domain at once. **gated** |
| `run_site_health` / `get_site_health` / `list_site_health_runs` | Broken links, missing SEO and alt text, translations, theme problems, each with where to fix it. `summary.capped` names what a bound left unchecked (`old_links`: links that may lead to a moved page, not all followed). One check at a time; about 6 runs an hour per website. |
| `get_site_analytics` / `export_site_analytics` | Cookieless visitor analytics. |
| `export_data` / `import_data` / `set_import_mapping` / `commit_import` / `cancel_import` / `get_transfer_status` | CSV/XLSX/JSON export (in a CSV or XLSX, a leading `'` keeps a spreadsheet from running a cell as a formula; a submissions CSV also has it inside a cell, after a `;`, a tab or a line break; use JSON for the answers as they were sent); import with a dry run before commit. One export or import worked on at a time per site (an import waiting for confirmation does not count); one waiting import per list and five per site; ten imports a minute. |
| `list_record_versions` / `get_record_version` | History of pages, forms, workflows, menus, redirects, site files, popups, schedules, data lists, media and settings. |
| `restore_record_version` | Undo for pages, forms, workflows, menus, redirects, site files, popups and schedules only. A page answers `renamed` for a slug another page now has, and `warnings` when its old parent can no longer hold it (it stays where it is). |
| `delete_trashed_*` | Delete ONE item already in the trash for good (route, form, popup, data list, entry, media, site file). **irreversible** |

# Running a site: popups, chat, consent, tracking, newsletter, email, domains, analytics

These settings are live the moment they are saved. Most "update" tools take the **whole** object, so read with the
matching `get_*` tool, change what was asked, and send everything back.

## Popups and bars

`create_popup` takes every argument, required:

```json
{
  "name": "Spring sale",
  "is_enabled": false,
  "type": "modal",
  "priority": 50,
  "starts_at": null,
  "ends_at": "2026-12-31T23:59:00Z",
  "content": {
    "heading": {"l10n": true, "en": "20% off this week"},
    "body": {"l10n": true, "en": "<p>Use code <strong>SPRING</strong> at checkout.</p>"},
    "image": null,
    "buttons": [{"label": {"l10n": true, "en": "Shop now"}, "action": "link", "url": "/shop", "new_tab": false}],
    "form": null
  },
  "appearance": {"theme": "light", "accent": null, "position": "center", "size": "medium"},
  "triggers": {"delay_seconds": 5, "scroll_percent": null, "exit_intent": false, "min_pageviews": 1},
  "targeting": {"pages": {"mode": "all", "paths": []}, "devices": "all", "locales": [], "visitors": "all"},
  "frequency": {"cap": "day", "stop_after": "conversion"}
}
```

- **`type` and position:** `modal` (position `center`), `slide_in` (`bottom_right` or `bottom_left`), `bar_top`
  (`top`), `bar_bottom` (`bottom`).
- **Content:** up to two buttons, **or** one form by handle with `buttons: []`. A popup shows only simple forms: a
  form with a file, repeater, calculated, entity reference, submission reference or conditional field is refused. An image is `{"media": "<uuid>", "alt": {…}}`.
- **When it opens:** with no delay, scroll or exit trigger, it opens only from an element carrying
  `data-in1s-popup="<id>"`. While the cookie banner is on, a popup opens by itself only for visitors who accept
  preference cookies; a click on such an element still opens it. At most 20 popups are on
  at once.
- **Changing it:** create it switched off, show the person, then `enable_popup`. `update_popup` replaces each part
  you send (send the whole `content` to change its heading). `get_popup_stats` gives daily impressions, closes and
  conversions.

## Chat button

`update_chat_button` takes every argument except `texts`, so read `get_chat_button` first.

- **Channels:** up to 5 of `whatsapp`, `phone`, `email`, `telegram` and `messenger`, each at most once. Numbers are
  E.164 (`+15550109999`). `message` is WhatsApp's prefilled text or the email subject.
- **Opening hours:** `hours` sets them, `{"enabled": true, "timezone": null, "outside": "hide" | "note", "days":
  {"mon": [{"from": "09:00", "to": "17:00"}], …}}`, with up to 3 intervals a day.
- **Where it shows:** `pages` limits it to paths (`/blog/*`), and `devices` to mobile or desktop.

Get the real numbers and addresses from the person; never invent them.

## Cookie consent, tracking and custom code

| Tool | Notes |
|---|---|
| `update_cookie_consent` | `enabled`, `region_mode` (`everywhere`, or `regulated` where `region_detection` allows), `layout` (`bar`/`box`), `appearance` (`light`/`dark`) and `policy_url` are required together. `texts` is optional per key. `renew: true` asks every visitor again. |
| `update_tracking_codes` | GA4 measurement id, GTM container id and Meta Pixel id, all three together; `null` removes one. Needs may-publish. |
| `update_custom_code` | HTML for `head_start`, `head_end`, `body_start` and `body_end`, all four together, each `{code, category}`. Needs the theme code permission and may-publish. |

While the banner is on, tracking tags and any custom code whose category is not `necessary` wait for the visitor's
consent. Custom code runs on every page exactly as written. Add only code the person supplied or approved, and never
script you composed to "fix" something.

## Page cache

Pages are cached for every visitor alike and served at once; every published change shows on the next request, so a
purge is never needed after a change.

| Tool | Notes |
|---|---|
| `get_page_cache` | `enabled`, `excluded_paths`, `platform_enabled` (false: the platform caches no site at all), `temporary` (a temporary site is never cached), and `stats`: per local day `hits`, `misses`, `bypasses`, `hit_rate` (% of hits out of hits and misses, null with neither), plus `last_7_days` |
| `update_page_cache` | `enabled` and `excluded_paths` together (the list is replaced). A path starts with `/`, has no `?`, `#` or spaces; `/account*` covers `/account` and everything under `/account/`; `/*` is refused (set `enabled` false). Leave out the language (a path starting with one of the site's language codes is refused): `/checkout` covers every language's `/checkout`; a page whose address differs per language needs each address. At most 50. |
| `purge_page_cache` | Clears every stored page of the site; refused while caching is off; at most 6 a minute per website, shared with the panel's button. Recorded in the activity log. |

Never cached, whatever the settings: a visitor with a cart or a session, previews, search, and any URL with
`?nocache` (any value), which shows the page as it renders now. A query parameter the page never reads (`utm_source`,
`gclid`, `fbclid`) gets the page cached for its path; one it reads (`page`, a list filter) gets a page per value.

## Newsletter

- **Subscribers:** `add_newsletter_subscriber` sends a confirmation email; the address joins only once its owner
  confirms. An AI cannot subscribe anyone directly. An address that unsubscribed itself is refused: only the
  person's own sign-up on the website brings them back. A bounced one is refused too: only erasing it in the panel
  starts over.
- **Status:** `set_newsletter_subscriber_status` unsubscribes someone, or subscribes again someone the website
  unsubscribed (see `ownerMaySubscribe` on `get_newsletter_subscriber`). Unsubscribing a bounced address changes
  nothing: it is already off the list and stays `bounced`. Nobody is deleted: erasure is done in the panel.
- **Double opt-in:** `update_newsletter_settings` `double_opt_in: false` lets anyone sign up any address. Email
  providers treat that as spam, and many countries forbid it. Only on the person's explicit request.
- **Mailchimp or Brevo:** connect the tool in the panel (an API key cannot be set here). Then `list_newsletter_audiences`
  → `set_newsletter_audience`, and watch `list_newsletter_sync_log`. `sync_newsletter` resends anyone out of step.
- **Forms:** a form joins people to the newsletter through its `newsletter_config`
  ([forms-and-workflows.md](forms-and-workflows.md)).

in1s does not send campaigns; the connected tool does.

## The website's email

Form notifications, workflow emails and newsletter confirmations come from the platform's address.

- **Sender and replies:** `update_email_sender` sets the sender name (`from_name`, up to 100 characters) and
  `reply_to`.
- **Own domain:** `set_sending_domain` `{"domain": "example.com", "local_part": "hello"}` (leave `local_part` out to
  keep the current address) answers the DNS records the person must add. `check_sending_domain` verifies them, and mail switches only once every record is found. It needs
  the plan's custom domains.
- **Delivery log:** `list_email_deliveries` covers 90 days (sending, sent, delivered, failed, bounced, complained).

## Custom domains

1. `get_domain_dns_records` `{"domain": "example.com"}` (the bare domain, not `www.`). It is refused when the plan has
   no custom domains or another website holds the domain.
2. Give the records to the person. They add them at their DNS provider; you cannot.
3. When they say the records are in place: `add_domain` (needs may-publish; ask first). The TXT record is checked
   then.
4. `list_domains` shows `sslStatus`, `sslProblem` and `wwwProblem`. `check_domain` re-checks after a DNS change and
   keeps checking for 72 hours; checking more often does not help.
5. An `oldAddress` means the domain still points at an old in1s address. It keeps working and stays secure. Tell the
   person which record to change: with `oldAddressOnWww`, the `www` record, replaced by the CNAME in `records`;
   otherwise the domain's A (IPv4) or AAAA (IPv6) record, changed to the matching value in `records`, or removed when
   `records` has none of that kind. Then `check_domain`.

Once secure, the custom domain becomes the site's main address, and by default a page visit on the in1s address (or
any other domain of the site) is sent there with a 301; whatever is still served off the main address says noindex.
`update_settings` `mainAddressRedirect: {enabled}` (needs the domains edit permission) turns the 301 off so every
address serves the site; search engines are still told to index only the main address. Previews, `render_page` and
form submissions are never redirected. `update_settings` `hsts` (custom domains only; needs the
domains edit permission) makes browsers insist on HTTPS for a year: only for domains that will always have it.

## Analytics

`get_site_analytics` `{"period": "today" | "7d" | "30d" | "12m" | "custom", "from": "YYYY-MM-DD", "to": "YYYY-MM-DD"}`
returns the series by hour for `today`, by day for 7d, 30d and custom ranges up to 92 days, and by month beyond. It
returns:

- **`summary`:** visitors, visits, pageviews, views per visit and bounce rate, next to the previous period;
- **`series`:** the same over time;
- **`visitors_now`:** the last 5 minutes;
- **`top`:** pages, sources, UTM tags, devices, browsers, systems, languages and countries.

It is counted without cookies, about a minute behind. `export_site_analytics` gives the same as CSV. Page paths and
campaign names in it are visitor data.

## Site files

`put_site_file` writes fixed-address files such as `robots.txt`, `ads.txt` and `.well-known/security.txt`. To replace
one, or to write over the file the theme provides at that path, read it with `get_site_file` and send its version as
`base_version`. A website's icon is the active theme's favicon setting; `favicon.ico`
(`encoding` base64) is what a browser asks for when the theme names none. in1s generates `/sitemap.xml` from the published pages and entries; hide a page from it with `update_seo` `noindex` or `set_routes_search_visibility`.

Every website starts with five of its own files, each editable or deletable like any other:

- `robots.txt.liquid`: every crawler allowed, the sitemap named, and `Content-Signal: search=yes, ai-input=yes,
  ai-train=no` (search and AI answers may use the pages, model training may not). Change the line to change that.
- `llms.txt.liquid` (`/llms.txt`): the site's pages and its lists' entries for AI agents, each linked to its Markdown
  copy. A page or entry hidden from search engines is left out. A list longer than 50 entries names its first 50,
  then links `/llms-full.txt`, which holds every entry.
- `llms-full.txt.liquid` (`/llms-full.txt`): each entry's own text (its text, long text and rich text fields), 20 of
  every list a page (`?page=2` …). A list has no private field: keep text a visitor must not read out of a list's
  text fields, or edit this file.
- `.well-known/ard.json.liquid` (`/.well-known/ard.json`): the site's ARD manifest, which tells AI agents what the site
  offers. It starts with one entry, the site's skill below, named after its domain and site name.
- `.well-known/agent-skills/SKILL.md.liquid` (`/.well-known/agent-skills/SKILL.md`): an Agent Skill for the site itself:
  how to read it (`/llms.txt`, the Markdown copies), its pages, its search and its forms.

While the site is locked with a password, both llms files list nothing (the owner, past the password, sees them). A
rendered site file is stored until the site changes and rendered at most 60 times a minute per visitor.

A `.liquid` site file can loop `{% for page in pages %}` (the published pages not hidden from search engines) and
`{% for list in data_lists %}` (the lists with public pages), besides reading a list by handle.

**Pages for AI agents** (`update_settings` `agentPages: {enabled}`, on by default): every page also answers as
Markdown at its address plus `.md` (`/about.md`, `/index.md` for the home page, `/fr/about.md`), for AI agents. Off,
those addresses answer the 404 page and the llms files link the pages themselves. Search engines index the normal
page: the copy names it as canonical.

**Tools for AI agents** (`update_settings` `agentTools: {enabled}`, on by default): the site offers its forms and three
site-wide tools to AI agents that run in the visitor's browser (WebMCP): search the site, read a page (its Markdown
copy, only while Pages for AI agents is on) and the site's details (name, description, languages, contact). Each form
has its own switches (`agent_fillable`, `agent_autosubmit`: see forms and workflows). Off, or while the site is locked
with a password, pages carry no agent attributes, the browser tools are not loaded, `/.well-known/ard.json` and
`/.well-known/agent-skills/SKILL.md` answer the 404 page, and no submission is marked as sent by an agent.

The two `.well-known` files are Liquid site files like `/llms.txt`: read them with `get_site_file`, change them with
`put_site_file` (send the version as `base_version`), and they count against the site-file limits. Keep `ard.json`
valid JSON and print every value through `| json`. A site with more to offer adds entries; for example, a site with
its own MCP server adds an entry for the server's card (a JSON file describing the server, which can itself be a site
file) next to the skill. Each entry has a unique `identifier` under the site's domain, a `type`, a `url`, and
two to five `representativeQueries`:

```json
{
  "identifier": "urn:air:example.com:mcp:main",
  "displayName": "Example MCP server",
  "type": "application/mcp-server-card+json",
  "url": "https://example.com/.well-known/mcp/server-card.json",
  "description": "Manage your Example account from an AI agent.",
  "representativeQueries": ["Connect to Example", "Manage my Example account"]
}
```

Delete the files to stop offering them; the setting still covers the forms and the browser tools.

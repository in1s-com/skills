# Rendering data lists, entries, forms and search

How a theme shows a data list's listing page and entry pages, other lists anywhere on the site, form submissions
such as comments, and search. Field ids in the examples are illustrative: read the real ones with `get_data_list`.

## Which template renders which page

| URL | Template | Exists when |
|---|---|---|
| `/<list slug>` | `data-list.<handle>.json` | the list's `pageConfig` is `both` or `listing_only` |
| `/<list slug>/<entry slug>` | `entry.<handle>.json`, or `entry.<handle>.<suffix>.json` when the entry has a `templateSuffix` | `pageConfig` is `both` or `entry_only`, and the entry is published |
| `/<list slug>/<parent slug>/…/<entry slug>` (a hierarchical list) | the same entry template, at every level | as above, and every entry above it has an address in that language |
| `/<page address>` (its parent's address, then its slug) | `route.<path>.json`, `<path>` the page's internal name with each `/` as `-` (`legal/privacy` → `route.legal-privacy.json`), or `route.<path>.<variant>.json` | the route is published and has an address |
| `/search` | `search.json` | always |

A missing template falls back by dropping its last dot-segment:

- `entry.blog-posts.featured.json` → `entry.blog-posts.json` → `entry.json`
- `data-list.<handle>.json` → `data-list.json`
- `route.<path>.json` → `route.json`

The gallery themes ship the generic `data-list.json`, `entry.json` and `route.json`, so a new list renders at once.
Check with `list_theme_files` `prefix: "templates/"`. Give
it its own look by adding `data-list.<handle>.json` / `entry.<handle>.json` (`write_theme_file`), or an alternate
layout with `create_template`.

A template file names its sections:

```json
{"sections": {"main": {"type": "main-blog-listing", "settings": {}}}, "order": ["main"]}
```

The page's title, description, share image, canonical link, language alternates and noindex come from the list's or
entry's SEO. The theme does not print them itself. A listing's page after the first is canonical at its own page
(`?page=N`; after a filter link's value, `?tags=news&page=2`), so `canonical_url` needs no paging added.

## Three ways to reach a list

| Access | `.entries` holds | Use for |
|---|---|---|
| `data_list` on its own listing or entry page | **one page** (`page_size`, the list's `entriesPerPage`, 12 by default) | The listing itself |
| A section setting of type `data_source` | **one page**, and it follows the page's `?page=`, filter and sort parameters | "Latest posts" on another page |
| `data_lists['handle']` | its **first 50** published entries in the list's own order (`entries_count` is still the true total); the page's own filter and sort parameters still apply to it | Small lists: plans, team, FAQ, "latest 3" |

`{% for entry in data_list.entries limit: 6 %}` slices the current page only; it cannot return more than
`page_size`, and `offset:` past 50 on `data_lists['handle']` renders nothing. To page any of them, and to reach entry
51 onward: `{% paginate X.entries by N %}`, with N from 1 to 250.

**Previous and next entry:** `entry.previous` and `entry.next` are the published entries either side in the list's own
order (blank at the ends), in a hierarchical list among the entries under the same parent. Use them for "older /
newer post" links; never loop a list to find the neighbours.

**A hierarchical list** (`get_data_list` `hierarchical: true`): its listing (`data_list.entries`,
`data_lists['handle'].entries`) is the TOP level. `entry.parent`, `entry.ancestors` (top first), `entry.depth` and
`entry.children` (a list object: `{% paginate entry.children.entries by 12 %}` on the entry's own page) read the tree;
see the skill's "Entries inside entries".

```liquid
{%- if entry.previous -%}<a href="{{ entry.previous.url }}">{{ entry.previous.title | escape }}</a>{%- endif -%}
{%- if entry.next -%}<a href="{{ entry.next.url }}">{{ entry.next.title | escape }}</a>{%- endif -%}
```

## The `data_list` object

- **Basics:** `id`, `title`, `singular_name` (what one entry is called, "Service"; the title when the list has none), `handle`, `url` (in the visitor's language; blank when the list has no listing page),
  `markdown_url` (the listing page's Markdown copy), `seo_title`, `seo_description`.
- **Entries and paging:** `entries`, `entries_count` / `total_entries` (after filters), `current_page`, `total_pages`,
  `page_size`.
- **Fields:** `fields`, the list's fields in order, as `{id, label, type}`; a structure carries its sub-fields as
  `fields`.
- **Filtering and sorting:** `filters`, `sort_options`, `active_sort`, `active_direction`, and the query strings
  `filter_query` and `listing_query` (each starts with `&`; `listing_query` includes the sort).
- **`facet`:** set when the listing is filtered to exactly one value of a select, checkbox group or reference field
  (a tag page, an author page): `{field_id, field_label, value, label, url}`.
- **`feed_url`:** the Atom feed, when enabled.

### Filters and sorting in the URL

Only fields marked `filterable` are filters, and the parameter is the field id itself:

| Field type | Parameter |
|---|---|
| select | `?category=news` |
| checkbox | `?featured=1` (or `0`) |
| reference | `?author=<entry slug>` |
| checkbox_group | `?tags[]=a&tags[]=b`, or `?tags=a` |
| number | `?price_min=10&price_max=50` |

Sorting is `?sort=<title|created_at|popularity|field id>&direction=asc|desc`, and paging is `?page=N`.

Each item of `data_list.filters` is `{id, param, label, type, active_value, options}`:

- **Options:** each is `{label, value, url, active, count}`. `url` toggles that value and keeps the other parameters,
  so a theme never builds filter URLs by hand. A checkbox group option also has `only_url`.
- **Counts:** they respect the other active filters, and empty options are left out unless active.
- **Number filters:** `options` is `{type: "range", min, max}`, plus `min_value`, `max_value`, `form_action` and
  `form_fields` for a GET form.

## The `entry` object

`id`, `title`, `slug` (the page language's), `handle` (the slug in the site's default language, the same on every
language's page; match an entry across languages by `handle` or `id`), `url`, `markdown_url` (its page's Markdown copy), `markdown` (its own text fields as Markdown), `published_at`,
`created_at`, `updated_at`, `seo_title`, `seo_description`, `seo_noindex` (hidden from search engines),
`template_suffix`, `data_list`, `referenced_by`, `parent`, `ancestors`, `depth`, `children`. Each field is `entry.<field id>`; a built-in name
wins over a field with the same id unless the built-in is blank. `published_at` is the creation time; give the list a
`date` field for a publication date an editor controls. These three times are in UTC: print them in the website's time
with `{{ entry.published_at | in_timezone | date: '%B %d, %Y' }}`. A `date` field has no zone and needs only `date`.

| Field type | Print it with |
|---|---|
| text, select value, url | `{{ entry.x \| escape }}` (a url inside `href="…"`) |
| richtext, html, textarea | `{{ entry.x \| field_html: entry, 'x' }}`: raw for those types, escaped for any other |
| number, range | `{{ entry.x \| times: 1 }}` |
| date | `{{ entry.x \| date: '%B %d, %Y' }}` |
| image_picker | `{{ entry.x \| image_url: width: 1200 \| image_tag: width: entry.x.width, height: entry.x.height, widths: '400,800,1200', alt: entry.title }}` |
| video | `{{ entry.x \| media_tag }}` |
| video_url | `{{ entry.x \| external_video_tag }}` |
| select, radio, checkbox_group **labels** | `{{ entry.x \| option_label: entry, 'x' }}` (the stored value is the option's `value`) |
| reference, single | an entry object, or blank: `entry.author.url`, `entry.author.title` |
| ids from elsewhere (a cart's lines) | `{% assign products = form.session.items \| map: 'product' \| entries_by_id: 'products' %}`: the published entries of that list, in the order given, each once, at most 100; anything that is not an id is skipped. Match a line with `products \| find: 'id', line.product \| times: 1`. Print prices from the entry, never from the line |
| reference, multiple | a list of entry objects, the first 50 in the order set: `{% for post in entry.related %}` |
| structure | a list of rows: `{% for row in entry.faq %}{{ row.question \| escape }}{% endfor %}` |

**Reverse references:** `entry.referenced_by['<list handle>']` lists the entries of another list that reference this
one, such as an author's posts.

- **On the entry's own page** it is a full list object, so use `.entries` and `{% paginate %}`.
- **Anywhere else**, inside a loop for example, it is a plain list of that list's first 50 entries, in its own order.

**Draw every field of any entry** without knowing the schema:
`{% for field in entry.data_list.fields %}…{% endfor %}`. Shipped themes do this in a `snippets/entry-field.liquid`;
reuse it where it exists.

## Section settings that point at content

| Setting type | Value in Liquid |
|---|---|
| `data_source` | a list object (paginated, as above) |
| `entry_picker` (with `"data_source": "<setting id>"`) | one entry, or blank when unpublished or deleted |
| `field_mapping` (with `"data_source"` and `"field_types"`) | a field id: read it with `entry[section.settings.x]` |
| `url` | a link; it takes `in1s://routes/<id>`, `in1s://routes/handle:<handle>`, `in1s://data-lists/<handle>`, `in1s://data-lists/<handle>/<slug>` and `in1s://data-lists/<handle>/id:<id>` |

## Forms and submissions

- **Rendering a form:** `{% assign handle = section.settings.form | default: 'contact' %}{% form handle, section-id: section.id %}…{% endform %}`.
  A tag argument takes no filters, so assign first. An unknown form renders nothing (a notice in the editor).
  Reuse the theme's `snippets/form-fields.liquid`.
- **The `form` object:** `handle`, `name`, `fields`, `submit_label`, `success_message`, `errors`,
  `posted_successfully?`, `submission`, `captcha_required?`, `captcha_script`, `session`, `capacity_full?`,
  `capacity_remaining`, `accepts_when_full?`, `overflow?`, `currency` (of a form with an amount of money), `takes_payment?`
  (the form is paid online once sent: leave out a payment choice of your own).
- **Each field:** `id`, `type`, `label`, `name`, `value`, `error`, `options`, `required?`, `visible?`, `conditions`,
  `sub_fields`, `limited?`, `scheduled?`, `schedule`, `hours_unchecked?`, `timezone`, `timezone_id`, `timezone_offset`, `entries`, `entry_choice?`, `anyone?`, `offers`, `amount?`,
  `precision`, `computed_value`.
- **The total before the form is sent:** post the form's answers (`form_<handle>[...]`) to
  `{{ '/forms/' | append: form.handle | append: '/amounts' | route_url }}`. It answers
  `{"amounts": {"<field id>": {"decimal", "currency", "text", "shown"}}}`, null while an answer is missing, and stores nothing.
  Print `text`, and post `shown` as `_amounts[<field id>]`, so a price that rose meanwhile is told. `snippets/form-fields.liquid`
  of every shipped theme does it. Where `form.takes_payment?`, say before the button that the visitor pays on the next page. When the
  answer has `"waits": true`, they would join the waiting list and pay nothing now: say that in its place
  (`'forms.payment.waiting' | t`).
- **A calculated field** has a `computed_value` only after a refused submit. Print an amount of money (`field.amount?`) as
  `{{ field.computed_value | escape | money_with_currency: form.currency }}`, any other with `round: field.precision`.
- **After a submit**, `form.submission.links.view` is the sender's own page and `form.submission.links.<key>` each action's
  link, on a form with `submission_links`. Whoever has one can use it: print it only there. `form.submission.durations.<field>`
  is how many minutes the booked time lasts.
- **Places left and times from a schedule:** see below.
- **`form.session`** is what a visitor typed. It is hostile: `| escape` text, `| times: 1` numbers, and a link only
  through a `safe-relative-url` snippet. Few themes ship one, so check `snippets/`, and print no visitor-written link
  where it is missing.
- **Comments and reviews:** `{% assign comments = entry | submissions_for: 'comments', 200 %}` returns, oldest
  first, up to 200 submissions that point at this entry. Only the statuses and answers the form's `public_listing`
  allows are returned. A form without it returns nothing. The answers are visitor data: escape them.
- **Totals:** `{{ 'orders' | submissions_sum: 'amount' }}` adds a number answer over every submitted submission,
  whatever its status (drafts and trashed ones excluded).

### Places left

While a form's owner shows its places (`capacity.visitors_see`), each option of a field that is `field.limited?` has
`option.full?` and `option.remaining`:

```liquid
{% for option in field.options %}
  <option value="{{ option.value | escape }}"{% if option.value == field.value %} selected{% elsif option.full? and form.accepts_when_full? != true %} disabled{% endif %}>
    {{ option.label | escape }}{% if option.full? %} ({{ 'forms.places.full' | t }}){% elsif option.remaining != nil %} ({{ 'forms.places.left' | t: count: option.remaining }}){% endif %}
  </option>
{% endfor %}
```

- **The words** (`forms.places.full`, `forms.places.left`) come from the platform in every language a site can publish. Add
  them to the theme's locale files only to change them.
- **`remaining` is nil when it is not known**: the owner shows only full or available, another limited field has no value
  yet (the first render has no date), or the places cannot be counted now. `full?` is then false in the last two cases.
  Print a number only inside `{% if option.remaining != nil %}`, never "0 left" for nil.
- **Never disable the selected option**, even when it is full: a disabled option posts nothing, and the fields that depend
  on it would differ between the page and the server. The submit refuses it and keeps what was typed.
- **Disable nothing when `form.accepts_when_full?` is true**, and keep the form: it keeps a waiting list. After the submit
  `form.overflow?` is true and `form.success_message` says the visitor is on the list.
- **`form.capacity_full?` and `form.capacity_remaining`** are the whole form's when the limit is not split, else those of
  the choice the page already holds (a hidden event id).
- **After a choice in the browser**, a script asks `GET /forms/{handle}/availability` (the in1s skill's forms and workflows
  reference). Take the address from `{{ '/forms/' | append: form.handle | append: '/availability' | route_url }}`, so it
  keeps the page's language.
- **When the places cannot be read** (any error, no network), take every mark off and enable every option the script
  disabled. Never show a choice as full because a request failed: the submit decides.
- **Declare it** once the theme marks full options: `"form_availability": 1` in `theme_info`'s `theme_supports`, in
  `config/settings_schema.json`, or `2` when it also lists the times of a schedule (below). Without it the panel tells the
  owner that the theme does not show places.
- **The shipped themes have all of this** in `snippets/places.liquid`, `snippets/form-choice.liquid`,
  `assets/availability.js` and `assets/availability.css`. In a theme made from one, keep them and the calls in
  `snippets/form-fields.liquid`; `--places-chosen` and `--places-chosen-text` on `.places__days` colour the chosen day.
- **Without scripts**, a page can read another day's places from its own address: a link that adds
  `?form_<handle>[<date field>]=YYYY-MM-DD` renders the form with that day chosen and its times and places marked. Only a
  date is taken from the address, never a visitor's answer. The shipped `snippets/places.liquid` prints such links for the
  next 14 days inside `<noscript>`.
- **A reference field's entries** (a timetable's sessions) are listed with their places by the same endpoint when the field
  is in the limit's split; mark the `<option>` of each entry as for a dropdown.
- **The next free time** for a page that names no day (a card on the home page): `GET /forms/{handle}/availability?next=1`
  answers `{"next": {"date", "value", "label", "entry"?}}` or `"next": null`. Ask it from the browser so the page stays
  cacheable, keep the owner's own words in the HTML, and show the time only when one comes back (Haven's
  `assets/next-free.js`).

### Times from a schedule

A `time` field can offer the website's opening hours. It is then `field.scheduled?`, and `field.type` stays `time`:

```liquid
{% if field.scheduled? and field.options.size > 0 %}
  {% assign kept = field.value %}
  <select name="{{ field.name }}" required>
    <option value="">{{ 'forms.select_placeholder' | t }}</option>
    {% for option in field.options %}
      {% if option.value == field.value %}{% assign kept = nil %}{% endif %}
      <option value="{{ option.value }}"{% if option.value == field.value %} selected{% elsif option.full? and form.accepts_when_full? != true %} disabled{% endif %}>{{ option.label | escape }}</option>
    {% endfor %}
    {% if kept != blank %}<option value="{{ kept | escape }}" selected>{{ kept | escape }}</option>{% endif %}
  </select>
{% elsif field.type == 'time' %}
  <input type="time" name="{{ field.name }}" value="{{ field.value | escape }}">
{% endif %}
```

- **`field.options` are the times for the date** (and person or place) the page's fields hold: empty before a date is known,
  so print the plain time input then. `option.value` is `HH:MM`, `option.label` the time in the page's language.
- **Say `field.timezone` beside them** where it is not the visitor's: `field.timezone_id` (`Europe/Lisbon`) compares with
  `Intl.DateTimeFormat().resolvedOptions().timeZone` in a script, and `field.timezone_offset` is `GMT+3` now: "Times are in
  Lisbon (GMT+0)".
- **`field.hours_unchecked?`** is true while nobody has checked the hours, so no time is offered: say that booking opens
  soon, with a way to get in touch, instead of the times.
- **Once a date is chosen, a script asks** `/forms/{handle}/availability?field={field.id}` with
  `values[{field.schedule.date_field}]=YYYY-MM-DD`, `values[{field.schedule.entry_field}]` when there is one, and
  `values[{field.schedule.length_field}]` when there is one: the length then depends on what is chosen there (a service),
  and no time is listed before it is.
  `field={field.schedule.date_field}` answers the days that have any. `"full": null` means not counted, not free.
- **When the times cannot be read**, put the time input back. The submit refuses a time that is not offered.

### A person or place to choose

Print an `entity_reference` field as a hidden input with `field.resolved_value`, which the page fills in, except when
`field.entry_choice?` is true: the form's limit or its hours depend on it and the visitor must choose.

```liquid
{% if field.entry_choice? %}
  {% assign chosen = field.value | append: '' %}
  <select name="{{ field.name }}"{% if field.required? %} required{% endif %}>
    <option value="">{% if field.required? %}{{ 'forms.times.choose' | t }}{% else %}{{ 'forms.times.anyone' | t }}{% endif %}</option>
    {% if field.anyone? %}<option value="any"{% if chosen == 'any' %} selected{% endif %}>{{ 'forms.times.anyone' | t }}</option>{% endif %}
    {% for entry in field.entries %}
      {% assign id = entry.id | append: '' %}
      <option value="{{ entry.id }}"{% if id == chosen %} selected{% endif %}>{{ entry.title | escape }}</option>
    {% endfor %}
  </select>
{% endif %}
```

- **`field.entries`** are the published entries of the field's one list, in its order, at most 50.
- **When `field.anyone?` is true**, also print an option with the value `any`: the visitor leaves the choice to the form, and
  `form.success_message` then says who it is. A required field keeps its empty first option.
- **`field.offers`**, when it is not nil, names by entry id the ids of what each entry does (`{"12": [4, 7]}`). A script
  disables the people who do not do the chosen service. Nil means everybody does everything.
- **The words** `forms.places.*` and `forms.times.*` come from the platform in every language a site can publish, unless the
  theme or the website has its own.

### Hours a theme ships

`schedules/<handle>.json` holds example hours for a form the theme ships: `name`, `days` (all seven), `every_minutes`,
`notice_minutes` and `days_ahead`. They are created only with a new form whose `time` field names that handle, and offer no
time until the owner has checked them.

## Search

- **The search page:** `/search?q=…&data_list=<handle>&page=N` renders `search.json`.
- **The `search` object:** `terms`, `performed`, `results` (entries), `results_count`, `current_page`,
  `total_pages`, `page_size` (12).
- **Paging and the form:** page with `{% paginate search.results by search.page_size %}`. The form's action is
  `{{ routes.search_url }}`.
- **Predictive search:** `GET {{ routes.predictive_search_url }}?q=…&limit=8&data_list=<handle>` answers
  `{"results": [{"title", "url", "image", "type"}]}` (`type` is the list's name). A query under 2 characters
  answers no results; the limit is at most 20, at 120 requests a minute per visitor.

## Example: a listing section with filters, sorting and paging

```liquid
<section class="section list-page" {{ section.in1s_attributes }}>
  <div class="page-width">
    <h1>{{ data_list.title | escape }}</h1>
    {%- for filter in data_list.filters -%}
      {%- unless filter.type == 'number' -%}
        <nav class="list-page__filter" aria-label="{{ filter.label | escape }}">
          {%- for option in filter.options -%}
            <a href="{{ option.url | escape }}"{% if option.active %} aria-current="true"{% endif %}>{{ option.label | escape }} ({{ option.count }})</a>
          {%- endfor -%}
        </nav>
      {%- endunless -%}
    {%- endfor -%}
    {%- paginate data_list.entries by data_list.page_size -%}
      <div class="list-page__grid">
        {%- for entry in data_list.entries -%}
          <article class="list-page__card">
            {%- if entry.featured_image != blank -%}
              {{ entry.featured_image | image_url: width: 800 | image_tag: width: entry.featured_image.width, height: entry.featured_image.height, widths: '400,600,800', loading: 'lazy', alt: entry.title }}
            {%- endif -%}
            <h2><a href="{{ entry.url | escape }}">{{ entry.title | escape }}</a></h2>
          </article>
        {%- else -%}
          <p>{{ 'sections.list-page.empty' | t }}</p>
        {%- endfor -%}
      </div>
      {%- if paginate.pages > 1 -%}{{ paginate | default_pagination }}{%- endif -%}
    {%- endpaginate -%}
  </div>
</section>

{% schema %}
{ "name": "t:sections.list-page.name", "settings": [] }
{% endschema %}
```

## Example: an entry section with an image, richtext, references, an option label and rows

```liquid
<article class="section entry-page" {{ section.in1s_attributes }}>
  <div class="page-width">
    <h1>{{ entry.title | escape }}</h1>
    <time datetime="{{ entry.created_at | date: '%Y-%m-%d' }}">{{ entry.created_at | date: '%B %d, %Y' }}</time>
    {%- if entry.category != blank -%}<span>{{ entry.category | option_label: entry, 'category' | escape }}</span>{%- endif -%}
    {%- if entry.featured_image != blank -%}
      {{ entry.featured_image | image_url: width: 1600 | image_tag: width: entry.featured_image.width, height: entry.featured_image.height, widths: '600,900,1200,1600', sizes: '100vw', alt: entry.title }}
    {%- endif -%}
    {%- assign author = entry.author_profile -%}
    {%- if author != blank -%}<a href="{{ author.url | escape }}">{{ author.title | escape }}</a>{%- endif -%}
    {%- if entry.content != blank -%}<div class="rte">{{ entry.content | field_html: entry, 'content' }}</div>{%- endif -%}
    {%- for row in entry.faq -%}
      <details><summary>{{ row.question | escape }}</summary>{{ row.answer | escape | newline_to_br }}</details>
    {%- endfor -%}
    {%- for post in entry.related_posts -%}<a href="{{ post.url | escape }}">{{ post.title | escape }}</a>{%- endfor -%}
    {%- if data_list.url != blank -%}<a href="{{ data_list.url | escape }}">{{ 'sections.entry-page.back' | t }}</a>{%- endif -%}
  </div>
</article>

{% schema %}
{ "name": "t:sections.entry-page.name", "settings": [] }
{% endschema %}
```

Both examples print no settings, so they need no `data-setting-id` markers. Add `sections.list-page.name` /
`sections.entry-page.name` to `locales/en.default.schema.json`, and `sections.list-page.empty` /
`sections.entry-page.back` to every storefront locale.

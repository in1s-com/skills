# Forms and workflows

What `create_form` / `update_form` and `create_workflow` / `update_workflow` take. Read an existing form or workflow
with `get_form` / `get_workflow` first: on an update, `fields`, `statuses`, `actions` and `trigger` each replace the
whole set.

**Changing one field or status.** Keep the `version` that `get_form` answered. Send `field_changes`
(`[{"op": "upsert", "field": {...}, "after"?: "<field id>"|null}, {"op": "remove", "id": "<field id>"}]`), or
`status_changes` for statuses, with `base_version` set to that version, instead of resending the whole `fields` set.
The version covers the whole form, its settings as well as its fields: if the answer says the form changed since you
read it, read it again and redo the change. `update_data_list` takes `field_changes` and `base_version` the same way
(`get_data_list` answers `version`).

## A ready-made form

`list_form_presets` lists them (contact, booking, table reservation, class enrolment, application, order, survey and more).
`create_form` with `"preset": "<key>"` makes the whole form with its statuses, limit, links and workflows in one step, all or
nothing. Their texts come in eight languages (ar, bn, en, es, fr, hi, pt, ru); the form keeps the website's.

- **Send only `name`, `handle`, and the hours or the list it needs, with it**; change the rest afterwards with `update_form`. Send the `handle`, so a
  call you repeat is refused and makes no second form. A preset with workflows needs the workflows edit permission.
- **A preset with `hours`** takes `schedule`, the handle of one of the website's schedules, which is needed when it has
  any. `"example_hours": true` makes the preset's example hours instead; a website without schedules gets them by itself.
- **Example hours offer no time until the person has checked them.** The answer's `unchecked_schedule_id` names them. Show the
  person the hours and the website's time zone, then send `"is_confirmed": true` with `update_schedule`. Never decide it
  yourself; it cannot be taken back. `get_form` and `list_forms` answer `unchecked_schedule_id` too, while a booking form
  offers no times for that reason (null once it is open).
- **A preset with `needs.list`** (an order) takes `list`, the handle of the data list its field `needs.list.field` chooses
  from (the products), and `number_field`, the id of that list's number field it counts on (`needs.list.number` says what
  for, such as stock). When the list has none, ask the person, add it with `update_data_list`, then send its id. One with
  `needs.list.price` (an order's total) also takes `price_field`, the id of that list's number field that holds the price.
- **A preset with an amount** (an order's total) is in the website's currency; on a website without one, send `currency`
  (ISO 4217) too.
- **A preset that takes payment** (`paid-booking`, `paid-tickets`, `paid-order`, `donation`) takes `connection`, the id of a
  ready account from `list_connections`. See "Taking payment".
- `notice` in the answer says what was left out for the token's role: tell the person.

## The form

| Setting | Rules |
|---|---|
| `name` | Required, 1–100 characters, translatable. |
| `handle` | A lowercase letter first, then lowercase letters, digits or `-`, not ending in `-`; at most 100; unique per site; **cannot change later**. Reserved: `index`, `404`, `password`, `storefront_password`, `localization`. Use `suggest_form_handle`. |
| `description`, `success_message` | Up to 500 characters, translatable. |
| `submit_label` | Up to 100 characters, translatable. |
| `captcha_enabled` | Default `true`. The provider is set per site (`update_settings` `captchaConfig`). Without CAPTCHA running, the form's workflows' emails to an address a visitor types are limited (see `send_email` under Workflows). |
| `stores_visitor_metadata` | Default `true`: keeps each submitter's IP address and browser. |
| `email_team` | Default `true`: each submission is emailed to the people who can see the form's submissions (the owner, and members whose role allows it), each by their own notification settings. A form with `newsletter_config` defaults to `false`, because a signup is a subscriber, not an enquiry; leave it off there. Changing it needs the submissions edit permission. |
| `notification_emails` | Up to 20 OTHER addresses emailed on every submission: a shared inbox, someone without an account. Never add the owner's or a member's address; they are emailed already through `email_team`. Needs the submissions edit permission. |
| `notification_subject` / `notification_intro` | Liquid over the submission, up to 200 / 2,000 characters: `New booking {{ reference_number }} from {{ name }}`. Both read the values listed for a submission under "Values in templates", `site` included. |
| `currency` | The ISO 4217 code of the form's amounts of money when it is not the website's; null for the website's (`update_settings`, `storeDetails.currency`). |
| `retention_days` | 1–3650: submissions older than this are **deleted for good**, daily. Needs submissions delete and may-publish. Ask first. |

Translatable values are `{"l10n": true, "en": "…"}`; the language keys are two letters.

## Fields

Every field has `id` (a lowercase letter, then lowercase letters, digits or `_`; unique), `type` and `label`. It may
also have `required`, `placeholder`, `info` (help text), `default`, `conditions` and `owner_label`: the team's own name
of the field in their emails and the panel, for a label written to the visitor ("Name" for "Your name"). A top-level field may set
`"unique": true`, which refuses a repeat value; `unique_window_minutes` limits that to a time window.
A `select` or `radio` may say that each option has a number on the entry a reference field of the form chooses:
`"option_numbers": {"through": "event", "prefix": "price_", "label": "Price"}`, the list field being `prefix` + the option's
value as `handleize` makes it, with `-` as `_` (a ticket type VIP is the event's `price_vip`). A theme reads the numbers; add
each such number field to the list with `update_data_list` when you add an option.

Reserved ids: `form_type`, `utf8`, `_honeypot`, `_agent`, `_captcha_token`, `_token`, `_method`, `_amounts`. Limits: 200 fields, 300
options per field, 50 repeater sub-fields. Any text answer is at most 65,535 characters, and a submission at most
1 MB.

| Type | Extra settings |
|---|---|
| `text`, `textarea`, `email`, `tel`, `url` | `min_length`, `max_length`, `pattern` (a regular expression, text types only). |
| `number` | `min`, `max`, `step`. |
| `select`, `radio`, `checkbox_group` | `options`: `[{"value": "s", "label": {"l10n": true, "en": "Small"}}]`, values unique. |
| `checkbox` | A required checkbox must be ticked: use it for consent. |
| `date`, `datetime`, `time` | See "Date answers" below. One `time` field can offer the website's hours with `schedule`: see "Hours on a form". |
| `file` | `allowed_types` (extensions, such as `["pdf", "jpg"]`; empty allows any safe type) and `max_file_size` (MB, up to 50, default 10). One file per field. Executables are refused. Files are private and never shown publicly. |
| `hidden` | `value_from`, a Liquid path the theme fills in when it draws the form: under `entry`, `data_list`, `route`, `site`, `section` or `form` (`entry.id`, `route.title`), or exactly `request.path` or `request.host`. A visitor can change it, so treat it as visitor data. |
| `repeater` | `sub_fields` (any type but file, hidden, repeater, calculated), `min_rows` (default 1), `max_rows` (default 50). |
| `calculated` | `formula` and `precision` (0–10, default 2). Computed on the server at submit. With `"amount": true` it is money: see "Amounts of money". |
| `entity_reference` | `reference_list`: a data list handle (optional). The answer is a published entry's id: "which product", "which event". |
| `submission_reference` | `reference_form`: a form handle. The answer is a submission's id: replies, threads. |
| `header`, `paragraph` | Display only. A header shows its `label`; a paragraph shows its `info`. |

### Date answers

- **Stored in one spelling:** a `date` as `YYYY-MM-DD`, a `datetime` as `YYYY-MM-DDTHH:MM` (with `:SS` when there are
  seconds), whatever spelling was sent. So one day is one value for `unique` and for a `capacity` split by date.
- **Send those spellings** from your own code and in a `set_field` step. Others are read, but `01/12/2026` is 12 January.
- **A `datetime` is the website's local time**, stored without an offset. One sent with an offset is converted to the
  website's time zone first. A `date` sent with a time or an offset keeps the day as written, so a script's
  `toISOString()` can store the day before: send the plain day.
- **Refused:** a year left out or not written in four digits (`1 Dec 26`), and a date and time run together
  (`20261201100000`).

### Calculated formulas

- **Operators:** numbers, `+ - * /` and parentheses. `%` is refused. Division by zero gives no value.
- **Functions:** `SUM`, `MIN`, `MAX`, `AVG`, `COUNT`, `ROUND`.
- **What a formula can name:**
  - other top-level fields by id: `guests * 25`;
  - a repeater column inside an aggregate: `SUM(items.price)`;
  - a repeater's row count: `COUNT(items)`.
- **Not allowed:** a repeater column inside `ROUND`, and loops between calculated fields.
- A calculated field cannot drive a condition.

### Amounts of money

```json
{"id": "total", "type": "calculated", "label": {"l10n": true, "en": "Total"}, "amount": true, "formula": "product.price * quantity"}
```

The server works an amount out when the form is sent, so a visitor cannot change it. Use one for every price: a price in a
`hidden` field is the visitor's to change.

- **A currency must be chosen**, the website's or the form's. It decides the decimals: none for JPY, three for KWD.
- **Only an amount can read a price from a data list.** `product.price` is the number field `price` of the entry chosen in
  `product`; over a repeater, `SUM(items.product.price * items.quantity)`.
- **What it reads must be `required` and have no `conditions`:**
  - a `number` with a `min` of 0 or more (whole numbers unless it has a `step`);
  - a `select` or `radio` whose values are plain numbers;
  - an `entity_reference` with a `reference_list` that has that number field, not translatable;
  - another calculated field.
- **A number that lowers the price needs a `max`**, and a `COUNT` of rows that shares it out needs the repeater's `max_rows`.
  Rows that raise a price may not lower it too. The save is refused, with the reason, when a visitor could leave the price
  out or bring it down.
- **Read what was ordered from `get_submission`'s `server_values.amounts`**: each with its `decimal` and `currency`. Not from
  the number in the answers.
- **The list side:** `get_data_list` answers `amountForms`, the forms that take a price from the list. `update_data_list`
  answers `warnings` when a change breaks one, and while the list is in the trash those forms refuse orders that need it:
  tell the person first.

### Conditions (show a field only when…)

```json
{"match": "all", "rules": [{"field": "extras", "operator": "contains", "value": "cake"}]}
```

- **`match`:** `all` or `any`. A rule names a field at the same level; a calculated, header or paragraph field cannot
  be a source.
- **Operators:**
  - Every theme supports `equals`, `not_equals`, `contains` (also membership in a checkbox group), `is_empty` and
    `is_not_empty`.
  - `starts_with`, `ends_with`, `not_contains`, `greater_than`, `less_than`, `between` (with `value_to`, inclusive)
    and `in_list` (`value` is a list of up to 100 items) work only when the active theme supports them. `get_form`
    answers `condition_operators`, the set that will be accepted.
  - `greater_than`, `less_than` and `between` compare a number, a date (`YYYY-MM-DD`, optionally `THH:MM`) or a time
    (`HH:MM`).
- **Where it applies:** both in the browser and on the server. A hidden field's answer is not stored.

## Statuses and transitions

```json
{
  "statuses": [
    {"key": "new", "label": {"l10n": true, "en": "New"}, "color": "blue"},
    {"key": "confirmed", "label": {"l10n": true, "en": "Confirmed"}, "color": "green"},
    {"key": "cancelled", "label": {"l10n": true, "en": "Cancelled"}, "color": "red"}
  ],
  "default_status": "new",
  "status_transitions": {"new": ["confirmed", "cancelled"], "confirmed": ["cancelled"]}
}
```

- A form has no statuses until you give them. Keys are at most 50 characters and distinct ignoring case and accents.
- Removing a status that submissions still hold, or that `public_listing` shows, is refused.
- `status_transitions`: a status listed as a key may move only to its targets. A status not listed may move anywhere.
  It applies to every move: `set_submission_status`, bulk moves, workflows, `submission_expiry` rules and the public
  callback.
- A move into a status the form's `capacity` counts is refused when no place is left for that submission, whichever of
  those asks. `bulk_set_submission_status` moves the oldest first while places are left, lists the rest in `skipped` and
  says why in `message`. `restore_submission` is refused the same way. Free a place (move or trash a submission that
  holds one), or raise the limit with `update_form` if the person agrees. A change that takes no new place is never
  refused for the limit.
- Every real status change runs the form's `form.status_changed` workflows and its webhooks. Setting the same status
  again runs nothing.
- A move out of a status that takes a place, on a form that keeps a waiting list, tells the people waiting that a place is
  free (`form.capacity_available`); the answer of `set_submission_status` or `bulk_set_submission_status` then carries
  `waiting_list`. Moving the submission back does not take that back, so say it before you move.
- The ready-made forms name their statuses in the panel's words, such as "Waiting list", "Checked in" and "Declined";
  write yours the same way, and say "waiting list" for places and "back in stock" for `waitlist_config`.

### A status that moves by itself

```json
{"key": "awaiting", "label": {"l10n": true, "en": "Awaiting confirmation"}, "color": "orange", "timeout": {"minutes": 30, "to": "expired"}}
```

- **`timeout`** moves a submission that has been in the status for that long: a whole number of minutes, 1 to 525,600
  (365 days), to another status of the form. It is checked every minute and runs the target status's workflows and
  webhooks, so say what it will send before you add it.
- **It counts from when the submission reached the status**; a `submission_expiry` rule counts from when it was sent.
  Submissions already in the status when you add a timeout are not moved, and changed minutes apply to those that reach
  it afterwards.
- **Refused on save:** a move `status_transitions` forbids, a way back to the same status through other timeouts and
  `submission_expiry` rules, and, with a `capacity` limit, a move from a status that takes no place into one that does.
- **To keep or remove it:** on `update_form`, a status you send without `timeout` keeps the one it has, in `statuses` and
  in `status_changes`. `"timeout": null` removes it.
- When the target status is full, the submission stays and is tried again an hour later.

## Other form settings

| Setting | Shape | What it does |
|---|---|---|
| `capacity` | `{"limit": 40, "count_statuses": ["confirmed"], "per_fields": ["day"], "count_field": "guests", "visitors_see": "availability", "when_full": "refuse"}` | Replaced whole on an update: send every key you keep. Refuses submissions past the limit. It counts only `count_statuses` (empty means all), per value of `per_fields` (for example per day), or sums `count_field` instead of counting. With `count_field`, a submission must fit whole: a party of 4 is refused when 3 places are left, and a negative quantity counts as 0. A half-filled session holds a place for 30 minutes. While CAPTCHA does not run, a form takes at most 200 submissions whatever the limit. `visitors_see`: "Places left" below. `when_full`: "Waiting list" below. |
| `waitlist_config` | `{"status": "waitlist", "reference_field": "<entity_reference field>", "capacity_field": "<number field of that list>", "max_notify": 5}` | "Back in stock" in the panel: for an item of a data list that is out of stock, not for a full form (that is the waiting list, `capacity.when_full`). When the referenced entry's capacity rises above 0, up to `max_notify` waiting submissions fire `form.waitlist_available`. |
| `submission_expiry` | `[{"when_status": "new", "after_hours": 48, "set_status": "cancelled"}]` | Moves stale submissions on, checked hourly. Each rule's move must be one `status_transitions` allows, or the save is refused. A submission whose target status is full stays where it is and is tried again at the next check. |
| `session_config` | `{"enabled": true}` | Keeps a visitor's answers between visits (multi-step forms, carts). |
| `lookup_config` | `{"enabled": true, "verify_field": "email"}` | Lets a visitor look up their own submission by reference number plus that field. Pair it with a `generate_reference` workflow. Needs the submissions edit permission. |
| `public_listing` | `{"statuses": ["approved"], "fields": ["name", "message"]}` | Shows those submissions on the entry they reference (comments, reviews). A theme reads them with `submissions_for`. File, email and phone fields can never be listed. Moderate with `set_submission_status`. |
| `newsletter_config` | `{"enabled": true, "email_field": "email", "consent_field": "<checkbox id>"}` | Adds submitters to the newsletter, after a confirmation email under double opt-in. With a consent checkbox, only those who tick it join. |
| `redirect` | `{"type": "http_link", "value": "/thanks?ref={reference_number}"}` | Where the visitor goes after submitting. Types are `frontpage_link` (no value), `http_link` (a URL or `/path`; `{submission_id}` and `{reference_number}` are filled in), and `route_link`, `data_list_link`, `data_list_entry_link` (an id). |

### Waiting list

```json
{"limit": 100, "count_field": "guests", "count_statuses": ["registered"], "visitors_see": "availability", "when_full": "status", "overflow_status": "waitlisted", "notify_waiting": 5}
```

- **`when_full: "status"`** keeps a submission there is no room for at `overflow_status` instead of refusing it, and tells
  the visitor they are on the waiting list. One that alone asks for more than the whole limit is still refused.
- **`overflow_status`** is one of the form's statuses, not `default_status` and not in `count_statuses`, which must not be
  empty.
- **`form.submitted` workflows skip people who wait**, unless the trigger's `conditions.status` is `overflow_status`.
- **When a place frees** (a cancellation, the trash, a move to another choice), the form's `form.capacity_available`
  workflows run on up to `notify_waiting` (1 to 100, 5 when left out) of the people waiting for that choice who fit: those
  told least often first, then longest ago, then longest waiting. Nobody is told twice in 24 hours or more than 5 times in
  all. Raising the limit tells nobody.
- **Without such a workflow nobody is told, and nobody is let in by itself.** Let someone in with `set_submission_status`.
- **To offer each place to one person at a time and keep it for them**, add
  `"offer": {"status": "offered", "soon_hours": 48, "soon_minutes": 120, "stop_hours": 3}`. The next in turn is moved to
  `offered`, a status in `count_statuses` with a `timeout` (how long the place is kept, and where they go after). They take it
  by paying (`{{ submission.links.pay }}`) or by a holder's action in `submission_links`, and decline by another; a place not
  taken goes to the next. The last three keys are optional: less time close to the start, and no offer by itself in the last
  hours. `form.capacity_available` workflows do not run on such a form.
- **Write to them** with a `form.status_changed` workflow on `offered`: `{{ status_ends_at }}` is when the offer ends. Remind
  them with a `delay` that has `"while_status": true`, then a second `send_email`: it is skipped once they have answered.
- **A workflow on the paid status with `conditions.from`** naming the usual waiting status does not run for an offered place:
  leave `from` out, or add one from `offered`.

### Taking payment

```json
{"connection_id": 12, "amount_field": "total", "paid_status": "paid"}
```

`payment` on `create_form` / `update_form` charges the visitor when they send the form. The money goes to the website
owner's own Stripe account.

- **The person connects Stripe, not you**: the website's owner, in the panel, Settings, Payments. Then read
  `list_connections` and use an account whose `state` is `ready`. Never invent an id.
- **Say plainly which kind it is.** A `test` account takes orders that nobody pays for real; any plan may use one. Real
  payments need a live account and a paid plan. Ask the person before you turn payments on.
- **`amount_field`** is an amount of money (above), worked out by the server. Its currency is checked on the account before
  the save.
- **The order waits in `default_status`** while the visitor pays on Stripe's page. That status needs a `timeout` of 30 to
  1435 minutes: how long the place is held, and where an unpaid order goes. `paid_status` is another status, and
  `status_transitions` must allow both moves. With a limit, both statuses count toward it.
- **Only the payment moves an order to `paid_status`**, or a person in the panel: no workflow, callback or tool can. Put the
  confirmation email, the invite and the ticket on that status change, not on `form.submitted`.
- **Read `get_submission`'s `payment.state`** before you say an order is paid, never its status alone.
  `list_submissions` with `needs_attention: true` lists the orders a person must look at.
- **No tool pays, refunds, confirms an order or connects an account.** The owner refunds on the order's page in the panel. A
  status never moves money: cancelling a paid order does not refund it.
- `"payment": null` stops taking payments.

### Links to one submission

`submission_links` gives each person a page for their own submission, and links that act on it: cancel a booking, check in
a ticket at the door. Null turns it off.

```json
{
  "view": {"fields": ["date", "guests"]},
  "actions": [
    {"key": "cancel", "label": {"l10n": true, "en": "Cancel my booking"}, "from": ["registered"], "to": "cancelled", "who": "holder"},
    {"key": "check_in", "label": {"l10n": true, "en": "Check in"}, "from": ["registered"], "to": "attended", "who": "team"}
  ]
}
```

- **`view`** is the page: the status, the reference number and these answers, never a file, hidden or
  `submission_reference` field. Null is no page.
- **An action** moves the submission from one of `from` to `to`, by `status_transitions` and the limit. At most 10.
- **`"who": "holder"` is anyone who has the link**, without signing in, also someone it is forwarded to. `minutes` ends that
  link some time after it is sent. On a form that books a time, `closes_hours_before` (1 to 8,760) closes it that many hours
  before the booked time, and the page then says to contact the website. On an event registration, `closes_from`:
  `{"field": "<its entity_reference field>", "date_field": "<the entry's start date field>", "time_field"?, "end_date_field"?}`
  takes that time from the chosen entry's start, and gives the page its "Add to calendar" link. **`"team"`** opens the panel and works only for people who may edit the submissions.
- **`"code_on_page": true`** on a `team` action also puts its QR code on the person's own page (so `view` must be set)
  while the action is possible: someone who lost the email but kept the link still has a ticket to show at the door. Only a
  `team` action takes it.
- **Nothing is sent by itself.** Print the links in an email step: `{{ submission.links.view }}`,
  `{{ submission.links.cancel }}`, and a QR code as `<img src="{{ submission.links.check_in | qr_image_url }}" alt="Ticket">`.
- **Keep a `key` once links were sent:** they name it.
- It needs the submissions edit permission and is replaced whole on an update. Ask the person before you show answers or add
  a `holder` action. No tool reads a submission's links or ends those sent: that is in the panel.

### Hours on a form

A schedule holds the hours a website offers times in: `list_schedules`, `create_schedule`, `update_schedule`,
`delete_schedule`. `create_schedule` takes every setting:

```json
{
  "name": "Shop hours",
  "days": {"mon": [{"from": "09:00", "to": "12:00"}, {"from": "13:00", "to": "17:00"}], "tue": [{"from": "09:00", "to": "17:00"}], "wed": [], "thu": [], "fri": [{"from": "22:00", "to": "02:00"}], "sat": [], "sun": []},
  "every_minutes": 30,
  "notice_minutes": 120,
  "days_ahead": 60,
  "closed_dates": ["2026-12-25"],
  "entry_ids": []
}
```

- **`days`** names all seven days, at most 3 sets of hours each, none overlapping. A break is the gap between two sets. A
  `to` before `from` closes the next day, and the times after midnight belong to that day's date.
- **`every_minutes`** (5 to 1,440) is the length of each time and the step to the next. `notice_minutes` is 0 to 43,200,
  `days_ahead` 0 to 730 (0 is today only).
- **`entry_ids`** are the data list entries (a person, a room) with these hours of their own; `[]` is for everyone else.
  An entry has one schedule.
- **Times are in the website's time zone.** Check it first (`get_settings`): an unset one is UTC. After a change, answers
  already given keep their clock time.
- **An update** changes only what you send, each part whole. Answers already given stay, also outside the new hours. Pass
  `version` as `base_version`. **A delete** has no trash and is refused while a form or an entry uses the schedule.
- The hours and closed days are public.
- **`"is_confirmed": false`** in `list_schedules` means example hours that offer no time yet: see "A ready-made form".

Then name it on one top-level `time` field of the form:

```json
{"id": "time", "type": "time", "label": {"l10n": true, "en": "Time"}, "required": true, "schedule": {"handle": "shop-hours", "date_field": "date", "entry_field": null}}
```

- **`handle`** is the schedule's, from `list_schedules`; **`date_field`** a `date` field; **`entry_field`** an
  `entity_reference` field whose entries can have hours of their own, or null. `handle` or `entry_field` is needed.
- **Make the date and the time required**: a submission without a time is not checked against the hours.
- **For one booking a time**, set `capacity` to `{"limit": 1, "per_fields": ["date", "time"], "visitors_see":
  "availability"}`, with the entry field in `per_fields` when there is one. Without a limit any number can take a time.
- **Each form counts its own places**: two forms with the same hours can each take the same time, unless their bookings take
  as long as what is chosen (below).
- **The themes in1s ships list the days and times**, mark what is full and let the visitor choose the entry, the first 50 of
  its list. `get_form` answers `theme_lists_times`. When it is `false` (a theme with its own form code), visitors type a time,
  and one that is not offered is refused when the form is sent: tell the person, or add the change under "Times from a
  schedule" in the theme skill's reference.

### Bookings as long as what is chosen

A haircut takes 30 minutes and colouring 90, done by whoever is free. Open on in1s.com for every website since 18 December
2026; a server where `create_form`'s `fields` description does not name `"by": "span"` has it closed, and refuses it with
"cannot be set yet".

```json
{"id": "time", "type": "time", "label": {"l10n": true, "en": "Time"}, "required": true,
 "schedule": {"handle": "salon", "date_field": "date", "entry_field": "barber",
              "length": {"field": "service", "minutes": "minutes"}, "offers_field": "services", "anyone": true}}
```

with `"capacity": {"limit": 1, "by": "span", "per_fields": ["date", "time", "barber"], "visitors_see": "availability"}`.

- **`length.field`** is an `entity_reference` field (the service) and **`length.minutes`** a number field of its list: 5 to
  1,440 in each published entry. A choice without a readable length offers no time and is refused.
- **The two go together**: `limit` 1, `by` `"span"`, `per_fields` the date, the time and the person (when there is one), no
  `count_field` and no waiting list. No two bookings then share a moment of one person, or of the form where nobody is
  chosen, whichever form took them.
- **`pause_minutes`** on the schedule (0 to 240, 0 when left out) keeps the person free after each such booking. It may run
  past closing.
- **`offers_field`** is a reference field of the people's list naming which services each of them does. Without it everybody
  does everything; with it, someone whose field is empty does nothing. The form's settings in the panel name who does nothing
  yet and what nobody does.
- **`"anyone": true`** lets a visitor send `any` in place of a person. The submit gives the booking to whoever is free with the
  largest part of their own hours of that day free, and the visitor reads who after the success message. The person field
  must then be required, have no conditions, and be read by no amount and no other field's conditions.
- **Turning a length on places the bookings to come** (at most 500); the save is refused, naming one, when it cannot read
  where one goes. While a form has bookings to come, the fields that say the date, the time and who stay as they are.

### Places left

`capacity.visitors_see` is what anyone can read of the limit before sending the form. It publishes, so ask the person:

| Value | Visitors can read |
|---|---|
| `nothing` (the default) | Nothing. |
| `availability` | Which choices are full. |
| `number` | How many places are left as well. |

- **What the limit may be split by:** every `per_fields` field must be a `select`, `radio`, `date`, `time`, `datetime` or
  `entity_reference`, or a `hidden` field filled from `entry`, `data_list`, `route`, `site` or `section`. With any other
  one (an email, a text) nothing is shown, whatever `visitors_see` says; the limit itself still works.
- **The pages show it only if the theme does.** `get_form` answers `theme_shows_availability`. When it is `false`, the
  theme needs the change under "Places left" in the theme skill's reference (linked at the end of this page).

A script or another app asks on the website's own address:

```
GET /forms/booking/availability?field=time_slot&values[date]=2026-12-10
GET /forms/booking/availability?field=date&from=2026-12-01&days=31

{"field": "time_slot", "options": [{"value": "09:00", "full": true, "remaining": 0}, {"value": "10:00", "full": false, "remaining": 2}]}
```

- **`field`** is a `select`, `radio`, `date` or `entity_reference` field of `per_fields`. For a date, each `value` is a
  day; for a reference field, each published entry of its list (the first 100) with its title as `label`, as a timetable's
  sessions. Not the person of a time from a schedule: their hours say who is free.
- **`values[<field id>]`** gives every other `per_fields` field. Sent blank it means "no answer", for a field that may
  have none. When you ask for days, one `select` or `radio` may be left out: a day is then full when all its options are.
- **`from`** is `YYYY-MM-DD`, today when left out and never earlier; **`days`** is 1 to 62, 31 when left out.
- **`remaining`** is `null` under `availability`.
- **Times from a schedule** are listed too, whatever `visitors_see` says: `field` is the `time` field, with the date (and the
  entry, and the field that says the length when there is one) in `values`, or its date field for the days that have any.
  Only what can be chosen now is listed, each time with a
  `label`, and the answer adds `timezone` (`{"id", "name"}`) and, for days, `last_day`. `"full": null` means not counted,
  not free.
- **The next free time:** `GET /forms/<handle>/availability?next=1` answers `{"next": {"date", "value", "label",
  "entry"?}}` or `"next": null`, the earliest time still free within 31 days from today, of the form's time from a schedule
  (`field` may be left out). Send the other fields the times depend on in `values`, but not the date or the time; without
  the person, the first 12 of the list are asked and `entry` says who. A theme asks it from the browser, so the page can stay
  cached, and keeps the owner's own words when nothing comes back.
- **Errors:** 422 for a question the form does not answer, 429 over 60 requests a minute per visitor, 503 with
  `Retry-After` when it is busy. None of them means full: the submit decides.
- **`GET /forms/<handle>/schema`** answers `availability` (`{"fields": [...], "shows_remaining": false}`, or `null`), `capacity_full`
  and `accepts_when_full` (the form keeps a waiting list).
- A submit the limit refuses answers 422 with `reason`: `full`, or `too_few_left` when fewer places are left than it asks
  for. One kept on the waiting list succeeds with `"overflow": true`.

### AI agents in the visitor's browser

An AI agent that runs in the visitor's browser (WebMCP) can fill a form on the page for them. Two switches per form,
on `create_form` and `update_form`, and the website's own "Tools for AI agents" setting (`update_settings` `agentTools`,
on by default) must be on as well:

| Setting | Default | What it does |
|---|---|---|
| `agent_fillable` | `true` | Agents may fill the form for the visitor. The visitor still presses Send. |
| `agent_autosubmit` | `false` | Agents may also send it without the visitor pressing Send. |

`agent_autosubmit` has an effect only on a form with no payment, no file field (also inside a repeater) and no CAPTCHA
the visitor must see: reCAPTCHA v3 is invisible and allowed, any other provider is not. `get_form` answers
`agent_may_submit` (whether an agent may send it, as far as the form goes) and `agent_submit_blocked_by`, what keeps an
agent from sending it whatever the switches say: `payment`, `file_field`, `captcha`, or null when nothing does. Turn it
on only where sending without a last look is harmless, such as a newsletter sign-up or a question, and ask the person
first.

An agent sends a form only through the page's own form, as a visitor would: CAPTCHA, the hidden spam trap, the rate
limits, the places left and every check the form makes apply unchanged. There is no other way in for an agent.

A submission an agent sent carries `via_agent: true` in `get_submission` and `list_submissions`, and a robot mark in
the panel. It is what the visitor's browser reported, not proof: a visitor can set it, so it grants nothing and is
no reason to trust or distrust the answers.

## Workflows

```json
{
  "name": {"l10n": true, "en": "Confirm booking"},
  "is_enabled": false,
  "trigger": {"event": "form.status_changed", "resource": {"type": "form", "form_id": 12}, "conditions": {"status": "confirmed"}},
  "actions": [
    {"type": "send_email", "to": "{{ email }}", "subject": {"l10n": true, "en": "Booking {{ reference_number }} confirmed"}, "body": {"l10n": true, "en": "See you on {{ day }}."}},
    {"type": "delay", "amount": 1, "unit": "days"},
    {"type": "send_email", "to": "{{ email }}", "subject": {"l10n": true, "en": "Reminder: booking {{ reference_number }}"}, "body": {"l10n": true, "en": "A reminder of your booking on {{ day }}."}}
  ]
}
```

Limits: 10 workflows per form, 10 per data list, 10 scheduled per website. A workflow is live when created unless
`is_enabled` is `false`. Create it disabled, show the person what it will send, and enable it with `update_workflow`
when they agree.

### Triggers

| Trigger | Shape |
|---|---|
| A form is submitted | `{"event": "form.submitted", "resource": {"type": "form", "form_id": 12}}`. With `"conditions": {"status": "waitlisted"}` it runs only on a submission created at that status: how to write to people who join a waiting list. |
| A submission's status changes | `{"event": "form.status_changed", "resource": {…}, "conditions": {"status": "confirmed"}}`. `status` is the one it gets, `from` the one it leaves; give either or both. Without `conditions` it runs on every change. `conditions` must be an object, never text, and name the form's status keys. |
| A place in a full form frees | `{"event": "form.capacity_available", "resource": {…}}`, on people waiting for it. See "Waiting list". |
| An out-of-stock item is back | `{"event": "form.waitlist_available", "resource": {…}}` |
| An entry changes | `{"event": "entry.created" \| "entry.updated" \| "entry.published" \| "entry.deleted", "resource": {"type": "data_list", "data_list_id": 7}}`. Imports do not trigger it. |
| A schedule | `{"event": "schedule.tick", "schedule": {"every": "hourly" \| "daily" \| "weekly", "at": "09:00", "weekday": 1, "timezone": "Europe/Berlin"}}`. `timezone` is required (an IANA zone). `weekday` is weekly only, with 0 = Sunday. |

`generate_reference`, `set_status`, `set_field` and `update_entry` need a submission, so they are refused under an
entry or schedule trigger.

### Values in templates

`{{ … }}` in actions reads:

- **A submission:** each answer by field id (`{{ email }}`), `{{ reference_number }}`, `{{ form.name }}`,
  `{{ form.handle }}`, and `{{ submission.id }}` / `status` / `created_at`. An `entity_reference` answer prints as its
  entry's title (`{{ product }}`), and `{{ product.title }}` or `{{ product.<field> }}` read its values; the same in
  `create_entry` and `set_field` text, where a lone `{{ product }}` copies the id, while an `http_request` gets the entry as
  data, so use `{{ product.title }}` there. `{{ durations.<field> }}` (also `{{ lengths.<field> }}`) is how many minutes the time in that `time`, `select` or `radio`
  field lasts: as the website's hours said when it was chosen, or as a choice such as `09:00-10:30` says, else 60. Use it for
  the end of a calendar event.
- **An entry trigger:** its field values, `{{ entry.title }}`, `{{ data_list.handle }}`.
- **A schedule:** `{{ schedule.date }}`, `{{ schedule.time }}`.
- **After a `find_submission` step:** `{{ found.<output_as>.<field> }}`.
- **The website:** `{{ site.name }}`, `{{ site.timezone }}` (`Asia/Riyadh`), `{{ site.timezone_name }}`
  (`Riyadh`, in the email's language), `{{ site.permanent_domain }}` (its in1s subdomain) and `{{ site.sender_email }}`
  (the address its email comes from). Only these five, and only in an email's
  subject and body and an `http_request` step's URL, headers and body, not in `to` or `reply_to`. A field with the id
  `site` takes the name over.

`{{ submission.created_at }}` is in UTC. In an email, print it in the website's time with
`{{ submission.created_at | in_timezone | date: '%d %b %H:%M' }}`. A `datetime` answer is already the website's local
time: print it with `date` alone.

What a visitor reads follows one rule, the words of their own submission page and the owner's emails: a day as
`{{ day | date: '%A %-d %B %Y' }}` (Friday 11 December 2026, in the email's language), a time with `| time_label` (the
language's own clock), and an amount with `| money_text: <currency>` (`$4,941.00`).

Email subjects and bodies are Liquid with a safe set of tags (`if`, `unless`, `case`, `for`, `assign`, `capture`).

### Actions

Settings sit directly on the action. Any action may add `"continue_on_failure": true`.

| Action | Settings | Notes |
|---|---|---|
| `generate_reference` | `prefix` (required), `pad_length` (default 5) | Gives the submission `BK-00042`. Runs within the submit. |
| `send_email` | `to` (required unless `to_team`; addresses or `{{ field }}`, comma-separated, at most 5: more is refused when the workflow is saved), `to_team` (on a form's workflow, `true` also sends it to the people the form's own new-submission email goes to), `reply_to`, `subject`, `body` (required; text or `l10n` map, Liquid), `attachments` ("Files in an email" below) | Newlines in the body become line breaks; a plain-text copy is sent with the HTML, in the website's branded layout unless `update_email_sender` turned `branded_layout` off. 100 a minute per site. A blank optional recipient skips the step. When the form's CAPTCHA is not running, emails to an address a visitor types (a recipient holding a placeholder) are limited: 5 an hour per visitor, 30 an hour per site, 10 a day per address. A refused one fails the step with the reason (the steps after it still run) and is sent on `retry_workflow_run`; an address written in the step is still sent to. Turn on CAPTCHA for forms whose workflows email the visitor. |
| `create_entry` | `data_list` (handle, required), `title` (template), `field_mapping` `{"<entry field>": "{{ answer }}"}`, `is_published` (default `true`) | Values a field refuses are left out and logged as warnings. Fires `entry.created`. |
| `update_entry` | `reference_field` (the form field holding the entry id, or rows holding it), `operations` `[{"field": "stock", "operation": "decrement", "value_field": "qty", "min_value": 0}]` (`increment`, `decrement`, or `set` with `value_field` or `value`), `validate_before_submit` | Stock, seats, counters. `validate_before_submit: true` refuses the submission when the step would fail (sold out). |
| `set_status` | `status` (required), `conditions` (the field-condition shape, every operator allowed) | Skips when the conditions don't match. Follows `status_transitions` and the form's `capacity`: a move either refuses fails the step with the reason. |
| `set_field` | `field` (not calculated), `value` (literal or template) | Runs within the submit. A value that needs a place the form's `capacity` does not have left fails the step and is not written. |
| `find_submission` | `form_handle`, `filters` `{"status": "paid", "data.email": "{{ email }}"}`, `order`, `direction`, `output_as` | Makes `{{ found.<output_as>.<field> }}` available to later steps. |
| `delay` | `amount`, `unit` (`minutes`, `hours`, `days`), `while_status` | 1 minute to 30 days. The steps after it run later; with `while_status: true` only if the submission is still at the status the workflow ran for. |
| `http_request` | `method`, `url` (starts with a literal `https://` or `http://` host; values may fill the path and query), `headers` (up to 20), `body` (JSON text for POST/PUT/PATCH, values inside quotes), `sign` | 10-second timeout, no redirects, up to 3 attempts, 120 a minute per site. Private addresses are refused. `sign: true` adds an HMAC signature with the workflow's secret (`rotate_workflow_signing_secret`). Sends data outside: ask first. |

### Files in an email

`attachments` on a `send_email` step is a list of at most 3 files, at most one of them a calendar:

```json
[{"type": "csv", "name": "Booking {{ reference_number }}", "body": "Name,Day\n\"{{ name }}\",\"{{ day }}\""}]
```

| `type` | File | Its text |
|---|---|---|
| `calendar` | `.ics` | Start every line with its property name. Needs a `DTSTART` line that fills in to a real date or time. |
| `contact` | `.vcf` | Start every line with its property name. |
| `csv` | `.csv` | Separate cells with commas and put each value inside quotes: `"{{ name }}"`. |
| `text` | `.txt` | Any text. |

- **`name`** is text or Liquid, not translatable, without its ending: the type adds it. At most 100 bytes with the ending;
  characters a file name cannot hold become spaces, and a second file of the same name gets `-2`.
- **`body`** is Liquid over the email's own values, one text or an `l10n` map, at most 64 KB per language. A filter that
  does not exist is refused on save.
- **Filled in to nothing, a file is not sent.** Put `{% if day != blank %}…{% endif %}` around one that needs an optional
  answer.
- **A file that cannot be built is left out and the email still goes**: over 100 KB once filled in, over 5 seconds for all
  the files together, or a start that is not a date. The step completes with a warning that names the file and the reason
  (`list_workflow_runs`).
- In a CSV file, a cell that a spreadsheet would run as a formula gets a leading `'`.

A calendar invite, for a form with the fields `name`, `email`, `day` (date) and `time` (time), an hour long:

```liquid
{% if day != blank and time != blank %}
{% assign start = day | append: 'T' | append: time | in_timezone: 'UTC' %}
{% assign end = start | date: '%s' | plus: 3600 | in_timezone: 'UTC' %}
BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//in1s//EN
METHOD:REQUEST
BEGIN:VEVENT
UID:submission-{{ submission.id }}@{{ site.permanent_domain }}
DTSTAMP:{{ 'now' | in_timezone: 'UTC' | date: '%Y%m%dT%H%M%SZ' }}
SEQUENCE:0
DTSTART:{{ start | date: '%Y%m%dT%H%M%SZ' }}
DTEND:{{ end | date: '%Y%m%dT%H%M%SZ' }}
SUMMARY:{{ form.name | calendar_text }} - {{ site.name | calendar_text }}
ORGANIZER:mailto:{{ site.sender_email }}
ATTENDEE;RSVP=FALSE:mailto:{{ email }}
STATUS:CONFIRMED
END:VEVENT
END:VCALENDAR
{% endif %}
```

- **When the time is a choice** (`09:00-10:00`, `2-3 PM`), take its hour first: `{% assign hour = time_slot | start_time %}`,
  then join `hour` to the day. `start_time` gives `HH:MM`, or nothing when the hour is not clear (`9-10`).
- **When the time comes from a schedule**, or each choice says its end, use its real length instead of `3600`:
  `{% assign seconds = durations.time | times: 60 %}`, then `plus: seconds`.
- **Text goes through `calendar_text`**; an address after `mailto:` does not.
- **To change or cancel the event** from a later email, keep the same `UID` and send a higher `SEQUENCE`:
  `SEQUENCE:{{ 'now' | date: '%s' | minus: 1700000000 }}`. A cancellation also has `METHOD:CANCEL` and
  `STATUS:CANCELLED`, and keeps its `DTSTART`.
- **A website with no sending address of its own** (`get_email_settings`) sends the file as `METHOD:PUBLISH` without its
  `ATTENDEE` lines: an event the person can add, not an invitation.

### A QR code in an email

`<img src="{{ reference_number | qr_image_url }}" alt="Your booking code" width="200">` in the body shows a text as a QR
code. The text is readable in the picture's address and nothing is stored, so never put a secret in it. Text over 500
bytes, or none, gives no address: put `{% if reference_number != blank %}` around the image. On a page, use `qr_code` (the
theme skill).

### Runs

`list_workflow_runs` shows each run's status and steps. A failed run with no `retry_blocked_reason` can be retried
with `retry_workflow_run`, which re-runs only the failed steps; a failed `send_email` sends then. A status change made
by a workflow runs that status's workflows once per chain, so loops stop on their own.

## Putting a form on the site

A theme section with a `form` setting renders it: set that setting to the form's handle with `upsert_section`. Theme
authors: [the theme skill's data-list templates reference](../../in1s-theme-development/references/data-list-templates.md)
covers `{% form %}`, places left, `form.session` and `submissions_for`.

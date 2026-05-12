# Tag taxonomy

Every tag in any `<outline category="...">` of `feeds.opml` MUST start with one of the prefixes below. Adding a new prefix or a new enumerated leaf value requires a separate PR amending this file before any feed PR may use it.

## Allowed prefixes

- `/country/<iso2>` — country, ISO 3166-1 alpha-2 lowercase. Open prefix; any 2-letter lowercase leaf accepted. Examples: `/country/za`, `/country/fr`, `/country/de`, `/country/us`, `/country/gb`, `/country/jp`.
- `/region/<name>` — supranational region. Open prefix; any kebab-case leaf accepted. Examples: `/region/africa`, `/region/europe`, `/region/asia`, `/region/latam`, `/region/mena`.
- `/topic/<slug>` — subject-matter topic. Initial allowed slugs: `news`, `politics`, `science`, `technology`, `cryptography`, `computer-science`, `privacy`, `business`, `economics`, `health`, `climate`, `culture`, `sports`, `books`, `arts`, `movies`, `television`, `theater`, `food`, `fashion`, `obituaries`, `opinion`, `sunday`, `ny`.
- `/source-type/<kind>` — content medium. Initial allowed: `video`, `podcast`, `blog`, `wire`, `magazine`, `newspaper`.
- `/public-broadcaster` — flag for state/public-funded broadcasters (BBC, ARTE, NPR, etc.). No leaf segment.

## Rules

- Every `<outline>` MUST carry at least one `/country/*` OR `/topic/*` tag. Sources lacking either are not useful for niche timelines.
- Leaf segments must be lowercase, kebab-case, no spaces. The leaf is what gets used downstream as a hashiverse hashtag.
- Each source appears once with its full tag set; multi-tagging (one source relevant to multiple countries / topics) is the whole point.

## Adding a new prefix or enumerated value

1. Open a separate PR that only touches `tag-taxonomy.md`.
2. Justify the addition: why is this category missing, what sources will use it.
3. Once merged, subsequent feed PRs may use the new value.

# news-feeds

Canonical list of RSS / Atom sources that the [news-agent](https://github.com/hashiverse/news-agent) framework is allowed to mirror into Hashiverse posts.

This repo is purely editorial. Contributions are welcome from journalists, researchers, librarians, and anyone with a feed worth mirroring.

## How to add a feed

1. **Find the feed's RSS or Atom URL.** It's usually linked from the publisher's site footer, or at `/feed/`, `/rss`, or similar.
2. **Open [`feeds.opml`](feeds.opml) in the GitHub web UI** and click the pencil (edit) icon at the top right.
3. **Add a new `<outline>` line** inside `<body>`, choosing tags from [`tag-taxonomy.md`](tag-taxonomy.md). Submit your change as a pull request — a template will guide you through the four fields.

CI will validate your change automatically. Reviews are best-effort — expect days, not minutes.

For the editorial criteria and more detail on tag choices, see [`CONTRIBUTING.md`](CONTRIBUTING.md).

## How this list is consumed

The `news-agent` daemon clones this repo into its local cache, refreshes occasionally, parses `feeds.opml`, and mirrors each source's items as posts on the Hashiverse network. Tags become hashtags on each post. Editorial PRs land here, then propagate to every bot operator on their next refresh — no coordinated release needed.

## License

Released under [CC0 1.0 Universal](LICENSE) — public domain dedication. Use the curated list, the taxonomy, and the validator however you like, with no attribution required.

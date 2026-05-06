# Contributing to news-feeds

Thanks for contributing a feed. Open a PR against `main` that edits only `feeds.opml` (or, for taxonomy changes, only `tag-taxonomy.md`). CI will validate the structure automatically.

## PR fields

The pull request template asks for four pieces of information:

1. **Source identity** — the `text=`, `xmlUrl=`, and `htmlUrl=` attributes for the new `<outline>`.
2. **Tag set** — chosen from [`tag-taxonomy.md`](tag-taxonomy.md). To add a new tag prefix or a new enumerated value (a new topic, source-type, etc.), open a separate PR amending `tag-taxonomy.md` first; that PR is reviewed independently before any feed PR may use the new value.
3. **Why this source?** — one paragraph justifying the source under the public-interest framing below.
4. **Liveness pre-check** — optional. CI does not fetch external URLs (see below); if you want to confirm reachability locally, paste a `curl -I <xmlUrl>` line.

## Editorial criteria

A source is suitable if it meets all of:

- **Reputable journalism, expert-led education, or public broadcasting.** Personal essays and project blogs of recognised practitioners are fine; pure aggregators and engagement-farm sites are not.
- **Public-interest framing.** Not promotional, not pure marketing, not user-generated.
- **Stable feed URL.** Publisher-controlled, not expected to rotate or 404 within months.
- **Discoverable canonical web URL.** The `htmlUrl` should land readers on the publisher's own site.
- **No paywall in the feed itself.** The feed must contain at least the title and a free-to-read summary.

## What CI checks

`validate_opml.py` runs on every PR and verifies:

- The XML parses and the root is `<opml version="2.0">`.
- Every `<outline>` has non-empty `text`, `xmlUrl`, `htmlUrl`, `category`, and `type="rss"`.
- Every tag in every `category` is allowed by `tag-taxonomy.md`.
- Every `<outline>` carries at least one `/country/*` OR `/topic/*` tag.
- No two outlines share the same `xmlUrl`.

CI does **not** fetch external URLs. Liveness is detected at runtime by the bot framework consuming this list, and dead sources are removed by maintainers via normal PRs once reported.

## Running the validator locally

```
python validate_opml.py feeds.opml
```

Python 3.11+ stdlib only — no third-party dependencies.

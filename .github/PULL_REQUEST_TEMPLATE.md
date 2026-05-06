<!-- Thanks for contributing a feed. Please fill in each section below. CI will validate the structural correctness of your change. -->

## Source identity

- `text=` — display name (e.g. "BBC News — Africa")
- `xmlUrl=` — feed URL
- `htmlUrl=` — publisher's canonical web URL

## Tag set

List the tags you've chosen, one per line. Tags must come from `tag-taxonomy.md`. If your source needs a new prefix or a new enumerated value, open a separate PR amending `tag-taxonomy.md` first.

```
/country/...
/topic/...
```

## Why this source?

One paragraph: why does this source belong on the canonical list under the public-interest framing in `CONTRIBUTING.md`?

## Liveness pre-check (optional)

CI does not fetch URLs. If you'd like to confirm yours is live, paste the result of:

```
curl -I <your xmlUrl>
```

# Contributing

Thanks for helping make WorkWorth better.

## Ground rules

- **No invented numbers.** Fee presets must link to the provider's official
  pricing page and carry the date they were checked. No market-rate claims,
  testimonials, user counts or ratings without a real source.
- **Everything runs in the browser.** No accounts, databases, tracking or
  paid services. Saved data stays in the visitor's local storage.
- **Show the working.** Every tool page keeps its formula, a labelled
  worked example and FAQs.
- **Accessible by default.** Labels on every input, visible focus, 44px
  touch targets, contrast-checked colours, reduced-motion support.

## Working on the site

```bash
python3 tools/build_site.py     # regenerate public/ from tools/
node --test tests/calculators.test.mjs
python3 tools/check_site.py     # links, metadata, schema, labels
python3 -m http.server 3000 --directory public
```

Page copy lives in `tools/site_data.py` (tools) and `tools/guides.py`
(guides). Calculator math lives in `public/assets/js/calculators.mjs` and
must stay pure and tested. Commit the regenerated `public/` output with
your change — CI checks that it matches.

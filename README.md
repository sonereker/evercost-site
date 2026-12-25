# evercost.app

The website of [Evercost](https://evercost.app). GitHub Pages publishes the `site/` folder on every push to `main`.

The pages in `site/` are built, so change the text in `content/` and then run:

```sh
python3 build.py
python3 check.py
```

The Mac window on the homepage is a screenshot of the app with made-up expenses, `site/mac.webp`. In dark mode, and on the other pages, the app windows are drawn in HTML by `drawings.py`, with sizes from the app and made-up expenses. Their styles are in `content/app.css`. The icons are from [Lucide](https://lucide.dev).

`site/site.css`, `site/site.js`, `site/calculator.js` and the pictures are edited in place.

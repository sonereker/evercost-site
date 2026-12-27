# evercost.app

The website of [Evercost](https://evercost.app). GitHub Pages publishes the `site/` folder on every push to `main`.

The pages in `site/` are built, so change the text in `content/` and then run:

```sh
python3 build.py
python3 check.py
```

The Mac, iPhone and iPad on the homepage are screenshots of the app with made-up expenses: `mac`, `iphone` and `ipad` in `site/`, each with a `-dark` version. The other pictures and the app windows on the other pages are drawn in HTML by `drawings.py`, with sizes from the app and made-up expenses. Their styles are in `content/app.css`. The icons are from [Lucide](https://lucide.dev).

`site/site.css`, `site/site.js`, `site/calculator.js` and the pictures are edited in place.

# evercost.app

The website of [Evercost](https://evercost.app). GitHub Pages publishes the `site/` folder on every push to `main`.

The pages in `site/` are built, so change the text in `content/` and then run:

```sh
python3 build.py
python3 check.py
```

The Mac window on the homepage can be used: `drawings.py` draws its first look, and `site/home.js` redraws it from the same made-up expenses. The iPhone and iPad are screenshots of the app: `iphone` and `ipad` in `site/`, each with a `-dark` version. `android-phone` and `android-tablet` are the same for Android. `mac` is only used in `preview.png`. The other pictures and windows are drawn in HTML by `drawings.py`, with sizes from the app. Their styles are in `content/app.css`. The icons are from [Lucide](https://lucide.dev).

`site/site.css`, `site/home.css`, `site/site.js`, `site/home.js`, `site/calculator.js` and the pictures are edited in place.

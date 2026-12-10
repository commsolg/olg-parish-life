# Parish Life · Vida Parroquial

The photo slideshow for the OLG Helotes Parish Life page. When someone taps to the next photo, the event title and caption change to match.

Live page: https://commsolg.github.io/olg-parish-life/

## Each week: drop in photos

1. Open the **`events`** folder.
2. Open the folder for the event (for example `01-matlachines-pilgrimage`).
3. Click **Add file → Upload files**, drag Father's photos in, and click **Commit changes**.
4. Wait about 1–2 minutes. The slideshow updates by itself.

iPhone photos (including HEIC) are fine. They're resized automatically so the page loads fast.

## Add a new event

1. In the `events` folder, click **Add file → Create new file**.
2. Name it like `08-posada/caption.txt` (the number sets the order; typing the `/` makes the folder).
3. Paste this and fill it in:

```
Title: Christmas Posada
Text: One or two warm sentences about what happened.
Español: Una línea en español.
```

4. Commit, then upload the photos into the new folder.

## Change the week

Edit **`week.txt`** (for example `Week of December 14`).

## Clear out old weeks

Open an old event folder, open each file, and use the **trash icon** to delete it. When a folder has no files left, it disappears.

## Put it on the eCatholic page (one time only)

Add an HTML / custom code module on the Parish Life page and paste:

```html
<iframe src="https://commsolg.github.io/olg-parish-life/" title="Parish Life photos" style="width:100%;height:1150px;border:0;" loading="lazy"></iframe>
```

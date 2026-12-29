# The Lush Theory website

## Put it online
- Netlify drag and drop: drop the `public` folder onto the site's Deploys page.
- Netlify from GitHub: replace the old files with this whole folder. `netlify.toml` publishes `public`.
- Preview on a computer: open `public/index.html`.

## Change something
Edit, then run `python3 build.py` (Python 3, nothing to install).
- Phone, address, hours, rating, web address: `data/salon.json`
- Services: `data/services.json`
- Prices and photos: `data/extras.json`
- Page text: `build.py`. Design: `public/styles.css`.
Do not edit the .html files directly; the build overwrites them.
If the opening hours change, also search `build.py` and `public/app.js` for "10 am", "9 pm" and "20:30".

## Check with the salon before launch
- Hours (10 am to 9 pm daily) and the 4.9 / 87 rating come from the Google listing on 29 December 2026.
- The map pin (28.5993882, 77.0818948) comes from the Google listing. Open it on a phone and confirm it is the right door.
- Who performs laser, peels and microneedling, and what rules apply to them in Delhi.
- Advice on the service pages (laser preparation, keratin, bridal timing).

## Do after launch
1. In Google Business Profile, set the phone to 70425 20220 and the address to
   RZF-70, 1st Floor, Karan Tower, Near KGN Biryani, Palam Dabri Road, New Delhi 110045.
   Then add the website link and real photos.
2. Put the website link in the Instagram bio.
3. Add the site to Google Search Console and submit `sitemap.xml`.
4. If you buy a domain, change `base_url` in `data/salon.json` and rebuild.

## Not set up
Visit and tap counting needs an analytics account. Buttons already carry `data-track`
names and send events if Google Analytics (`gtag`) is added.

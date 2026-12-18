# Cashflow

A personal finance dashboard that runs entirely in your browser. Import the CSV, OFX or QFX files your bank lets you download, then see:

- income against spending for a week, month, year or any dates you pick
- spending by category, with every purchase one tap away
- monthly budgets and how much is left to spend this month
- recurring charges, when they're next due and price increases
- a calendar of spending, projections and ideas for saving

Your files are read on your own device and kept in that browser's storage. There is no account, and nothing is uploaded unless you link two devices.

## Same data on your phone and laptop

On your laptop, go to **Your data** → **Show a link code**. On your phone, open Cashflow, go to **Your data** → **Scan or enter a code**, and scan the QR code or type the code. From then on, both devices keep the same transactions, categories, rules and budgets.

The devices don't need to be open at the same time. Each one leaves its latest data on free public MQTT relays (HiveMQ, with EMQX and Eclipse Mosquitto as backups), locked with AES-256 using a key made from the link code, and the other device picks it up there. Without the code nobody can read it. **Unlink** removes it from the relays. You can also move data with **Save a backup** and open the file on the other device.

## Install it as an app

Open the site on your phone, then:

- **Samsung Internet:** tap the install icon in the address bar, or open the menu and pick *Add page to* → *Home screen*.
- **Chrome on Android:** tap ⋮ → *Install app*.
- **iPhone:** Safari → Share → *Add to Home Screen*.

Once installed it works offline, and you can share a downloaded bank file to Cashflow from the Share menu.

## Source code

The whole app is one file, [`_source/index.html`](_source/index.html). The files in the repository root are the website copy that GitHub Pages serves. To change the app:

1. Edit `_source/index.html`.
2. Run `python3 _source/build.py`. It writes the root `index.html` and `sw.js`, and stamps `sw.js` with a new version so installed apps update.
3. Commit `_source/index.html` together with the rebuilt `index.html` and `sw.js`.

`_source/make_icons.py` redraws the icons. GitHub Pages skips folders whose names start with an underscore, so `_source` isn't served on the website.

This is not financial advice.

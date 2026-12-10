# KitLedger — global utility web tools (v1)

A static, dependency-free utility site: 11 tools, 1 hub, 3 legal/info pages, sitemap and robots.
Everything is plain HTML + one CSS file + one small JS file. No CDN, no build step, no backend.

```
webtools-site/
├── index.html                        Hub — tool cards, positioning, internal links
├── youtube-rpm-calculator.html       Long-form vs Shorts revenue, CPM→RPM, after-tax
├── sponsor-rate-calculator.html      Sponsorship quote from views/engagement/niche/format, usage & exclusivity, implied CPM
├── freelance-margin-tax-calculator.html Platform fees, refunds, W-8BEN withholding, tax reserve, keep rate
├── timezone-planner.html             Multi-zone conversion, DST, 24h overlap grid, .ics export
├── video-aspect-bitrate.html         Aspect ratio, file size from bitrate, upload time, bitrate table
├── password-entropy-tool.html        Entropy check, crack times, CSPRNG password/passphrase generator
├── kpop-goods-customs-calculator.html Landed cost (2026 duty/VAT/carrier fees), prepaid vs on-delivery, group-order split
├── kfood-menu-allergy-guide.html     Korean allergy/diet/spice card to show a server + 48-dish heat & allergen explorer
├── kbeauty-routine-ingredient-checker.html 14-actives conflict checker + thinnest-to-thickest AM/PM layering builder, 7-night plan
├── korea-entry-keta-earrival-checker.html  Visa / K-ETA / e-Arrival card decision + dated filing window, 22 exempt countries, 2026–2027 rules
├── vertical-shorts-safe-zone-checker.html  Local image → 9:16 canvas with top/bottom/right safe-zone overlays, caption fit check, PNG export
├── about.html                        Who/how/why + contact
├── privacy.html                      AdSense-ready policy (cookies, GDPR/CCPA, opt-outs)
├── terms.html                        Terms of use
├── sitemap.xml                       15 URLs
├── robots.txt                        Allow all + Mediapartners-Google/AdsBot-Google + sitemap
├── assets/style.css                  Design system, responsive, light/dark
├── assets/site.js                    Theme toggle, mobile nav, tabs, copy, formatting helpers
└── README.md                         This file
```

## Deployment state (2026-12-09)

The site is live on GitHub Pages at **https://kitledger-app.github.io** — repository
`kitledger-app/kitledger-app.github.io`, branch `main`, root folder. All absolute URLs
(canonical, `og:url`, JSON-LD `url`, `sitemap.xml`'s 15 `<loc>` entries, `robots.txt`) use that
origin, and the contact address on `about.html`, `privacy.html` and `terms.html` is
`osckingka@gmail.com`.

Remaining before monetisation:

1. **AdSense publisher ID** — the loader is still a comment in every `<head>`, and each ad slot
   shows its "Advertisement" label only. Paste the real loader with the publisher ID after the
   site is added to AdSense (see next section).
2. **Brand name.** The brand is **KitLedger** (chosen 2026-12-08; see the naming note at the end of
   this file). It appears in the header/footer of all 15 pages, `<title>` tags, `og:site_name`,
   JSON-LD `name`, `robots.txt` comment, and the `.ics` UID domain in `timezone-planner.html`. If
   the name ever changes, replace it everywhere in one pass:
   ```bash
   grep -rl "KitLedger" . | xargs sed -i 's|KitLedger|YOURNAME|g'
   grep -rl "kitledger" . | xargs sed -i 's|kitledger|yourname|g'
   ```
3. **Governing law.** `terms.html` §12 names no jurisdiction yet; add the operator's country once
   decided.

If a custom domain is ever attached, replace every `https://kitledger-app.github.io` in one pass
(the canonical links, the 15 sitemap entries and the robots sitemap line) and add a `CNAME` file.

## Turning on AdSense

Each page already reserves ad space in labelled slots and has a comment in `<head>` where the loader goes.

1. In `<head>` of **every** page, replace the AdSense comment with your loader:
   ```html
   <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-XXXXXXXXXXXXXXXX" crossorigin="anonymous"></script>
   ```
2. In **every** `<aside class="ad-slot">`, replace the `<span class="ad-label">Advertisement</span>` with one ad unit:
   ```html
   <ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-XXXXXXXXXXXXXXXX"
        data-ad-slot="0000000000" data-ad-format="auto" data-full-width-responsive="true"></ins>
   <script>(adsbygoogle = window.adsbygoogle || []).push({});</script>
   ```
3. Keep the slot wrapper: it reserves layout height and prevents content jumping (a Core Web Vitals issue).
4. Submit `https://YOURDOMAIN.com/sitemap.xml` in Google Search Console, then add the site in AdSense → Sites.

Placement notes: 2 slots per tool page (below the intro, mid-article), 2 on the hub. No ads inside results or beside the calculator form — that keeps the "value first" layout AdSense reviewers look for and avoids accidental-click risk.

## Deploying

Live on GitHub Pages: `kitledger-app/kitledger-app.github.io`, deploy from branch `main`, folder `/`.
To publish an update:

```bash
git add -A && git commit -m "Update KitLedger" && git push origin main
```

GitHub rebuilds within a minute or two; check the Pages build with
`gh api repos/kitledger-app/kitledger-app.github.io/pages/builds/latest`.
Netlify / Cloudflare Pages also work: drag the folder in, no build command, publish directory `/`.

## What was verified locally

- **Link integrity:** every relative `href`/`src` resolves; no broken paths, no absolute localhost references.
- **HTML:** 15 pages parsed; no duplicate `id` values; each page has exactly one `<h1>`, a title, a meta description and a canonical; every page's main navigation links to all 11 tools.
- **JavaScript:** every inline script passes a syntax parse; every `getElementById` / `TB.val` reference resolves to an element that exists on that page.
- **JSON-LD:** all blocks parse as valid JSON.
- **Math:** the example figures printed on each page were recomputed independently (Python) and match the page logic:
  - sponsor rate: 60,000 views × $40 integration × 1.3 niche × 1.15 engagement → $3,588 per video, $59.80 implied CPM; 12,000 views dedicated at 1.5 × 1.30 → $1,638; 6 Shorts at 400,000 views, 0.85 bundle, 25% usage → $20,808.
  - freelance margin: $4,000 Gumroad month → $3,528 net revenue, $2,732 profit, $2,049 take-home (51.2%); $2,500 AdSense → $1,537.50 (61.5%); $6,000 Fiverr at 20% → $2,373 (39.6%).
  - video: 1080p30 8 Mbps + 192 kbps × 10 min = 614 MB; 4K60 68 Mbps × 30 min = 15.4 GB; 1080×1920 60fps × 60 s = 91 MB.
  - timezone: KST 22:30 → 08:30 EST / 05:30 PST / 13:30 UTC in December; 09:30 EDT / 06:30 PDT in July; NY 10:00 → 00:00 KST next day.
  - password: "Summer2024!" → ≈17 bits (weak); 16 random chars → ≈105 bits; six-word passphrase → ≈57 bits.
  - kpop customs: 3 × $18 albums + $28 shipping to the US → $6.75 duty (12.5% floor), $105.75 landed with a $17 DHL fee; two $22 albums to Germany → €3 + €2 per line, $89.10 prepaid vs $107.20 on DHL delivery; five-person group order ($300 goods, $120 shipping, $75 duty, split by weight) → $558.85 collected, $172.04 / $68.32 for the heaviest and lightest.
  - K-food: the 48-dish dataset was generated from one Python source and executed in QuickJS with a DOM stub. All 32,768 combinations of the 15 restriction checkboxes render without error, and the 16 spice × party-size outputs are all distinct. The explorer's filters were checked against counts computed independently in Python: 14 dishes at heat 0, 11 at 1, 7 at 2, 13 at 3, 1 at 4, 2 at 5; soy in 40 dishes, wheat 25, egg 19, sesame 18, fish 14, pork 12, beef 11, shellfish 10, dairy 3, nuts 1; 33 solo-portion dishes; shellfish-free + heat ≤3 + solo = 26; meat- and seafood-free as served = 3; vegan as served = 0.
  - K-beauty: the 14-actives rule set and the layering builder were executed in QuickJS with a DOM stub. All 16,384 checkbox combinations render without error; for a sample of them the number of rendered conflict cards equals the number of rule pairs selected, and every card's severity label matches its rule. Retinol never appears in the morning table, L-ascorbic acid never in the evening table, and for each of the five skin types the seven-night plan keeps retinol and acid nights disjoint (normal/oily 3 retinol + 2 acid; dry 2 + 2; sensitive 2 + 1). The page was also rendered in headless Chromium at 1440/1280/1200/1120/1101/1100/1000/900/390 px in both themes: no horizontal overflow, the navigation stays on one row above 1100 px, and the preset, skin-type, step and copy controls all behave.
- **Browser rendering:** `kbeauty-routine-ingredient-checker.html` was rendered in headless Chromium from `file://` at nine widths and in both themes (see above). The other pages were checked as documents only — this environment blocks loopback addresses, so serving the folder over HTTP and clicking through the tabs, sliders, copy buttons and the `.ics` download on your machine is still worth one pass.

## Maintenance that will age

| Item | Where | Refresh |
| --- | --- | --- |
| YouTube revenue shares / recommended bitrates | youtube-rpm-calculator.html, video-aspect-bitrate.html | Yearly, or when YouTube updates its help docs |
| Platform fee presets / US treaty rate | freelance-margin-tax-calculator.html | When Stripe, Gumroad, Fiverr, Patreon or YouTube change fees, or a treaty rate changes |
| Customs thresholds, duty floors, EU per-item charges, VAT rates | kpop-goods-customs-calculator.html | Quarterly, and whenever CBP, USTR, the Commission, HMRC, Japan Customs, CBSA or the ATO publish a change |
| Dish heat levels and allergen lists (recipes and menus vary by region and restaurant) | kfood-menu-allergy-guide.html | Yearly, or when a reported dish looks wrong |
| Ingredient conflict rules and pH conventions (actives, buffering, layering order) | kbeauty-routine-ingredient-checker.html | Yearly, or when a reported pairing looks wrong |
| Korea entry rules: e-Arrival card window/validity, K-ETA exemption expiry, 22-country list, fees | korea-entry-keta-earrival-checker.html | Quarterly, and immediately after any Ministry of Justice notice |
| Safe-zone margins (interface layouts change with app versions and devices) | vertical-shorts-safe-zone-checker.html | Yearly, or when a preset looks wrong on a current phone |
| "Updated" badge dates | all tool pages | When logic changes |
| sitemap `lastmod` | sitemap.xml | On content changes |
| Daylight-saving rules | handled by the browser's tz data | No action |

## Deliberate design choices

- **Optional ads, one analytics tag, no other third parties.** Google Analytics 4 (`G-7N9DW6NVB7`) counts page views on all fifteen pages; Google AdSense is the only other external script, and only once ads are approved. Both are disclosed in `privacy.html` (section 3 for analytics, section 5 for ads) with opt-out paths. No GTM container: the stream also created `GTM-TJGK5PQ8`, and loading both would double-count page views.
- **No web fonts.** System font stack only — faster, and the tools work offline.
- **Eleven tools plus Home in one navigation.** Adding the ninth tool pushed the header past a single row at 1120 px, so the nav links are set at .76rem/6px padding and the hamburger takes over below 1100 px. With eleven the row is tighter still and wraps to a second line in some viewports above 1100 px; `flex-wrap` keeps it usable. All in `assets/style.css`.
- **No brand names on the skincare page.** Only generic ingredient names and the seven step categories appear, so the page cannot be read as an endorsement and no trademark is used.
- **Brand-free spice scale.** The K-food heat index is anchored to "an ordinary Korean instant noodle soup" rather than any named product, so the page contains no brand or franchise marks at all.
- **Theme in `localStorage`** under `tb-theme`, with a `prefers-color-scheme` fallback and an anti-flash inline script in `<head>`.
- **Each page stands alone.** Save any `.html` plus `assets/` to disk and it still works.

## Retired pages (2026-12-08)

`compound-interest-calculator.html` and `salary-hourly-converter.html` were removed from this site because
English versions of both are already published on the partner site (`lifetool82kr.github.io`), and running two
near-identical pages splits search rankings. Their replacements are `sponsor-rate-calculator.html` and
`freelance-margin-tax-calculator.html`. The retired files are kept outside the deployable tree in
`../webtools-archive/2026-12-08-retired/` for reference.

## Brand name decision (2026-12-08)

**KitLedger** is the brand. It replaced the working title `ToolBench`, which is used by other
sites, and was picked over the two other candidates after a search of existing products:

- **MetricDeck** — an App Store analytics app, a paid agency-reporting SaaS (listed on Capterra)
  and a Webflow template already use the name in marketing-analytics software.
- **CalcBench** — a financial-data platform running since 2011 (SEC/XBRL filings, used by banks
  and auditors) has held the name for 14 years; the closest conflict of the three.
- **KitLedger** — the namesakes are small and in unrelated fields (a UK shop selling AI prompt
  kits, an iPhone equipment-inventory app, archived JSR packages). No calculator or utility
  site uses it.

Before spending on a logo, a domain purchase or ad creatives, run a formal trademark search
(USPTO TESS, EUIPO, KIPRIS) for the class you would register in (class 9/42 for software and
web services). Nothing here is legal clearance — it is a collision check.

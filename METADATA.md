# Web metadata

How every web page names and describes itself, in the products of Tenebris Forge and in the
owner's personal apps. [`scripts/metadata.py`](scripts/metadata.py) checks a running page against
it. `Brand` is the name people read: Tenebris Forge, Arcaforge, Forja.

## Profiles

| Profile | For | Search engines | Link preview |
|---|---|---|---|
| `public` | A launched site or product | Indexed | Complete |
| `unlisted` | Staging, or a product before its launch | `noindex, nofollow` | Complete |
| `private` | Personal apps, admin, account pages | `noindex, nofollow` | None |

## Titles

| Page | Title |
|---|---|
| Home of a public product | `Brand · short line that says what it is` |
| Any other page | `Page · Brand` |
| A page inside an area | `Page · Area · Brand` (`Depósitos · Admin · Arcaforge`) |
| A named thing | `Its name · Brand` (`Sapphire · Arcaforge`) |

- The separator is always ` · ` (space, middle dot, space). Never `|` or `-`.
- 65 characters at most. The specific part comes first, except on the home page.
- Sentence case, in the language of the page. The brand is never translated.
- Every page has its own title, the same name as in the navigation. No counters, emoji or personal
  data (a private page never puts a message, an amount or a person's name in its title).

## Every page

| Field | Rule |
|---|---|
| `<html lang>` | `pt-BR` by default; the real language of the page otherwise |
| `description` | One or two sentences with what the page offers, 50 to 160 characters, one per public page. A private app may use a single one |
| `theme-color` | The app's background colour, equal to the manifest's `theme_color` |
| `color-scheme` | The schemes the app supports (`dark` today) |
| `application-name`, `apple-mobile-web-app-title` | The brand |
| Icons | SVG or PNG favicon and an `apple-touch-icon` of 180 px, from the brand's kit |
| Manifest | `id`, `name` and `short_name` (the brand), `description`, `lang`, `start_url`, `scope`, `display`, `background_color`, `theme_color`; icons of 192 and 512 px, and a separate `maskable` one when the kit has it |

## Public and unlisted pages

- **Canonical:** the absolute address, without tracking parameters. `hreflang` only when each
  language has its own address.
- **Open Graph:** `type`, `site_name` (the brand), `title` and `description` equal to the page's,
  `url` equal to the canonical, `locale` (`pt_BR`), and `image` with `alt`, `width` and `height`.
- **Image:** 1200x630, under 600 KB, PNG or JPEG (WhatsApp does not always show others). Its address
  changes when the image does (`?v=<hash>`). Brand, one short line and the product itself; nothing
  important near the edges.
- **X:** `twitter:card` is `summary_large_image`.
- **JSON-LD** on the home page: `Organization` for the company; `WebSite` for a product, with the
  company as `publisher`.

## Search engines

- A `public` site has `/robots.txt`, which points to `/sitemap.xml`. The sitemap lists only public
  pages that may be indexed.
- Account, admin, sign-in and user-profile pages are always `noindex, nofollow`, and stay out of
  the sitemap.
- `unlisted` and `private` sites also send the `X-Robots-Tag: noindex, nofollow` header, which
  covers files as well. Do not block these pages in `robots.txt`: a crawler must reach a page to
  read its `noindex`. This is no access control: private apps stay behind their login or network.

## Check

```bash
python3 scripts/metadata.py --profile public --brand "Tenebris Forge" --homes 2 https://tenebrisforge.com.br/ https://tenebrisforge.com.br/en/
python3 scripts/metadata.py --profile unlisted --brand Arcaforge http://127.0.0.1:3000/ http://127.0.0.1:3000/battles
```

The first address is the home page. `--homes 2` makes the first two home pages, for a site with
one per language; `--homes 0` means none. The script reads what the server
sends, as WhatsApp and most crawlers do, so titles set only in the browser need a browser check.
Run it on every changed page before the pull request, and try the real preview in WhatsApp when the
image or the text of a public page changes.

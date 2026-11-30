import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location("metadata", pathlib.Path(__file__).parent.parent / "scripts" / "metadata.py")
metadata = importlib.util.module_from_spec(spec)
spec.loader.exec_module(metadata)

DESCRIPTION = "Caixas de skins de CS2 com chances abertas, batalhas e trocas entre jogadores."
BASE = f"""<html lang="pt-BR"><head><title>%s</title>
<meta name="description" content="{DESCRIPTION}"><meta name="theme-color" content="#110a1a">
<meta name="color-scheme" content="dark"><meta name="application-name" content="Arcaforge">
<meta name="apple-mobile-web-app-title" content="Arcaforge"><link rel="icon" href="/i.png">
<link rel="apple-touch-icon" href="/a.png"><link rel="manifest" href="/m.json">%s</head>
<body><svg><title>not the page's title</title></svg></body></html>"""
SOCIAL = f"""<link rel="canonical" href="https://arcaforge.com.br/battles"><meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="Arcaforge">
<meta property="og:title" content="Batalhas · Arcaforge"><meta property="og:description" content="{DESCRIPTION}">
<meta property="og:url" content="https://arcaforge.com.br/battles"><meta property="og:image" content="https://arcaforge.com.br/og.png?v=1">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Arcaforge"><meta name="twitter:card" content="summary_large_image">"""
NOINDEX = {"x-robots-tag": "noindex, nofollow"}


def problems(html, profile="public", headers=None, home=False, url="http://127.0.0.1:3000/battles"):
    return metadata.check_page(metadata.Page(html), url, headers or {}, brand="Arcaforge", profile=profile, home=home)


class Metadata(unittest.TestCase):
    def test_titles(self):
        ok = lambda title, home=False, private=False: metadata.check_title(title, "Arcaforge", home, private)
        self.assertEqual(ok("Arcaforge · Caixas de CS2", home=True), [])
        self.assertEqual(ok("Batalhas · Arcaforge"), [])
        self.assertEqual(ok("Depósitos · Admin · Arcaforge"), [])
        self.assertEqual(ok("Arcaforge", private=True), [])
        for bad in ("", "Arcaforge", "Batalhas | Arcaforge", "Arcaforge · Batalhas", "x" * 60 + " · Arcaforge"):
            self.assertTrue(ok(bad), bad)
        self.assertTrue(ok("Arcaforge", home=True))

    def test_a_public_page(self):
        good = BASE % ("Batalhas · Arcaforge", SOCIAL)
        self.assertEqual(problems(good), [])
        self.assertTrue(problems(good, headers=NOINDEX))
        self.assertTrue(problems(good, url="http://127.0.0.1:3000/leaderboard"))
        self.assertTrue(problems(good.replace('"pt_BR"', '""')))
        self.assertTrue(problems(good.replace("og.png", "og.png").replace("https://arcaforge.com.br/og", "/og")))
        self.assertTrue(problems(good.replace('lang="pt-BR"', 'lang="pt"')))

    def test_an_unlisted_page_needs_the_header(self):
        good = BASE % ("Batalhas · Arcaforge", SOCIAL)
        self.assertEqual(problems(good, profile="unlisted", headers=NOINDEX), [])
        self.assertTrue(problems(good, profile="unlisted"))

    def test_a_private_page_has_no_preview(self):
        self.assertEqual(problems(BASE % ("Agenda · Arcaforge", ""), profile="private", headers=NOINDEX), [])
        self.assertTrue(problems(BASE % ("Agenda · Arcaforge", SOCIAL), profile="private", headers=NOINDEX))

    def test_the_manifest(self):
        icons = [{"sizes": "192x192"}, {"sizes": "512x512"}]
        good = {field: "x" for field in metadata.MANIFEST_FIELDS} | {"name": "Arcaforge", "short_name": "Arcaforge", "theme_color": "#110A1A", "icons": icons}
        self.assertEqual(metadata.check_manifest(good, "Arcaforge", "#110a1a"), [])
        self.assertTrue(metadata.check_manifest(good | {"id": ""}, "Arcaforge", "#110a1a"))
        self.assertTrue(metadata.check_manifest(good, "Arcaforge", "#000000"))
        self.assertTrue(metadata.check_manifest(good | {"icons": icons[:1]}, "Arcaforge", "#110a1a"))


if __name__ == "__main__":
    unittest.main()

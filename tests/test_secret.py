import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location("secret", pathlib.Path(__file__).parent.parent / "scripts" / "secret.py")
secret = importlib.util.module_from_spec(spec)
spec.loader.exec_module(secret)


class Secret(unittest.TestCase):
    def test_names(self):
        for good in ("STRIPE_SECRET_KEY", "A", "GITHUB_APP_PRIVATE_KEY_B64"):
            self.assertTrue(secret.NAME.match(good), good)
        for bad in ("stripe", "1KEY", "KEY-NAME", "KEY NAME", ""):
            self.assertFalse(secret.NAME.match(bad), bad)

    def test_secret_paths(self):
        for good in ("secrets/core.env", "infra/claude/secrets/claude.env", "supabase/staging/secrets/staging.env"):
            self.assertTrue(secret.SECRET_PATH.search(good), good)
        for bad in ("secrets.env", "secrets/nested/x.env", "secrets/x.json", "infra/secret/x.env"):
            self.assertFalse(secret.SECRET_PATH.search(bad), bad)

    def test_names_drop_the_values(self):
        found = secret.names("# a comment\nA=1\nB=\nC=x=y\n\n")
        self.assertEqual(found, {"A": True, "B": False, "C": True})

    def test_recipients_are_read_from_the_metadata(self):
        text = ("sops_age__list_0__map_recipient=age1alhnew\n"
                "sops_age__list_1__map_recipient=age128mksy\nsops_mac=ENC[x]\n")
        self.assertEqual(secret.RECIPIENT.findall(text), ["age1alhnew", "age128mksy"])


if __name__ == "__main__":
    unittest.main()

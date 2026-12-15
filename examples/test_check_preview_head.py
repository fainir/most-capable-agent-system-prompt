from pathlib import Path
import subprocess
import sys
import unittest


CHECKER = Path(__file__).with_name("check-preview-head.py")
PAGE_URL = "https://example.org/projects"
IMAGE_URL = "https://example.org/preview.png"
CANONICAL = f'<link rel="canonical" href="{PAGE_URL}">'
OPEN_GRAPH = f"""
<meta property="og:title" content="Projects">
<meta property="og:type" content="website">
<meta property="og:image:url" content="{IMAGE_URL}">
<meta property="og:url" content="{PAGE_URL}">
"""
EXTRA_TAGS = """
<meta property="og:description" content="View the projects.">
<meta property="og:site_name" content="Example">
<meta name="twitter:card" content="summary_large_image">
"""
TWITTER_IMAGE = f'<meta name="twitter:image" content="{IMAGE_URL}">'


def run_check(head, *args, body=""):
    return subprocess.run(
        [sys.executable, "-I", str(CHECKER), *args],
        input=f"<!doctype html><html><head>{head}</head><body>{body}</body></html>",
        capture_output=True,
        text=True,
    )


class PreviewHeadTest(unittest.TestCase):
    def test_default_mode_still_requires_only_four_open_graph_values(self):
        result = run_check(OPEN_GRAPH)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(), "PASS: all four Open Graph values are in the response head."
        )

    def test_explicit_url_accepts_one_exact_canonical_and_complete_metadata(self):
        result = run_check(CANONICAL + OPEN_GRAPH + EXTRA_TAGS, "--page-url", PAGE_URL)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_reports_missing_open_graph_and_card_fields(self):
        result = run_check(CANONICAL + OPEN_GRAPH, "--page-url", PAGE_URL)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Missing in response head: og:description, og:site_name, twitter:card", result.stderr)

    def test_rejects_duplicate_canonicals(self):
        result = run_check(CANONICAL * 2 + OPEN_GRAPH + EXTRA_TAGS, "--page-url", PAGE_URL)
        self.assertEqual(result.returncode, 1)
        self.assertIn("found 2", result.stderr)

    def test_uses_first_attribute_when_canonical_href_is_duplicated(self):
        duplicate_href = f'<link rel="canonical" href="/wrong" href="{PAGE_URL}">'
        result = run_check(duplicate_href + OPEN_GRAPH + EXTRA_TAGS, "--page-url", PAGE_URL)
        self.assertEqual(result.returncode, 1)
        self.assertIn("found '/wrong'", result.stderr)

    def test_requires_absolute_urls_that_match_the_public_host_and_path(self):
        bad_head = CANONICAL.replace(PAGE_URL, "/projects") + OPEN_GRAPH.replace(
            PAGE_URL, "https://www.example.org/"
        ) + EXTRA_TAGS
        result = run_check(bad_head, "--page-url", PAGE_URL)
        self.assertEqual(result.returncode, 1)
        self.assertIn(f"Expected canonical URL {PAGE_URL}", result.stderr)
        self.assertIn(f"Expected og:url {PAGE_URL}", result.stderr)

    def test_ignores_inert_and_body_canonicals(self):
        head = OPEN_GRAPH + EXTRA_TAGS + f"<template>{CANONICAL}</template>"
        result = run_check(head, "--page-url", PAGE_URL, body=CANONICAL)
        self.assertEqual(result.returncode, 1)
        self.assertIn("found 0", result.stderr)

    def test_requires_an_absolute_http_url_argument(self):
        for invalid in (
            "/projects",
            "https://exa mple.org/projects",
            "https://example.org/two paths",
            "https://example.org:invalid/projects",
            "https://example.org:65536/projects",
        ):
            with self.subTest(url=invalid):
                result = run_check(CANONICAL + OPEN_GRAPH + EXTRA_TAGS, "--page-url", invalid)
                self.assertEqual(result.returncode, 2)
                self.assertIn("--page-url must be an absolute HTTP or HTTPS URL", result.stderr)

    def test_accepts_the_expected_images_alongside_a_canonical_check(self):
        head = CANONICAL + OPEN_GRAPH + EXTRA_TAGS + TWITTER_IMAGE
        result = run_check(head, "--page-url", PAGE_URL, "--image-url", IMAGE_URL)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_retired_images_even_when_a_current_image_is_present(self):
        for key in ("og:image", "og:image:secure_url", "twitter:image"):
            stale = f'<meta property="{key}" content="https://example.org/retired.png">'
            with self.subTest(tag=key):
                result = run_check(OPEN_GRAPH + TWITTER_IMAGE + stale, "--image-url", IMAGE_URL)
                self.assertEqual(result.returncode, 1)
                self.assertIn("retired.png", result.stderr)

    def test_uses_the_first_duplicate_content_attribute(self):
        image = f'<meta name="twitter:image" content="/retired.png" content="{IMAGE_URL}">'
        result = run_check(OPEN_GRAPH + image, "--image-url", IMAGE_URL)
        self.assertEqual(result.returncode, 1)
        self.assertIn("found '/retired.png'", result.stderr)

    def test_does_not_count_inert_or_body_images(self):
        for template in ("<template>", "<template/>"):
            with self.subTest(template=template):
                head = OPEN_GRAPH + f"{template}{TWITTER_IMAGE}</template>"
                result = run_check(head, "--image-url", IMAGE_URL, body=TWITTER_IMAGE)
                self.assertEqual(result.returncode, 1)
                self.assertIn("Missing in response head: twitter:image", result.stderr)

    def test_rejects_stale_images_after_ignored_head_markup(self):
        for markup in ("<head>", "<head/>", "<noscript><template></noscript>"):
            with self.subTest(markup=markup):
                stale = '<meta property="og:image" content="https://example.org/retired.png">'
                head = OPEN_GRAPH + TWITTER_IMAGE + markup + stale
                result = run_check(head, "--image-url", IMAGE_URL)
                self.assertEqual(result.returncode, 1)
                self.assertIn("retired.png", result.stderr)

    def test_requires_an_absolute_image_url_argument(self):
        result = run_check(OPEN_GRAPH + TWITTER_IMAGE, "--image-url", "/preview.png")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--image-url must be an absolute HTTP or HTTPS URL", result.stderr)


if __name__ == "__main__":
    unittest.main()

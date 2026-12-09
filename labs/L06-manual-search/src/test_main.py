"""Checks for the lab. Open this file and press Test: each check says what it expects when it fails."""
import unittest

from search import best_per_manual, build_chunks, cosine, format_hit, search, split_text
from store import load_pages

KP200 = "KP-200_service_manual.pdf"
KP350 = "KP-350_service_manual.pdf"
WARRANTY = "Kestrel_warranty_policy.pdf"
SEAL = "What is the part number of the seal?"


class Task1Basics(unittest.TestCase):
    def test_cosine_of_the_same_direction_is_one(self):
        self.assertAlmostEqual(cosine([1, 2, 3], [2, 4, 6]), 1.0, places=6, msg="the length of a vector must not matter")

    def test_cosine_of_a_right_angle_is_zero(self):
        self.assertAlmostEqual(cosine([1, 0], [0, 1]), 0.0, places=6)

    def test_cosine_of_a_half_turn_is_minus_one(self):
        self.assertAlmostEqual(cosine([1, 2], [-1, -2]), -1.0, places=6)

    def test_cosine_of_a_diagonal(self):
        self.assertAlmostEqual(cosine([1, 0], [1, 1]), 0.70710678, places=6,
                               msg="dot product 1, lengths 1 and the square root of 2")

    def test_vectors_of_different_length_are_refused(self):
        with self.assertRaises(ValueError, msg="vectors from two different models (768 and 384 numbers) must raise a ValueError") as caught:
            cosine([1, 2, 3], [1, 2])
        self.assertIn("length", str(caught.exception).lower(), "say in the message that the lengths differ")

    def test_split_a_long_text_with_overlap(self):
        text = "abcdefghij" * 70                      # 700 characters
        chunks = split_text(text, size=300, overlap=60)
        self.assertEqual([len(c) for c in chunks], [300, 300, 220], "the splitter moves forward by size minus overlap")
        self.assertEqual(chunks[1][:60], chunks[0][-60:], "each chunk starts with the last 60 characters of the one before")

    def test_a_short_text_is_one_chunk(self):
        self.assertEqual(split_text("short text", size=300, overlap=60), ["short text"])

    def test_an_empty_text_has_no_chunks(self):
        self.assertEqual(split_text("", size=300, overlap=60), [])

    def test_an_overlap_as_big_as_the_size_is_refused(self):
        with self.assertRaises(ValueError, msg="overlap 300 with size 300 never moves forward: raise a ValueError"):
            split_text("some text", size=300, overlap=300)

    def test_every_character_is_kept(self):
        text = load_pages()[0]["text"] * 3
        chunks = split_text(text, size=200, overlap=50)
        rebuilt = chunks[0] + "".join(c[50:] for c in chunks[1:])
        self.assertEqual(rebuilt, text, "dropping the overlap of each chunk after the first must give back the text")


class Task2Search(unittest.TestCase):
    def test_every_page_is_cut_and_every_chunk_has_its_vector(self):
        chunks = build_chunks()
        self.assertEqual(len(chunks), 55, "the three documents make 55 chunks at size 300 and overlap 60")
        for key in ("doc", "page", "n", "text", "vector"):
            self.assertIn(key, chunks[0])
        self.assertEqual({len(c["vector"]) for c in chunks}, {768})

    def test_the_best_chunk_answers_the_question(self):
        hit = search("How long does Kestrel Pumps take to answer a warranty claim?", k=3)[0]
        self.assertEqual((hit["doc"], hit["page"], hit["n"]), (WARRANTY, 3, 1))
        self.assertAlmostEqual(hit["score"], 0.8464, places=3)
        self.assertIn("10 working days", hit["text"])

    def test_results_come_best_first_and_k_limits_them(self):
        hits = search("How hot can the water be for the KP-350?", k=3)
        self.assertEqual(len(hits), 3)
        scores = [h["score"] for h in hits]
        self.assertEqual(scores, sorted(scores, reverse=True), "sort the scores from the highest to the lowest")
        self.assertEqual((hits[0]["doc"], hits[0]["page"]), (KP350, 2))
        self.assertEqual(len(search("How hot can the water be for the KP-350?", k=1)), 1)

    def test_filter_by_document(self):
        hits = search(SEAL, k=3, where={"doc": KP200})
        self.assertEqual({h["doc"] for h in hits}, {KP200}, "where={'doc': ...} keeps only that manual")
        self.assertEqual(hits[0]["page"], 9)

    def test_filter_by_page(self):
        hits = search(SEAL, k=20, where={"page": 8})
        self.assertTrue(hits and all(h["page"] == 8 for h in hits))
        self.assertEqual({h["doc"] for h in hits}, {KP200, KP350}, "only two of the manuals have a page 8")

    def test_two_filters_together(self):
        hits = search(SEAL, k=5, where={"doc": KP350, "page": 8})
        self.assertEqual([(h["doc"], h["page"], h["n"]) for h in hits], [(KP350, 8, 0)],
                         "every key of where must match, and fewer than k chunks may come back")

    def test_the_filter_is_applied_before_the_best_is_chosen(self):
        best_overall = search(SEAL, k=1)[0]
        best_in_200 = search(SEAL, k=1, where={"doc": KP200})[0]
        self.assertEqual(best_overall["doc"], KP350)
        self.assertEqual(best_in_200["doc"], KP200)


class Task3YourTurn(unittest.TestCase):
    def test_one_best_chunk_per_manual(self):
        hits = best_per_manual(SEAL)
        self.assertEqual([h["doc"] for h in hits], [KP350, KP200, WARRANTY], "one hit per document, best first")
        self.assertEqual([h["page"] for h in hits[:2]], [8, 9])

    def test_the_hits_are_the_best_of_their_manual(self):
        for hit in best_per_manual("How often should the shaft seal be inspected?"):
            self.assertEqual(hit, search("How often should the shaft seal be inspected?", k=1, where={"doc": hit["doc"]})[0])

    def test_a_readable_line(self):
        hit = best_per_manual(SEAL)[0]
        self.assertEqual(format_hit(hit), "KP-350_service_manual.pdf p. 8 (score 0.71)")


if __name__ == "__main__":
    unittest.main()

import unittest

from checker import Verdict, check_answer


POLICY = "Customers may return unused items within 30 days of delivery. Refunds are issued to the original payment method within 5 business days after the return is received."


class CheckerExamples(unittest.TestCase):
    def test_supported_claim(self):
        result = check_answer(POLICY, "Customers may return unused items within 30 days of delivery.")[0]
        self.assertEqual(result.verdict, Verdict.SUPPORTED)

    def test_unsupported_claim(self):
        result = check_answer(POLICY, "Customers receive a free replacement with overnight shipping.")[0]
        self.assertEqual(result.verdict, Verdict.UNSUPPORTED)

    def test_partial_claim(self):
        result = check_answer(POLICY, "Refunds arrive within 5 business days by bank transfer.")[0]
        self.assertEqual(result.verdict, Verdict.PARTIAL)

    def test_negation_contradiction(self):
        result = check_answer(POLICY, "Customers may not return unused items within 30 days of delivery.")[0]
        self.assertEqual(result.verdict, Verdict.CONTRADICTS)

    def test_numeric_contradiction(self):
        result = check_answer(POLICY, "Customers may return unused items within 60 days of delivery.")[0]
        self.assertEqual(result.verdict, Verdict.CONTRADICTS)


if __name__ == "__main__":
    unittest.main()

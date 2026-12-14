# SPDX-License-Identifier: Apache-2.0
from fractions import Fraction as F
import unittest

from demo import DEFAULT, PRIORS, auc, conditional, posterior, rounded


class DisclosureTests(unittest.TestCase):
    def test_exact_mass(self):
        for n in range(1, 6):
            for step in (1, 5, 10):
                for h in (0, 1):
                    self.assertEqual(sum(conditional(n, step, h).values()), 1)

    def test_prior_and_likelihood_ratio(self):
        for prior in PRIORS.values():
            for n in range(1, 6):
                for seq in conditional(n, 1, 1):
                    odds = prior / (1-prior) * F(3)**(2*seq.count(14)-n)
                    for step in (1, 5):
                        self.assertEqual(posterior(prior, seq, step), odds/(1+odds))
                    self.assertEqual(posterior(prior, seq, 10), prior)

    def test_latest_and_all(self):
        self.assertEqual(posterior(PRIORS["A"], DEFAULT, 1), F(1, 4))
        self.assertEqual(posterior(PRIORS["B"], DEFAULT, 1), F(3, 7))
        self.assertEqual(posterior(PRIORS["A"], (14, 14), 1), F(1, 2))

    def test_auc(self):
        self.assertEqual(auc(1, 1), F(3, 4))
        self.assertEqual(auc(5, 1), auc(5, 5))
        self.assertEqual(auc(5, 10), F(1, 2))
        self.assertGreater(auc(5, 1), auc(1, 1))

    def test_rounding(self):
        self.assertEqual(rounded(15, 10), 20)
        self.assertEqual(rounded(14, 5), 15)
        with self.assertRaises(ValueError):
            posterior(F(1, 2), (12,), 1)

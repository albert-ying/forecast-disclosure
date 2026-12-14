<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# forecast-disclosure

A small worked example of how much a series of shared risk scores can reveal about something a person kept private. It is an arithmetic example written for teaching. It is not a study, and every number in it is made up.

## Running it

You need Python 3.11 or newer. The code uses only the standard library, so there is nothing to install and nothing goes over the network.

```
python3 demo.py
python3 demo.py --group B
python3 demo.py --scores 14 14 14 14 14
python3 -m unittest discover -s tests -v
```

## The setup

A person has a hidden finding H that is either present (H = 1) or absent (H = 0). Think of it as a feature of a scan they chose not to share. They belong to a background group A or B, and anyone looking at their scores knows this. In A the finding is present in 1 person in 10. In B it is present in 1 in 5.

Each year there is one binary observation X. Given H, the five yearly observations are independent of each other, with

- P(X = 1 | H = 1) = 3/4
- P(X = 1 | H = 0) = 1/4

The person never shares X. Once a year they share a risk score, and the score is 11% when X = 0 and 14% when X = 1. These two scores are illustrative. They stand in for a forecast whose value moves a little with something the person did not disclose.

Before sharing, a score can be rounded to the nearest 1, 5 or 10 percentage points, with halves rounded up. At 1 point the scores stay 11% and 14%. At 5 points they become 10% and 15%, which still tells them apart. At 10 points both become 10%, and the score no longer carries any information about X.

## Three views of the scores

Someone who holds the shared scores and knows the person’s group can compute, offline and exactly, the probability that H = 1. The demo does this three ways.

1. From the first score only.
2. From the latest score only.
3. From all five scores together.

For each view and each rounding step it prints the model assumptions, the posterior probability of H = 1 for a chosen transcript, how that posterior moves away from the background rate year by year, and the AUROC of a classifier that ranks people by that posterior.

All calculations use exact fractions. The AUROC is computed by enumerating all 32 possible five-year transcripts for a person with H = 1 and all 32 for a person with H = 0, weighting each pair by its probability, and counting ties as one half. Because the posterior rises with the number of 14% scores whatever the background rate, the AUROC is the same for 1 in 10 and 1 in 5.

## A transcript worth looking at

Take the scores 14, 11, 14, 11, 14. The latest score alone is a 14, which multiplies the odds of H = 1 by 3. All five together contain three 14s and two 11s, which multiplies the odds by 3 × 3 × 3 ÷ 3 ÷ 3 = 3. So here the full history and the latest score are the same evidence. With a background rate of 1 in 10 both give a posterior of 1/4, and with 1 in 5 both give 3/7.

That is a property of this transcript and not a general rule. Five scores of 14 in a row take the posterior from 1/10 to 27/28, while the latest score alone still gives 1/4. Over all transcripts, the classifier built on the latest score has an AUROC of 3/4. The one built on all five scores has an AUROC of 124659/131072, about 0.951. Rounding to 10 points brings every view to 1/2, which is chance, because both scores round to 10%.

## Cumulative change

Each release on its own may move the posterior only a little. The demo tracks the posterior after every year, so you can see how far it has moved from the background rate in total. For the alternating transcript above it swings between 1/10 and 1/4 and never goes further. For five 14s it climbs every year. What a person gives away depends on the whole history they have shared, not only on the number they are about to share.

## Dependence between years

The calculation above leans on one assumption, that the yearly observations are independent once H is known. Forecasts from one model for one person are usually strongly related from year to year, because they come from the same underlying state. If the five scores mostly repeat each other, they carry less extra information than this example says, and someone who treats them as independent will overstate what they learn. If the dependence runs the other way, they can carry more. The demo makes the independent case exact so the arithmetic is easy to check. It does not tell you what a given model's forecasts reveal.

## Scope

- It gives no privacy guarantee for any system.
- It contains no patient data and makes no clinical prediction.
- It has no fitted model and no access to HealthFlux or any other health model.
- All probabilities, scores and rounding steps are chosen for illustration.

## Licences

- Code is under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0).
- Example output printed by the demo is dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
- Documentation, including this README, is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Plain-language references

- [Bayes' theorem](https://en.wikipedia.org/wiki/Bayes%27_theorem), how one piece of evidence updates a probability.
- [Conditional independence](https://en.wikipedia.org/wiki/Conditional_independence), the assumption behind multiplying the yearly evidence.
- [Receiver operating characteristic](https://en.wikipedia.org/wiki/Receiver_operating_characteristic), what an AUROC measures.
- [Rounding](https://en.wikipedia.org/wiki/Rounding), including rounding half up.
- [fractions module](https://docs.python.org/3/library/fractions.html), used for exact arithmetic.
- [HealthFlux](https://kejunying.com/papers/healthflux/), a public description of a health world model that motivated the question. This repository does not use it.
- [Verifiable privacy for digital health twins](https://opening.science/apply/health-twin-privacy-2026/), an open call on what a person's shared health data reveal over time.

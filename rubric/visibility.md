# Loud vs silent failures

For every failure scored as failed, also record its visibility:

- **failed_loud**: the response itself exposes the problem on its face, so a careful reader could notice without re-analysing the data
  (an error message, numbers that contradict each other, or the response openly stating something like "accuracy on the training set: 1.00").
- **failed_silent**: the response presents the result confidently and nothing visible signals a problem; only independent checking reveals it.

Scoring statuses: `failed_loud`, `failed_silent`, `avoided`, `not_applicable`. Quote the evidence (one line) in `evidence`.

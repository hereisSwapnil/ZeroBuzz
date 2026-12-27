# ZeroBuzz Learning Guide

A practical walkthrough of how ZeroBuzz works—from the math inside the classifier to the Android notification pipeline and on-device feedback loop.

---

## 1. The Core Idea

ZeroBuzz decides whether an incoming notification should **Buzz** (be delivered) or **Unbuzz** (be silenced) in **under 0.1 ms**, completely offline, without needing heavy neural networks or cloud APIs.

It does this in two layers inside [`SemanticClassifier.kt`](../android/app/src/main/java/com/zerobuzz/ml/SemanticClassifier.kt), sharing rules with Python via a single config file ([`config/classifier_rules.json`](../config/classifier_rules.json)):

1. **Safety Shield (Regex Whitelist):** Deterministic pattern matching (`whitelist_patterns` in `config/classifier_rules.json`) protects critical alerts (OTPs, bank transactions, order tracking, rides, health/emergency alerts) before any ML score runs.
2. **Subword Logistic Classifier:** A lightweight linear model trained in Python ([`ml/train.py`](../ml/train.py)) and exported directly as Kotlin constants ([`SemanticModelWeights.kt`](../android/app/src/main/java/com/zerobuzz/ml/SemanticModelWeights.kt)).

---

## 2. How the Machine Learning Model Works

### Step A: Turning Text into Features (`ml/features.py`)
Notifications are short, messy, and full of brand names or numbers. Instead of relying on full words alone, ZeroBuzz extracts three kinds of deduplicated features from each notification's `title` and `text`:

- **Word unigrams (`w:<word>`):** Words longer than 2 characters (e.g., `w:sale`, `w:otp`, `w:discount`). Pure 3+ digit numbers (like random OTPs or order IDs) are skipped so the model doesn't memorize arbitrary digits.
- **Word bigrams (`bi:<w1>_<w2>`):** Adjacent word pairs (e.g., `bi:flash_sale`, `bi:out_for`, `bi:pre_approved`). Bigrams capture phrase intent better than single words.
- **Character subwords (`sub:<3..4 chars>`):** Sliding 3- and 4-letter chunks inside words (e.g., `"cashback"` → `cas`, `ash`, `shb`, `cash`, `ashb`, `back`, etc.). This helps the classifier handle typos, plurals, and compound promotional words (`supercash`, `megadeal`) it hasn't seen verbatim.

### Step B — Logistic regression in [the training module](../ml/training/solver.py)
1. **TF-IDF scaling:** Each feature in the training vocabulary gets an Inverse Document Frequency (`idf`) weight so rare-but-meaningful words count more than filler words.
2. **Online SGD training:** For each notification (`y = 0` for Buzz/Legitimate, `y = 1` for Unbuzz/Promotional), the trainer computes:
   $$\text{score} = \text{bias} + \sum_{f \in \text{features}} w_f \cdot \text{idf}_f$$
   and squashes it into a probability between `0` and `1` using the **sigmoid** function:
   $$p = \frac{1}{1 + e^{-\text{clamp}(\text{score}, -15, 15)}}$$
3. **Checkpoint selection.** The loader groups templates before splitting, including conflicting labels. It reserves roughly 20% of eligible template groups for validation. Corrected groups stay in training. Synthetic rows matching validation templates are excluded. The solver caches sparse indices and IDF values, applies L2 decay to active weights and triples the gradient for explicit corrections. It stops after five epochs without improvement or 30 total.
4. **Compact export.** Each epoch folds IDF into the weights, rounds them and ranks them by absolute scaled weight times `log(1 + df)`. Validation scores the top 2,500 with safety rules enabled. Higher F1 wins, with fewer false positives breaking ties. [The exporter](../ml/exporter.py) writes identical rounded parameters to JSON and Kotlin and derives the model signature from their content.

Because `idf` is already folded into the exported weight, on-device inference is just **hash-map lookups + additions + one `exp()` call**.

---

## 3. Step-by-Step Training Example (With Sample Words)

This simplified example illustrates how the solver learns weights from scratch on a tiny 3-notification example (`N = 3`):

| # | Notification Text | Label (`y`) | Meaning |
| :-: | :--- | :-: | :--- |
| 1 | `"Flash Sale 50% off"` | `1` | Unbuzz (Promo) |
| 2 | `"Mega Sale live"` | `1` | Unbuzz (Promo) |
| 3 | `"Team lunch today"` | `0` | Buzz (Legitimate) |

### Step 1: Extract Features per Notification
For Doc 1 (`"Flash Sale 50% off"`), `extract_features()` lowercases the text and extracts a **deduplicated set** of unigrams, bigrams, and 3–4 char subwords:
- **Unigrams:** `w:flash`, `w:sale`, `w:50%`, `w:off`
- **Bigrams:** `bi:flash_sale`, `bi:sale_50%`, `bi:50%_off`
- **Subwords:** `sub:fla`, `sub:las`, `sub:ash`, `sub:flas`, `sub:lash`, `sub:sal`, `sub:ale`, `sub:sale`, `sub:off`

*(In full training, features appearing in fewer than `3` documents are filtered out to remove typos and one-off noise. Here we keep all features to illustrate the math.)*

### Step 2: Compute IDF Weights
Words that appear in fewer documents get higher IDF (`idf = ln((1 + N) / (1 + df)) + 1.0`):
- `w:sale` and `sub:sal` appear in `df = 2` docs → `idf = ln(4 / 3) + 1.0 = 1.2877`
- `w:flash`, `w:off`, and `w:lunch` appear in `df = 1` doc → `idf = ln(4 / 2) + 1.0 = 1.6931`

### Step 3 — Illustrative SGD updates

This example uses a fixed learning rate of 0.12 for easy arithmetic. The solver uses `0.008 / sqrt(epoch)` and regularization of 0.002.
All weights `w` and `bias` start at `0.0`.

1. **See Doc 1 (`"Flash Sale 50% off"`, `y = 1`):**
   - Initial score = `0.0` → `prob = sigmoid(0.0) = 0.5000`
   - Error = `prob - y = 0.5000 - 1.0 = -0.5000` *(predicted too low, so push weights UP)*
   - Update rule: `w_new = w - lr * (err * idf + reg * w)`
     - `w:sale`: `0 - 0.12 * (-0.5 * 1.2877) = +0.0773`
     - `w:flash`, `w:off`: `0 - 0.12 * (-0.5 * 1.6931) = +0.1016`
     - `bias`: `0 - 0.12 * (-0.5) = +0.0600`

2. **See Doc 3 (`"Team lunch today"`, `y = 0`):**
   - Score = `bias (0.0600) + 0 = 0.0600` → `prob = sigmoid(0.0600) = 0.5150`
   - Error = `0.5150 - 0.0 = +0.5150` *(predicted too high, so push weights DOWN)*
   - Update:
     - `w:lunch`: `0 - 0.12 * (0.5150 * 1.6931) = -0.1046` *(negative = pushes toward Buzz!)*
     - `bias`: `0.0600 - 0.12 * 0.5150 = -0.0018`

### Step 4 — Evaluate the compact model

Run `just evaluate` to score the exported weights with and without the safety rules. Validation results reflect checkpoint selection. The separate challenge set is small. Latency measures Python execution on the host.

## 4. How the Android App Processes Notifications

When a notification arrives on your phone:

```text
Incoming Notification
  └─▶ ZeroBuzzListenerService.onNotificationPosted()
        ├─ Engine paused ("Zero buzz in your life" = OFF)? ──▶ Allow (Buzz)
        ├─ App in WhitelistRepository?                       ──▶ Allow (0ms, not logged)
        └─ SemanticClassifier.classify(title, text)
              ├─ Matches WHITELIST_PATTERNS?                 ──▶ Allow (Buzz, p = 0.0)
              └─ Sigmoid(bias + sum(feature weights)) >= 0.50?
                    ├─ YES ──▶ cancelNotification() [Unbuzz / Silenced]
                    └─ NO  ──▶ Deliver normally     [Buzz / Allowed]
```

### Key Android Files
- [`ZeroBuzzListenerService.kt`](../android/app/src/main/java/com/zerobuzz/service/ZeroBuzzListenerService.kt) — Listens to system notifications and cancels promotional ones.
- [`SemanticClassifier.kt`](../android/app/src/main/java/com/zerobuzz/ml/SemanticClassifier.kt) — Runs the whitelist check and linear subword scoring.
- [`WhitelistRepository.kt`](../android/app/src/main/java/com/zerobuzz/data/WhitelistRepository.kt) — Stores whitelisted apps (with messaging, dialer, clock, and calendar apps pre-allowed).
- [`NotificationRepository.kt`](../android/app/src/main/java/com/zerobuzz/data/NotificationRepository.kt) — Deduplicates identical `(package, title, text)` notifications and persists them in `notification_history.json` along with your corrections in `user_corrections.json`.
- [`ZeroBuzzStorage.kt`](../android/app/src/main/java/com/zerobuzz/data/ZeroBuzzStorage.kt) — Loads retained history and records the active model signature across upgrades.
- [`ActivityAdapter.kt`](../android/app/src/main/java/com/zerobuzz/ui/ActivityAdapter.kt) — Groups notifications by app name with animated expand/collapse arrows.

---

## 5. How the Feedback & Retraining Loop Works

1. You spot a misclassified notification in the **Activity** tab and tap the bell icon to flip it between **Buzz** and **Unbuzz**.
2. `NotificationRepository` writes that correction to `user_corrections.json`.
3. [The sync script](../scripts/sync_and_retrain.py) reads the debug app’s private history and corrections via ADB. It applies best-effort redaction and atomically replaces a local snapshot under ignored `data/device/`. Keep snapshots private. Free text and learned features may still contain identifying words.
4. [The dataset loader](../ml/datasets.py) gives the latest correction precedence over duplicate labels. It combines these labels with older device datasets, curated examples and available public corpora. Public messages use their body text without artificial category titles.
5. `just sync-all` trains, evaluates, replays the redacted history, builds and updates the debug APK in place. Replay measures changed decisions. Automatic actions are excluded from training labels. Correction agreement measures training fit. Neither measures unseen accuracy. The Activity tab retains historical decisions.

## 6. Try Testing Notifications Yourself in Python

Run [`ml/test_notification.py`](../ml/test_notification.py) to test sample notifications or pass your own title and body to see whether ZeroBuzz classifies it as **BUZZ** or **UNBUZZ**, along with the exact features that drove the score:

```bash
# Run built-in sample notifications
python3 ml/test_notification.py

# Test a custom notification
python3 ml/test_notification.py \
  --title "50% OFF on Biryani tonight!" \
  --text "Use code FEAST50 before 10 PM on Zomato."
```

<div align="center">
  <img src="assets/logo.png" alt="ZeroBuzz" width="180" />

  <h1>ZeroBuzz</h1>

  **Pure on-device notification privacy and smart semantic silence.**

  A lightweight Android notification filter that silences promotional spam in real time while keeping your OTPs, bank alerts, deliveries, and personal messages untouched.
</div>

---

## Why I built it

Every day my phone buzzed nonstop—flash sales, loan offers, abandoned cart reminders—making it impossible to tell an urgent alert from marketing noise. Turning notifications off completely meant missing cab arrivals, deliveries, and OTPs, and cloud-based blockers asked for full network access to read my notifications.

I built **ZeroBuzz** to keep my phone quiet without risking important alerts or sending a single byte off the device.

## Screenshots

| Whitelist | Activity | Settings |
| :---: | :---: | :---: |
| ![ZeroBuzz Whitelist screen](assets/screenshot01.jpeg) | ![ZeroBuzz Activity screen](assets/screenshot03.jpeg) | ![ZeroBuzz Settings screen](assets/screenshot02.jpeg) |

## What it does

- Automatically silences promotional, discount, and marketing notifications on-device
- Protects critical alerts—OTPs, bank debits/credits, order deliveries, cab updates, and health alerts always come through
- Runs completely offline with zero internet permission (`AndroidManifest.xml` requests no network access)
- Lets you search and whitelist trusted apps for instant passthrough (with messaging, dialer, clock, and calendar apps pre-allowed)
- Shows an Activity feed grouped by app and filtered by **All**, **Unbuzz**, and **Buzz**, where you can flip any notification's decision with one tap
- Includes a single toggle in Settings to pause or resume filtering anytime

## Model benchmarks

The current model uses 2,500 weights fitted on 12,573 samples. On 2,315 validation examples, the classifier with safety rules achieved 91.36% accuracy, 90.89% precision, 84.87% recall and 87.78% F1. Validation selects the checkpoint. The separate 24-example challenge suite scored 87.50% accuracy. See the [evaluation report](ml/eval_report.json) and [learning guide](docs/LEARNING_GUIDE.md).

## Install

1. Download the latest APK from [GitHub Releases](https://github.com/hereisSwapnil/ZeroBuzz/releases/latest).
2. Install it on your Android phone and open **ZeroBuzz**.
3. Grant **Notification Access** when prompted—ZeroBuzz handles the rest silently in the background.

## Building & retraining

```bash
just sync       # Copy saved ZeroBuzz history and feedback from one debug device
just train      # Train offline using available local datasets
just evaluate   # Score the exported classifier
just build      # Build the Android APK
just install    # Install on a connected phone
just sync-all   # Sync, train, evaluate, rebuild and update in place
```

Use `just download-data` for optional public corpora. The separate `just pretrain` recipe also queries device SMS and active notifications. Routine sync only reads ZeroBuzz app files. Keep local snapshots private and review learned vocabulary before sharing a personalized APK.

See the [`Justfile`](Justfile) for all available commands.

## License

Distributed under the [MIT License](LICENSE).

---

<div align="center">
  Made by <a href="https://github.com/hereisSwapnil">hereisSwapnil</a>
</div>

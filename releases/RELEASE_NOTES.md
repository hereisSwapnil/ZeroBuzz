# ZeroBuzz v1.0.3 Release Notes

## Model and sync improvements

- Refactored model training into a dedicated sparse logistic-training module.
- Added reproducible checkpoint selection, template-safe validation, correction weighting, and compact Kotlin/JSON model export.
- Refetched 1,444 saved notifications and 52 user corrections from the connected device.
- Preserved notification history across model updates and added history replay reporting.
- Added stable privacy redaction and local training/evaluation tests.
- Updated the Android app with the refreshed model and verified the notification listener remains connected.

## Validation

- 12,573 training samples and 2,315 held-out validation samples.
- 91.02% validation accuracy and 87.48% F1 with safety rules enabled.
- All 52 explicit device corrections matched in the refreshed model.

## Installation
- Download and install `ZeroBuzz-v1.0.3.apk`. It updates the existing app in place.

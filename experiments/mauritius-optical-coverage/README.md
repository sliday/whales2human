# Replay the Mauritius optical-table eligibility audit

Source: [S130](../../SOURCES.md#s130-mauritius-sparring). No original files distributed. Use the following exact original files only where access and reuse terms permit, in a directory outside the clone:

- [localization_optical_dataset.csv](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/ground_truth_optical/localization_optical_dataset.csv), SHA256 d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d.
- [Data dictionary](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md), read for field definitions.

Python 3.11+ standard library. From repository root, where `SOURCE_DIR` is the directory of originals:

```sh
python3 -I experiments/mauritius-optical-coverage/coverage.py "$SOURCE_DIR/localization_optical_dataset.csv" > /tmp/coverage-output.txt
diff -u experiments/mauritius-optical-coverage/coverage.txt /tmp/coverage-output.txt
```

Expect an empty diff. The original code, output, input pin and plan are unchanged. [Independent review](https://github.com/DenisSergeevitch/whales2human/pull/2717#pullrequestreview-6499883638) reproduced all eight optical scene/whale rows and reported 1,672/1,672 rows within 1 ms of a validated click-table cluster time. Follow-up sum of the derived rows: 471 eligible in two-whale scenes, 95, 176, 244 within the three nominal windows, 243 bracketed; 1,672 total, 637 qualifying. This is not a new raw replay. The video-grid extension described in the original plan and previous revision `c54728d` is withdrawn from the proposed merge pending specific permission and independent visual review. Do not download the clips for this audit or infer physical movement from the optical table. [Result, review and limits](../../theories/current/mauritius-optical-coverage.md).

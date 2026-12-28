# Third-party notices

The Idea-to-Production adapter in `scripts/swarm_it_lib/idea_pipeline.py` includes Python adaptations of the MIT projects below. Keep this directory with copies of the skill. No upstream services, runtimes or models are bundled.

## [liangdabiao/SeekMoney-ai](https://github.com/liangdabiao/SeekMoney-ai/tree/2b4219771032448fbad47e31b7a72e715c85b09e)

[MIT license](SeekMoney-ai/LICENSE) · `2b4219771032448fbad47e31b7a72e715c85b09e`

Ported calculateDemandIntensity and adapted ClusterResult JSON. Count one distinct input per pain statement and average emotion within each group.

- [lib/services/priority-scoring.ts](https://github.com/liangdabiao/SeekMoney-ai/blob/2b4219771032448fbad47e31b7a72e715c85b09e/lib/services/priority-scoring.ts)
- [src/components/ExportButton.tsx](https://github.com/liangdabiao/SeekMoney-ai/blob/2b4219771032448fbad47e31b7a72e715c85b09e/src/components/ExportButton.tsx)

## [omricohen/patchback](https://github.com/omricohen/patchback/tree/ae1a34d4d49762b94819435a4d0b53483d3d1198)

[MIT license](patchback/LICENSE) · `ae1a34d4d49762b94819435a4d0b53483d3d1198`

Ported the confidence demotion ladder, outsider exclusion and FeedbackItem projection. The local structured response adds need, target user, outcome, emotion and route. No upstream model client is used.

- [packages/types/src/feedback.ts](https://github.com/omricohen/patchback/blob/ae1a34d4d49762b94819435a4d0b53483d3d1198/packages/types/src/feedback.ts)
- [packages/types/src/trust.ts](https://github.com/omricohen/patchback/blob/ae1a34d4d49762b94819435a4d0b53483d3d1198/packages/types/src/trust.ts)
- [packages/triage/src/threshold.ts](https://github.com/omricohen/patchback/blob/ae1a34d4d49762b94819435a4d0b53483d3d1198/packages/triage/src/threshold.ts)
- [packages/triage/src/classifier.ts](https://github.com/omricohen/patchback/blob/ae1a34d4d49762b94819435a4d0b53483d3d1198/packages/triage/src/classifier.ts)
- [packages/triage/src/schema.ts](https://github.com/omricohen/patchback/blob/ae1a34d4d49762b94819435a4d0b53483d3d1198/packages/triage/src/schema.ts)

## [AgasiArgent/user-driven-development](https://github.com/AgasiArgent/user-driven-development/tree/7d84d163017a3a6088b9fd99f556a9d9f8942f7f)

[MIT license](user-driven-development/LICENSE) · `7d84d163017a3a6088b9fd99f556a9d9f8942f7f`

Included the original [feedback widget schema](user-driven-development/contracts/feedback-report.schema.json). Read the comment only. The importer is a projection, not a full schema validator.

- [contracts/feedback-report.schema.json](https://github.com/AgasiArgent/user-driven-development/blob/7d84d163017a3a6088b9fd99f556a9d9f8942f7f/contracts/feedback-report.schema.json)

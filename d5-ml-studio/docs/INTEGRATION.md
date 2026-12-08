# Integration boundaries

The baseline accepts manually collected tabular measurements and scene JSON. It makes no calls into D5 Render and does not read undocumented D5 project formats.

Before adding an adapter, identify the modeling application, D5 version, supported interchange formats, and any documented automation interface available in that installation. Keep adapters separate from training code and retain original scene assets outside the repository.

Potential modules after the baseline is validated:

- Scene inspection: triangle counts, duplicate objects, texture budgets, geometry validation.
- Material assistance: classification or tagging with user-reviewed labels.
- Render planning: duration prediction per fixed hardware and quality profile.
- Geometry generation: a separate research pipeline requiring its own dataset, model, and mesh validation.

Keep human review before applying generated geometry or material changes to production scenes. Record model version, dataset version, units, hardware, quality settings, and project-level evaluation results for each experiment.

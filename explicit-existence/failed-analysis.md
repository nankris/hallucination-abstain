# Completeness guard during generation

The first analysis invocation ran before synthetic generation had finished. It stopped at the assertion requiring all 170 new responses. No summary or labels were written. The inference checkpoints were unaffected. Analysis was rerun after generation completed; the final validator independently checks complete pairing. This is an analysis scheduling error, not a failed model run or a selected outcome.

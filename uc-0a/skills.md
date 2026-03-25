# skills.md

skills:
  - name: classify_complaint
    description: Encapsulates the RICE-governed logic to transform a raw text description into a structured classification object.
    input: Dictionary containing a valid `description` string.
    output: Dictionary with `category`, `priority`, `reason`, and `flag` fields.
    error_handling: Returns `category: Other`, `priority: Low`, and `flag: NEEDS_REVIEW` for missing or empty descriptions.

  - name: batch_classify
    description: Orchestrates source file reading, iterative classification of each row, and results serialization in CSV format.
    input: Input CSV path, output CSV path.
    output: None (writes results file).
    error_handling: Catches and logs row-level exceptions; ensures partial results are written if the batch is interrupted.

{
  "image_readable": true,
  "inferred_question": "How many NYC police-reported crash rows per year from 2013 through 2025 had both latitude and longitude non-NULL versus at least one coordinate NULL?",
  "metric": "Annual number of crash rows in each coordinate NULL-status category",
  "denominator": "None; the figure shows counts, not rates",
  "grouping": "Crash year and coordinate NULL status: both latitude and longitude non-NULL, or at least one coordinate NULL",
  "time_window": "2013–2025",
  "population": "NYC police-reported crashes; road-user restrictions are not visible",
  "visual_evidence": [
    "The title says “Annual crash counts by coordinate NULL status.”",
    "The subtitle labels the population as “NYC police-reported crashes, 2013–2025.”",
    "The legend compares “Both latitude and longitude non-NULL” with “At least one coordinate NULL.”",
    "The y-axis is labeled “Number of crash rows.”"
  ],
  "visible_limitations": [
    "“NULL-based status only: non-NULL zero or out-of-range coordinates count as present.”",
    "“Counts are not rates and annual row totals vary.”"
  ],
  "unrecoverable_context": [
    "Underlying records and whether the plotted counts are numerically correct.",
    "The source dataset and the precise method used to assign crash year.",
    "Any road-user, crash-type, or other population restrictions beyond the visible label."
  ]
}
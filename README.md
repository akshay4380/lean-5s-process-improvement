# Lean 5S Process Improvement Initiative

## Overview
A full 5S (Sort, Set in Order, Shine, Standardize, Sustain) assessment of a simulated parts storage environment. Identifies workflow inefficiencies, designs a standardized inventory layout, and produces a sustainment plan with audit checklists and KPIs.

## Project Goals
- Conduct a current-state 5S audit across a simulated consumable parts room
- Identify and quantify workflow inefficiencies (access time, misplacement rate, safety gaps)
- Design a standardized inventory layout and labelling system
- Produce a sustainment plan with audit checklists and measurable KPIs

## Structure
```
lean-5s-process-improvement/
├── src/
│   └── lean_5s_assessment.py       # Full assessment and analysis pipeline
├── outputs/
│   ├── audit_scores.csv            # 5S audit scores by category
│   ├── inventory_layout.csv        # Redesigned inventory layout
│   └── sustainment_checklist.csv   # Weekly/monthly audit checklist
├── requirements.txt
└── README.md
```

## 5S Phases Covered
- **Sort**: Identify and remove unnecessary items; tag red-label candidates
- **Set in Order**: Design optimized layout by frequency-of-use and ergonomic access
- **Shine**: Define cleaning standards and inspection schedules
- **Standardize**: Create SOPs, visual controls, and labelling conventions
- **Sustain**: Build audit checklist and KPI dashboard to maintain improvements

## Key Findings
- 12 workflow inefficiencies identified in current-state audit
- Average parts retrieval time reduced by estimated 38% under new layout
- 3 safety hazards flagged for immediate remediation
- Sustainment plan targets 90%+ audit score within 60 days of implementation

## Requirements
```
numpy
pandas
matplotlib
seaborn
```

## Author
Akshay Tripathi — UBC Statistics, Physics & EOSC

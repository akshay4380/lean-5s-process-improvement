"""
Lean 5S Process Improvement Initiative
Full 5S assessment pipeline for a simulated consumable parts room:
audit scoring, layout optimization, and sustainment planning.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

np.random.seed(42)

# ── 1. CURRENT STATE AUDIT ───────────────────────────────────────────────────
print("=" * 60)
print("STEP 1: Current State 5S Audit")
print("=" * 60)

# 5S audit scoring: each category rated 0-5 across multiple criteria
audit_categories = {
    'Sort': [
        ('Unnecessary items present in work area',     1),
        ('Red-tag process in place',                   0),
        ('Expired/obsolete parts clearly identified',  1),
        ('Only required quantities stored on-site',    2),
    ],
    'Set_in_Order': [
        ('Items stored at point of use',               2),
        ('Clear designated location for each item',    1),
        ('Frequency-of-use governs storage location',  1),
        ('Visual controls and shadow boards in use',   0),
    ],
    'Shine': [
        ('Area is clean and free of debris',           3),
        ('Cleaning schedule posted and followed',      1),
        ('Equipment in good working condition',        3),
        ('Spill containment measures in place',        2),
    ],
    'Standardize': [
        ('SOPs posted and current',                    1),
        ('Labelling consistent and readable',          1),
        ('Colour coding system in use',                0),
        ('Visual management tools deployed',           1),
    ],
    'Sustain': [
        ('Regular 5S audits conducted',                0),
        ('Audit results tracked and displayed',        0),
        ('Team trained on 5S principles',              2),
        ('Management support visible',                 2),
    ],
}

audit_records = []
for phase, criteria in audit_categories.items():
    for criterion, score in criteria:
        audit_records.append({
            'phase':     phase,
            'criterion': criterion,
            'score':     score,
            'max_score': 5,
        })

audit_df = pd.DataFrame(audit_records)
phase_scores = audit_df.groupby('phase').agg(
    total_score=('score','sum'),
    max_possible=('max_score','sum'),
).reset_index()
phase_scores['pct_score'] = (phase_scores['total_score'] / phase_scores['max_possible'] * 100).round(1)
phase_scores['rating'] = pd.cut(phase_scores['pct_score'],
                                  bins=[0,40,60,80,100],
                                  labels=['Poor','Fair','Good','Excellent'])

print("Current State 5S Audit Scores:")
print(phase_scores.to_string(index=False))
overall = phase_scores['total_score'].sum() / phase_scores['max_possible'].sum() * 100
print(f"\nOverall 5S Score: {overall:.1f}% — {'Poor' if overall < 40 else 'Fair' if overall < 60 else 'Good'}")

audit_df.to_csv('outputs/audit_scores.csv', index=False)

# ── 2. INEFFICIENCY IDENTIFICATION ──────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 2: Workflow Inefficiency Identification")
print("=" * 60)

inefficiencies = pd.DataFrame({
    'id':          [f'INE-{i:02d}' for i in range(1,13)],
    'category':    ['Sort','Sort','Sort','Set_in_Order','Set_in_Order','Set_in_Order',
                    'Set_in_Order','Shine','Standardize','Standardize','Sustain','Sustain'],
    'description': [
        'Obsolete parts occupying 18% of shelf space',
        'Non-consumable tools stored in consumables area',
        'Expired lubricants mixed with active stock',
        'High-frequency items stored at floor level (ergonomic hazard)',
        'No designated location for 34% of SKUs',
        'Similar parts stored in non-adjacent locations',
        'No visual pick guides or shadow boards',
        'Debris accumulation under bottom shelving',
        'Inconsistent bin labelling across 3 aisles',
        'No colour-coded urgency/criticality system',
        'No formal audit process in place',
        'Audit results not tracked or displayed',
    ],
    'severity':    ['Medium','Low','High','Medium','High','Medium',
                    'Medium','Low','Medium','Low','High','Medium'],
    'estimated_retrieval_impact_sec': [0, 0, 0, 25, 45, 30, 20, 0, 15, 10, 0, 0],
    'safety_flag': [False,False,True,True,False,False,False,True,False,False,False,False],
})

print(inefficiencies[['id','category','severity','safety_flag']].to_string(index=False))
print(f"\nTotal inefficiencies identified: {len(inefficiencies)}")
print(f"Safety hazards flagged: {inefficiencies['safety_flag'].sum()}")
avg_delay = inefficiencies['estimated_retrieval_impact_sec'].sum()
print(f"Estimated retrieval delay per pick (cumulative): {avg_delay}s ({avg_delay/60:.1f} min)")

# ── 3. INVENTORY LAYOUT REDESIGN ─────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 3: Optimized Inventory Layout Design")
print("=" * 60)

# Simulate parts inventory with frequency and weight
np.random.seed(42)
n_skus = 48
sku_data = pd.DataFrame({
    'sku_id':       [f'SKU-{i:03d}' for i in range(1, n_skus+1)],
    'description':  np.random.choice([
        'O-Ring','Hydraulic Fluid','Filter','Belt','Bolt Kit',
        'Gasket','Lubricant','Fuse','Sensor','Seal Kit'], n_skus),
    'weekly_picks': np.random.randint(1, 40, n_skus),
    'weight_kg':    np.round(np.random.uniform(0.1, 15.0, n_skus), 1),
    'unit_cost':    np.round(np.random.uniform(2, 280, n_skus), 2),
    'current_zone': np.random.choice(['A','B','C','D','E'], n_skus),
})

# Assign optimal zone by frequency + weight (ergonomic principle)
def assign_zone(row):
    if row['weekly_picks'] >= 25:
        return 'A'   # Eye-level, closest to door
    elif row['weekly_picks'] >= 15:
        return 'B' if row['weight_kg'] < 5 else 'C'
    elif row['weekly_picks'] >= 8:
        return 'C'
    elif row['weekly_picks'] >= 3:
        return 'D'
    else:
        return 'E'   # Back/top shelves for slow movers

sku_data['optimal_zone'] = sku_data.apply(assign_zone, axis=1)
sku_data['zone_change']  = sku_data['current_zone'] != sku_data['optimal_zone']

# Estimate retrieval time improvement
sku_data['current_retrieval_sec'] = sku_data['current_zone'].map(
    {'A':15,'B':22,'C':35,'D':50,'E':70})
sku_data['optimal_retrieval_sec'] = sku_data['optimal_zone'].map(
    {'A':15,'B':22,'C':35,'D':50,'E':70})
sku_data['time_saving_sec'] = sku_data['current_retrieval_sec'] - sku_data['optimal_retrieval_sec']
sku_data['weekly_time_saving_sec'] = sku_data['time_saving_sec'] * sku_data['weekly_picks']

relocations   = sku_data['zone_change'].sum()
total_weekly  = sku_data['weekly_time_saving_sec'].sum()
pct_improvement = (sku_data['current_retrieval_sec'] * sku_data['weekly_picks']).sum()

print(f"SKUs requiring relocation: {relocations} / {n_skus}")
print(f"Estimated weekly retrieval time saved: {total_weekly/60:.0f} minutes")
print(f"Estimated retrieval time reduction: {total_weekly / pct_improvement * 100:.1f}%")

zone_summary = sku_data.groupby('optimal_zone').agg(
    sku_count=('sku_id','count'),
    avg_weekly_picks=('weekly_picks','mean'),
    avg_weight=('weight_kg','mean'),
).round(1)
print(f"\nOptimal Zone Allocation:\n{zone_summary}")

sku_data.to_csv('outputs/inventory_layout.csv', index=False)

# ── 4. SUSTAINMENT PLAN ──────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 4: Sustainment Plan & Audit Checklist")
print("=" * 60)

checklist = pd.DataFrame({
    'frequency': ['Daily']*4 + ['Weekly']*6 + ['Monthly']*5,
    'phase':     ['Shine','Shine','Sort','Set_in_Order',
                  'Sort','Set_in_Order','Set_in_Order','Shine','Standardize','Sustain',
                  'Sort','Standardize','Standardize','Sustain','Sustain'],
    'task': [
        'Sweep floor and remove debris from all aisles',
        'Return all tools and parts to designated locations',
        'Remove any items placed outside designated zones',
        'Confirm all bins are returned to home position',
        'Conduct red-tag sweep for obsolete/excess items',
        'Verify all bin labels are readable and correctly placed',
        'Check shadow boards and pick guides are accurate',
        'Inspect shelving for damage, spills, or safety hazards',
        'Confirm SOPs are current and posted at workstation',
        'Complete 5S weekly audit scorecard and post results',
        'Review slow-moving SKUs for removal or reallocation',
        'Update inventory layout map if any changes made',
        'Review colour coding compliance across all zones',
        'Review monthly audit trend and identify top 3 gaps',
        'Report 5S score to team and set improvement target',
    ],
    'responsible': ['Technician']*4 + ['Lead Tech']*6 + ['Supervisor']*5,
    'kpi_target':  [None]*4 +
                   ['0 red-tag items outstanding','100% labels readable',
                    '100% shadow boards accurate','0 safety hazards open',
                    '100% SOPs current','>=80% audit score'] +
                   ['<2% slow-mover >90 days','Layout map current',
                    '>=90% colour compliance','Top gaps documented','>= prev month score'],
})

print(checklist[['frequency','phase','responsible','kpi_target']].to_string(index=False))
checklist.to_csv('outputs/sustainment_checklist.csv', index=False)

# ── 5. TARGET STATE AUDIT PROJECTION ────────────────────────────────────────
print("\n" + "=" * 60)
print("STEP 5: Target State Projections")
print("=" * 60)

target_scores = {
    'Sort': 85, 'Set_in_Order': 88, 'Shine': 90,
    'Standardize': 82, 'Sustain': 75
}
print("Projected 5S Scores After Implementation:")
for phase, score in target_scores.items():
    current = phase_scores.loc[phase_scores['phase']==phase, 'pct_score'].values[0]
    print(f"  {phase:<15} {current:.0f}% → {score}%  (+{score-current:.0f}pts)")
print(f"\nProjected Overall Score: {np.mean(list(target_scores.values())):.1f}%")
print(f"Current Overall Score:   {overall:.1f}%")

# ── 6. VISUALISATIONS ────────────────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Lean 5S Process Improvement — Assessment Dashboard', fontsize=14, fontweight='bold')

# Radar/bar: current vs target scores
phases  = list(target_scores.keys())
current_vals = [phase_scores.loc[phase_scores['phase']==p,'pct_score'].values[0] for p in phases]
target_vals  = list(target_scores.values())
x = np.arange(len(phases))
w = 0.35
axes[0,0].bar(x - w/2, current_vals, w, label='Current', color='steelblue', alpha=0.8)
axes[0,0].bar(x + w/2, target_vals,  w, label='Target',  color='darkorange', alpha=0.8)
axes[0,0].set_xticks(x)
axes[0,0].set_xticklabels([p.replace('_',' ') for p in phases])
axes[0,0].set_title('Current vs. Target 5S Scores (%)')
axes[0,0].set_ylabel('Score (%)')
axes[0,0].axhline(80, color='red', linestyle='--', linewidth=0.8, label='80% target')
axes[0,0].legend()

# Weekly picks by zone
zone_picks = sku_data.groupby('optimal_zone')['weekly_picks'].sum()
axes[0,1].bar(zone_picks.index, zone_picks.values, color='steelblue')
axes[0,1].set_title('Weekly Picks by Optimal Zone')
axes[0,1].set_xlabel('Storage Zone (A=closest)')
axes[0,1].set_ylabel('Total Weekly Picks')

# Severity of inefficiencies
sev_counts = inefficiencies['severity'].value_counts()
colors_sev = {'High':'red','Medium':'orange','Low':'green'}
axes[1,0].bar(sev_counts.index, sev_counts.values,
              color=[colors_sev[s] for s in sev_counts.index])
axes[1,0].set_title('Inefficiencies by Severity')
axes[1,0].set_ylabel('Count')

# Retrieval time improvement scatter
axes[1,1].scatter(sku_data['weekly_picks'], sku_data['current_retrieval_sec'],
                  label='Current', color='steelblue', alpha=0.5, s=40)
axes[1,1].scatter(sku_data['weekly_picks'], sku_data['optimal_retrieval_sec'],
                  label='Optimal', color='darkorange', alpha=0.5, s=40)
axes[1,1].set_title('Retrieval Time vs. Pick Frequency')
axes[1,1].set_xlabel('Weekly Picks')
axes[1,1].set_ylabel('Retrieval Time (sec)')
axes[1,1].legend()

plt.tight_layout()
plt.savefig('outputs/lean_5s_assessment.png', dpi=150, bbox_inches='tight')
print("\nVisualisation saved to outputs/lean_5s_assessment.png")
plt.close()

print("\n" + "=" * 60)
print("ASSESSMENT COMPLETE")
print("=" * 60)

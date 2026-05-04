"""
===============================================================================
PROJECT 1: NHS A&E Performance & Patient Wait Time Analysis
STEP 2: DATA CLEANING
===============================================================================
Author: Ibinabo Adiela
Date: 2026

PURPOSE:
- Rename the actual NHS columns to clean, standardized names
- Fix data types (percentages stored as strings, etc.)
- Handle the 1 null row + drop Unnamed columns
- Create derived columns (breach_rate, season, target flags)
- Generate trust-level clean data and national-level summary

ACTUAL COLUMN STRUCTURE (from 01_load output):
────────────────────────────────────────────────────
The NHS "Provider Level Data" sheet has a GROUPED header structure:
  
  Columns 5-7  = ATTENDANCES by type     (Type 1, Type 2, Type 3)
  Column  8    = TOTAL ATTENDANCES
  Columns 9-11 = WITHIN 4 HOURS by type  (.1 suffix = pandas auto-rename)
  Column  12   = TOTAL WITHIN 4 HOURS
  Columns 13-15= OVER 4 HOURS by type    (.2 suffix)
  Column  16   = TOTAL OVER 4 HOURS (breaches)
  Columns 17-20= PERCENTAGES (all, type1, type2, type3) — stored as STRINGS!
  Columns 21-28= EMERGENCY ADMISSIONS + DECISION TO ADMIT WAITS
===============================================================================
"""

import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

INPUT_PATH = 'data/processed/01_combined_raw.csv'
OUTPUT_FOLDER = 'data/processed/'


# ============================================================================
# STEP 1: LOAD RAW DATA
# ============================================================================

def load_raw_data():
    """Load the combined raw data from Step 1."""
    if not os.path.exists(INPUT_PATH):
        print(f" File not found: {INPUT_PATH}")
        print("   Run 01_load_and_inspect.py first!")
        return None
    
    df = pd.read_csv(INPUT_PATH, low_memory=False)
    print(f" Loaded raw data: {df.shape[0]:,} rows × {df.shape[1]} columns")
    return df


# ============================================================================
# STEP 2: RENAME COLUMNS (exact mapping from YOUR actual data)
# ============================================================================

def rename_columns(df):
    """
    Map the exact NHS column names to clean, analysis-ready names.
    Based on the actual output from 01_load_and_inspect.py.
    """
    
    print("\n STEP 1: Renaming columns...")
    
    # ── Exact column mapping ──
    rename_map = {
        # Identifiers
        'Code':   'org_code',
        'Region': 'region',
        'Name':   'org_name',
        
        # ATTENDANCES (total arrivals by department type)
        'Type 1 Departments - Major A&E':                         'type1_attendances',
        'Type 2 Departments - Single Specialty':                   'type2_attendances',
        'Type 3 Departments - Other A&E/Minor Injury Unit':        'type3_attendances',
        'Total attendances':                                       'total_attendances',
        
        # WITHIN 4 HOURS (seen on time — the .1 suffix is pandas auto-rename for duplicate headers)
        'Type 1 Departments - Major A&E.1':                        'type1_within_4hrs',
        'Type 2 Departments - Single Specialty.1':                 'type2_within_4hrs',
        'Type 3 Departments - Other A&E/Minor Injury Unit.1':      'type3_within_4hrs',
        'Total Attendances < 4 hours':                             'total_within_4hrs',
        
        # OVER 4 HOURS (breaches — the .2 suffix)
        'Type 1 Departments - Major A&E.2':                        'type1_breaches_over4hrs',
        'Type 2 Departments - Single Specialty.2':                 'type2_breaches_over4hrs',
        'Type 3 Departments - Other A&E/Minor Injury Unit.2':      'type3_breaches_over4hrs',
        'Total Attendances > 4 hours':                             'total_breaches_over4hrs',
        
        # PERCENTAGES (currently stored as strings!)
        'Percentage in 4 hours or less (all)':    'pct_within_4hrs_all',
        'Percentage in 4 hours or less (type 1)': 'pct_within_4hrs_type1',
        'Percentage in 4 hours or less (type 2)': 'pct_within_4hrs_type2',
        'Percentage in 4 hours or less (type 3)': 'pct_within_4hrs_type3',
        
        # EMERGENCY ADMISSIONS
        'Emergency Admissions via Type 1 A&E':              'admissions_via_type1',
        'Emergency Admissions via Type 2 A&E':              'admissions_via_type2',
        'Emergency Admissions via Type 3 and 4 A&E':        'admissions_via_type3_4',
        'Total Emergency Admissions via A&E':               'total_admissions_via_ae',
        'Other Emergency admissions (i.e not via A&E)':     'other_admissions_not_via_ae',
        'Total Emergency Admissions':                       'total_emergency_admissions',
        
        # DECISION TO ADMIT WAITS
        'Number of patients spending >4 hours from decision to admit to admission':  'over4hrs_decision_to_admit',
        'Number of patients spending >12 hours from decision to admit to admission': 'over12hrs_decision_to_admit',
    }
    
    # Apply renaming
    df = df.rename(columns=rename_map)
    
    # Drop the Unnamed columns (empty artifacts from Excel merged cells)
    unnamed_cols = [col for col in df.columns if 'Unnamed' in str(col)]
    df = df.drop(columns=unnamed_cols, errors='ignore')
    
    # Report
    print(f"    Renamed {len(rename_map)} columns")
    print(f"     Dropped {len(unnamed_cols)} empty 'Unnamed' columns")
    print(f"\n    Clean column names:")
    for i, col in enumerate(df.columns, 1):
        print(f"      {i:>3}. {col}")
    
    return df


# ============================================================================
# STEP 3: REMOVE NON-DATA ROWS
# ============================================================================

def remove_non_data_rows(df):
    """
    Remove the 1 row where everything is NaN (the null row from each file),
    and clean up org_code values.
    """
    
    print("\ STEP 2: Removing non-data rows...")
    initial = len(df)
    
    # Row 0 of each file is the "England" total (Code = '-')
    # Keep these — they're useful for validation
    # But remove rows where org_name is NaN (the true empty rows)
    df = df.dropna(subset=['org_name'])
    
    # Clean org_code: the England row has Code = '-'
    df['org_code'] = df['org_code'].astype(str).str.strip()
    
    # Flag England rows vs trust rows
    df['is_england_total'] = (df['org_code'] == '-') | (df['org_name'].str.contains('England', case=False, na=False))
    
    england_count = df['is_england_total'].sum()
    trust_count = (~df['is_england_total']).sum()
    
    removed = initial - len(df)
    print(f"    Removed {removed:,} empty rows")
    print(f"    England total rows: {england_count:,}")
    print(f"    Trust-level rows: {trust_count:,}")
    print(f"    Total remaining: {len(df):,}")
    
    return df


# ============================================================================
# STEP 4: FIX DATA TYPES
# ============================================================================

def fix_data_types(df):
    """
    Fix data types — especially the percentage columns stored as strings.
    """
    
    print("\n STEP 3: Fixing data types...")
    
    # ── Create Period (date) column from file_month + file_year ──
    # The original data doesn't have a proper date column, so we build it
    df['period'] = pd.to_datetime(
        df['file_month'].astype(str) + ' 1 ' + df['file_year'].astype(str),
        format='%B %d %Y',
        errors='coerce'
    )
    
    valid_dates = df['period'].notna().sum()
    print(f"    Created 'period' from filenames: {valid_dates:,} valid dates")
    print(f"    Range: {df['period'].min().strftime('%B %Y')} → "
          f"{df['period'].max().strftime('%B %Y')}")
    
    # Add date components
    df['year'] = df['period'].dt.year
    df['month'] = df['period'].dt.month
    df['month_name'] = df['period'].dt.strftime('%B')
    df['quarter'] = df['period'].dt.quarter
    df['year_month'] = df['period'].dt.to_period('M').astype(str)
    
    # NHS financial year (April-March)
    df['nhs_year'] = df.apply(
        lambda r: f"{int(r['year'])}/{int(r['year'])+1}" if r['month'] >= 4
        else f"{int(r['year'])-1}/{int(r['year'])}", axis=1
    )
    
    # ── Fix Percentage columns (stored as strings like '74.5%' or '0.745') ──
    pct_cols = ['pct_within_4hrs_all', 'pct_within_4hrs_type1', 
                'pct_within_4hrs_type2', 'pct_within_4hrs_type3']
    
    for col in pct_cols:
        if col in df.columns:
            # Convert to string, remove %, strip whitespace
            df[col] = (df[col].astype(str)
                       .str.replace('%', '', regex=False)
                       .str.replace(',', '', regex=False)
                       .str.strip())
            
            # Replace NHS placeholder values
            df[col] = df[col].replace(['-', '*', '..', 'N/A', 'nan', 'None', '', ' '], np.nan)
            
            # Convert to numeric
            df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Check if values are 0-1 (ratio) or 0-100 (percentage)
            median_val = df[col].dropna().median()
            if median_val <= 1:
                df[col] = df[col] * 100  # Convert ratio to percentage
                print(f"    {col}: converted from ratio (0-1) → percentage (0-100)")
            else:
                print(f"    {col}: already percentage format (median: {median_val:.1f}%)")
    
    # ── Ensure all count columns are numeric ──
    count_cols = [
        'type1_attendances', 'type2_attendances', 'type3_attendances', 'total_attendances',
        'type1_within_4hrs', 'type2_within_4hrs', 'type3_within_4hrs', 'total_within_4hrs',
        'type1_breaches_over4hrs', 'type2_breaches_over4hrs', 'type3_breaches_over4hrs', 'total_breaches_over4hrs',
        'admissions_via_type1', 'admissions_via_type2', 'admissions_via_type3_4',
        'total_admissions_via_ae', 'other_admissions_not_via_ae', 'total_emergency_admissions',
        'over4hrs_decision_to_admit', 'over12hrs_decision_to_admit',
    ]
    
    for col in count_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    print(f"    All data types fixed")
    
    return df


# ============================================================================
# STEP 5: HANDLE MISSING VALUES
# ============================================================================

def handle_missing_values(df):
    """Handle the small number of missing values."""
    
    print("\n STEP 4: Handling missing values...")
    
    # Check current nulls
    null_summary = df.isnull().sum()
    nulls_with_values = null_summary[null_summary > 0]
    
    if len(nulls_with_values) > 0:
        print(f"   Current nulls:")
        for col, count in nulls_with_values.items():
            if count > 0:
                print(f"      {col:<45} {count:>5} nulls ({count/len(df)*100:.2f}%)")
    
    # ── Drop rows with missing period ──
    before = len(df)
    df = df.dropna(subset=['period'])
    dropped = before - len(df)
    if dropped:
        print(f"     Dropped {dropped} rows with missing dates")
    
    # ── For Type 2/3 columns: NaN → 0 (trust may not have that department type) ──
    type_fill_cols = [
        'type2_attendances', 'type2_within_4hrs', 'type2_breaches_over4hrs',
        'type3_attendances', 'type3_within_4hrs', 'type3_breaches_over4hrs',
        'admissions_via_type2', 'admissions_via_type3_4',
    ]
    for col in type_fill_cols:
        if col in df.columns:
            n = df[col].isna().sum()
            if n > 0:
                df[col] = df[col].fillna(0)
    
    # ── For decision-to-admit waits: NaN → 0 ──
    for col in ['over4hrs_decision_to_admit', 'over12hrs_decision_to_admit']:
        if col in df.columns:
            df[col] = df[col].fillna(0)
    
    remaining = df.isnull().sum().sum()
    print(f"    Remaining null cells: {remaining:,}")
    
    return df


# ============================================================================
# STEP 6: DATA QUALITY CHECKS
# ============================================================================

def data_quality_checks(df):
    """Flag any data quality issues."""
    
    print("\n STEP 5: Data quality checks...")
    
    # ── Negative values ──
    count_cols = [c for c in df.columns if df[c].dtype in ['float64', 'int64']
                  and c not in ['year', 'month', 'quarter', 'file_year']]
    
    for col in count_cols:
        neg = (df[col] < 0).sum()
        if neg > 0:
            print(f"     {col}: {neg} negative values → set to NaN")
            df.loc[df[col] < 0, col] = np.nan
    
    # ── Percentages out of range ──
    for col in ['pct_within_4hrs_all', 'pct_within_4hrs_type1']:
        if col in df.columns:
            bad = ((df[col] < 0) | (df[col] > 100)).sum()
            if bad > 0:
                print(f"     {col}: {bad} values outside 0-100% → clipped")
                df[col] = df[col].clip(0, 100)
    
    # ── Validate: within_4hrs + over_4hrs should ≈ total_attendances ──
    if all(c in df.columns for c in ['total_within_4hrs', 'total_breaches_over4hrs', 'total_attendances']):
        df['_check_sum'] = df['total_within_4hrs'] + df['total_breaches_over4hrs']
        mismatch = (abs(df['_check_sum'] - df['total_attendances']) > 1).sum()
        print(f"    Validation: within_4hrs + over_4hrs = total_attendances → "
              f"{mismatch} mismatches out of {len(df):,}")
        df = df.drop(columns=['_check_sum'])
    
    print(f"    Data quality checks complete")
    return df


# ============================================================================
# STEP 7: CREATE DERIVED COLUMNS
# ============================================================================

def create_derived_columns(df):
    """Create calculated columns for analysis."""
    
    print("\n STEP 6: Creating derived columns...")
    
    # ── Breach Rate (% of patients who waited >4hrs) ──
    df['breach_rate'] = (
        df['total_breaches_over4hrs'] / df['total_attendances'].replace(0, np.nan) * 100
    ).round(2)
    print(f"    'breach_rate' — % of patients waiting >4hrs")
    
    # ── Target flags ──
    df['meets_95_target'] = (df['pct_within_4hrs_all'] >= 95).astype(int)
    df['meets_78_target'] = (df['pct_within_4hrs_all'] >= 78).astype(int)
    df['gap_to_95'] = (df['pct_within_4hrs_all'] - 95).round(2)
    print(f"    'meets_95_target', 'meets_78_target', 'gap_to_95'")
    
    # ── Admission Rate ──
    df['admission_rate'] = (
        df['total_emergency_admissions'] / df['total_attendances'].replace(0, np.nan) * 100
    ).round(2)
    print(f"    'admission_rate' — % of A&E attendees admitted to hospital")
    
    # ── 12-hour wait proportion ──
    df['pct_over12hrs'] = (
        df['over12hrs_decision_to_admit'] / df['total_emergency_admissions'].replace(0, np.nan) * 100
    ).round(2)
    print(f"    'pct_over12hrs' — % of admitted patients waiting >12hrs for a bed")
    
    # ── Type 1 breach rate (Major A&E — the hardest-hit department) ──
    df['type1_breach_rate'] = (
        df['type1_breaches_over4hrs'] / df['type1_attendances'].replace(0, np.nan) * 100
    ).round(2)
    print(f"    'type1_breach_rate' — Major A&E breach rate specifically")
    
    # ── Season ──
    season_map = {12: 'Winter', 1: 'Winter', 2: 'Winter',
                  3: 'Spring', 4: 'Spring', 5: 'Spring',
                  6: 'Summer', 7: 'Summer', 8: 'Summer',
                  9: 'Autumn', 10: 'Autumn', 11: 'Autumn'}
    df['season'] = df['month'].map(season_map)
    print(f"    'season' — Winter/Spring/Summer/Autumn")
    
    # ── Trust size category ──
    # Based on monthly total attendances (excluding England totals)
    trust_mask = ~df['is_england_total']
    df.loc[trust_mask, 'trust_size'] = pd.cut(
        df.loc[trust_mask, 'total_attendances'],
        bins=[0, 5000, 10000, 20000, 35000, float('inf')],
        labels=['Very Small (<5k)', 'Small (5k-10k)', 'Medium (10k-20k)', 
                'Large (20k-35k)', 'Very Large (35k+)']
    )
    print(f"    'trust_size' — categorized by monthly attendance volume")
    
    return df


# ============================================================================
# STEP 8: CREATE NATIONAL SUMMARY
# ============================================================================

def create_national_summary(df):
    """
    Create a clean national-level summary by month.
    We have two options:
      A) Use the 'England' rows already in the data (Code = '-')
      B) Aggregate trust-level rows ourselves
    
    We'll use OPTION A (the official NHS England totals) as primary,
    and validate against Option B.
    """
    
    print("\n STEP 7: Creating national monthly summary...")
    
    # ── Option A: Extract the England total rows ──
    england_df = df[df['is_england_total']].copy()
    england_df = england_df.sort_values('period')
    
    if len(england_df) > 0:
        print(f"    Found {len(england_df)} England total rows (official NHS figures)")
        
        # ── Validate against our own aggregation ──
        trust_df = df[~df['is_england_total']].copy()
        our_totals = trust_df.groupby('period')['total_attendances'].sum()
        nhs_totals = england_df.set_index('period')['total_attendances']
        
        # Compare
        common_periods = our_totals.index.intersection(nhs_totals.index)
        if len(common_periods) > 0:
            diff = abs(our_totals[common_periods] - nhs_totals[common_periods])
            max_diff = diff.max()
            print(f"    Validation: Max difference vs trust-level sum = {max_diff:,.0f}")
            if max_diff < 1000:
                print(f"    England totals match trust-level aggregation — data is consistent!")
            else:
                print(f"     Some discrepancy detected (may be due to late-reporting trusts)")
        
        national = england_df.copy()
    else:
        # Option B: Aggregate ourselves
        print(f"     No England rows found — aggregating from trust-level data")
        trust_df = df[~df['is_england_total']].copy()
        
        sum_cols = [c for c in df.select_dtypes(include=[np.number]).columns
                    if c not in ['year', 'month', 'quarter', 'file_year',
                                 'meets_95_target', 'meets_78_target', 'is_england_total']]
        
        national = trust_df.groupby('period').agg(
            {col: 'sum' for col in sum_cols if col in trust_df.columns}
        ).reset_index()
    
    # ── Recalculate national percentages ──
    if 'total_attendances' in national.columns and 'total_within_4hrs' in national.columns:
        national['pct_within_4hrs_all'] = (
            national['total_within_4hrs'] / national['total_attendances'] * 100
        ).round(2)
    
    if 'total_attendances' in national.columns and 'total_breaches_over4hrs' in national.columns:
        national['breach_rate'] = (
            national['total_breaches_over4hrs'] / national['total_attendances'] * 100
        ).round(2)
    
    if 'type1_attendances' in national.columns and 'type1_within_4hrs' in national.columns:
        national['pct_within_4hrs_type1'] = (
            national['type1_within_4hrs'] / national['type1_attendances'] * 100
        ).round(2)
    
    if 'total_emergency_admissions' in national.columns and 'over12hrs_decision_to_admit' in national.columns:
        national['pct_over12hrs'] = (
            national['over12hrs_decision_to_admit'] / national['total_emergency_admissions'] * 100
        ).round(2)
    
    # ── Ensure date components exist ──
    for col in ['year', 'month', 'month_name', 'quarter', 'year_month', 'nhs_year', 'season']:
        if col not in national.columns and col in df.columns:
            if col == 'year':
                national['year'] = national['period'].dt.year
            elif col == 'month':
                national['month'] = national['period'].dt.month
            elif col == 'month_name':
                national['month_name'] = national['period'].dt.strftime('%B')
            elif col == 'quarter':
                national['quarter'] = national['period'].dt.quarter
            elif col == 'year_month':
                national['year_month'] = national['period'].dt.to_period('M').astype(str)
            elif col == 'season':
                season_map = {12: 'Winter', 1: 'Winter', 2: 'Winter',
                              3: 'Spring', 4: 'Spring', 5: 'Spring',
                              6: 'Summer', 7: 'Summer', 8: 'Summer',
                              9: 'Autumn', 10: 'Autumn', 11: 'Autumn'}
                national['season'] = national['month'].map(season_map)
            elif col == 'nhs_year':
                national['nhs_year'] = national.apply(
                    lambda r: f"{int(r['year'])}/{int(r['year'])+1}" if r['month'] >= 4
                    else f"{int(r['year'])-1}/{int(r['year'])}", axis=1
                )
    
    national = national.sort_values('period').reset_index(drop=True)
    
    print(f"    National summary: {len(national)} months")
    print(f"    {national['period'].min().strftime('%B %Y')} → "
          f"{national['period'].max().strftime('%B %Y')}")
    
    # Quick preview
    print(f"\n    National Summary Preview:")
    preview_cols = ['period', 'total_attendances', 'total_breaches_over4hrs', 'pct_within_4hrs_all']
    preview_cols = [c for c in preview_cols if c in national.columns]
    if preview_cols:
        for _, row in national[preview_cols].head(5).iterrows():
            period = row['period'].strftime('%b %Y') if 'period' in preview_cols else ''
            attend = f"{row.get('total_attendances', 0):>12,.0f}"
            breaches = f"{row.get('total_breaches_over4hrs', 0):>10,.0f}"
            pct = f"{row.get('pct_within_4hrs_all', 0):>6.1f}%"
            print(f"      {period:<12} Attend: {attend}  Breaches: {breaches}  Perf: {pct}")
        print(f"      ... ({len(national)} total months)")
    
    return national


# ============================================================================
# STEP 9: SAVE EVERYTHING
# ============================================================================

def save_clean_data(df, national_df):
    """Save all cleaned datasets."""
    
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    
    # ── Save TRUST-LEVEL data (excluding England totals) ──
    trust_df = df[~df['is_england_total']].copy()
    trust_path = os.path.join(OUTPUT_FOLDER, '02_clean_trust_data.csv')
    trust_df.to_csv(trust_path, index=False)
    print(f"\n Saved trust-level data: {trust_path}")
    print(f"   ({trust_df.shape[0]:,} rows × {trust_df.shape[1]} columns)")
    
    # ── Save NATIONAL SUMMARY ──
    national_path = os.path.join(OUTPUT_FOLDER, '02_clean_national_summary.csv')
    national_df.to_csv(national_path, index=False)
    print(f" Saved national summary: {national_path}")
    print(f"   ({national_df.shape[0]} rows × {national_df.shape[1]} columns)")
    
    # ── Save FULL dataset (trusts + England, for reference) ──
    full_path = os.path.join(OUTPUT_FOLDER, '02_clean_full_data.csv')
    df.to_csv(full_path, index=False)
    print(f" Saved full dataset: {full_path}")
    
    # ════════════════════════════════════════════════════════════════════
    # FINAL REPORT
    # ════════════════════════════════════════════════════════════════════
    print("\n" + "=" * 80)
    print(" FINAL CLEAN DATA REPORT")
    print("=" * 80)
    
    print(f"\n   TRUST-LEVEL DATA:")
    print(f"   {'─' * 50}")
    print(f"   Rows:           {len(trust_df):,}")
    print(f"   Columns:        {len(trust_df.columns)}")
    print(f"   Date range:     {trust_df['period'].min().strftime('%B %Y')} → "
          f"{trust_df['period'].max().strftime('%B %Y')}")
    print(f"   Unique trusts:  {trust_df['org_code'].nunique()}")
    print(f"   Unique months:  {trust_df['period'].nunique()}")
    print(f"   Unique regions: {trust_df['region'].nunique()}")
    print(f"   NaN cells:      {trust_df.isnull().sum().sum():,}")
    
    print(f"\n   NATIONAL SUMMARY:")
    print(f"   {'─' * 50}")
    print(f"   Rows (months):  {len(national_df)}")
    print(f"   Avg monthly attendances:  {national_df['total_attendances'].mean():>12,.0f}")
    print(f"   Avg monthly breaches:     {national_df['total_breaches_over4hrs'].mean():>12,.0f}")
    if 'pct_within_4hrs_all' in national_df.columns:
        print(f"   Avg % within 4hrs:        {national_df['pct_within_4hrs_all'].mean():>11.1f}%")
    
    print(f"\n    ALL CLEAN COLUMNS ({len(trust_df.columns)}):")
    for i, col in enumerate(trust_df.columns, 1):
        dtype = str(trust_df[col].dtype)
        nulls = trust_df[col].isna().sum()
        sample = trust_df[col].dropna().iloc[0] if trust_df[col].notna().any() else 'N/A'
        sample_str = str(sample)[:25]
        print(f"      {i:>3}. {col:<40} {dtype:<12} nulls:{nulls:>5}  e.g. {sample_str}")
    
    print(f"\n" + "=" * 80)


# ============================================================================
# RUN THE FULL PIPELINE
# ============================================================================

if __name__ == "__main__":
    
    print("=" * 80)
    print("  NHS A&E PERFORMANCE ANALYSIS — DATA CLEANING")
    print("  Project by Ibinabo Adiela")
    print("=" * 80)
    
    # Pipeline
    df = load_raw_data()
    
    if df is not None:
        df = rename_columns(df)
        df = remove_non_data_rows(df)
        df = fix_data_types(df)
        df = handle_missing_values(df)
        df = data_quality_checks(df)
        df = create_derived_columns(df)
        
        national_df = create_national_summary(df)
        
        save_clean_data(df, national_df)
        
        print(f"\n NEXT: Run  python 03_descriptive_stats.py")
    else:
        print("\n Run 01_load_and_inspect.py first!")
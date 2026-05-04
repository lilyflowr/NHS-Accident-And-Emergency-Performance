"""
===============================================================================
PROJECT 1: NHS A&E Performance & Patient Wait Time Analysis
STEP 3: DESCRIPTIVE STATISTICS
===============================================================================
Author: Ibinabo Adiela
Date: 2025

PURPOSE:
- National performance overview (headline numbers)
- Monthly trends analysis
- Seasonal analysis (winter pressures hypothesis)
- Trust-level performance rankings
- Year-over-year comparison
- Correlation analysis
- Auto-generate key findings for README and interviews

COLUMNS USED (from 02_clean_data.py):
─────────────────────────────────────
- total_attendances, total_within_4hrs, total_breaches_over4hrs
- pct_within_4hrs_all, pct_within_4hrs_type1
- total_emergency_admissions, over4hrs_decision_to_admit, over12hrs_decision_to_admit
- breach_rate, admission_rate, pct_over12hrs, type1_breach_rate
- season, month_name, nhs_year, period
- org_code, org_name, region
===============================================================================
"""

import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

OUTPUT_FOLDER = 'data/processed/'


def load_clean_data():
    """Load cleaned datasets from Step 2."""
    
    trust_path = os.path.join(OUTPUT_FOLDER, '02_clean_trust_data.csv')
    national_path = os.path.join(OUTPUT_FOLDER, '02_clean_national_summary.csv')
    
    df, national = None, None
    
    if os.path.exists(trust_path):
        df = pd.read_csv(trust_path, parse_dates=['period'])
        print(f" Trust data: {df.shape[0]:,} rows × {df.shape[1]} cols")
    
    if os.path.exists(national_path):
        national = pd.read_csv(national_path, parse_dates=['period'])
        print(f" National data: {national.shape[0]} rows × {national.shape[1]} cols")
    
    if df is None and national is None:
        print(" No clean data found. Run 02_clean_data.py first!")
    
    return df, national


# ============================================================================
# ANALYSIS 1: NATIONAL PERFORMANCE OVERVIEW
# ============================================================================

def national_overview(national):
    """Headline numbers for the entire analysis period."""
    
    print("\n" + "=" * 80)
    print(" ANALYSIS 1: NATIONAL PERFORMANCE OVERVIEW")
    print("=" * 80)
    
    if national is None:
        print("     No national data available.")
        return
    
    n = national.sort_values('period')
    
    print(f"\n    Period: {n['period'].min().strftime('%B %Y')} → "
          f"{n['period'].max().strftime('%B %Y')} ({len(n)} months)")
    
    # ── ATTENDANCES ──
    print(f"\n   {'═' * 50}")
    print(f"   ATTENDANCES")
    print(f"   {'═' * 50}")
    print(f"   Total over entire period:      {n['total_attendances'].sum():>15,.0f}")
    print(f"   Mean monthly:                  {n['total_attendances'].mean():>15,.0f}")
    print(f"   Median monthly:                {n['total_attendances'].median():>15,.0f}")
    print(f"   Std deviation:                 {n['total_attendances'].std():>15,.0f}")
    print(f"   Minimum month:                 {n['total_attendances'].min():>15,.0f} "
          f"({n.loc[n['total_attendances'].idxmin(), 'period'].strftime('%b %Y')})")
    print(f"   Maximum month:                 {n['total_attendances'].max():>15,.0f} "
          f"({n.loc[n['total_attendances'].idxmax(), 'period'].strftime('%b %Y')})")
    
    # ── 4-HOUR PERFORMANCE ──
    if 'pct_within_4hrs_all' in n.columns:
        print(f"\n   {'═' * 50}")
        print(f"   4-HOUR TARGET PERFORMANCE")
        print(f"   {'═' * 50}")
        print(f"   Mean % within 4hrs:            {n['pct_within_4hrs_all'].mean():>14.1f}%")
        print(f"   Median:                        {n['pct_within_4hrs_all'].median():>14.1f}%")
        print(f"   Std deviation:                 {n['pct_within_4hrs_all'].std():>14.1f}%")
        
        best_idx = n['pct_within_4hrs_all'].idxmax()
        worst_idx = n['pct_within_4hrs_all'].idxmin()
        print(f"   Best month:                    {n.loc[best_idx, 'pct_within_4hrs_all']:>14.1f}% "
              f"({n.loc[best_idx, 'period'].strftime('%b %Y')})")
        print(f"   Worst month:                   {n.loc[worst_idx, 'pct_within_4hrs_all']:>14.1f}% "
              f"({n.loc[worst_idx, 'period'].strftime('%b %Y')})")
        
        met_95 = (n['pct_within_4hrs_all'] >= 95).sum()
        met_78 = (n['pct_within_4hrs_all'] >= 78).sum()
        print(f"\n   Months meeting 95% target:     {met_95:>3} / {len(n)} "
              f"({met_95/len(n)*100:.0f}%)")
        print(f"   Months meeting 78% target:     {met_78:>3} / {len(n)} "
              f"({met_78/len(n)*100:.0f}%)")
    
    # ── BREACHES ──
    print(f"\n   {'═' * 50}")
    print(f"   4-HOUR BREACHES")
    print(f"   {'═' * 50}")
    print(f"   Total breaches (entire period): {n['total_breaches_over4hrs'].sum():>14,.0f}")
    print(f"   Mean monthly breaches:          {n['total_breaches_over4hrs'].mean():>14,.0f}")
    if 'breach_rate' in n.columns:
        print(f"   Mean breach rate:               {n['breach_rate'].mean():>13.1f}%")
    
    # ── EMERGENCY ADMISSIONS ──
    if 'total_emergency_admissions' in n.columns:
        print(f"\n   {'═' * 50}")
        print(f"   EMERGENCY ADMISSIONS")
        print(f"   {'═' * 50}")
        print(f"   Total (entire period):          {n['total_emergency_admissions'].sum():>14,.0f}")
        print(f"   Mean monthly:                   {n['total_emergency_admissions'].mean():>14,.0f}")
    
    # ── LONG WAITS ──
    if 'over12hrs_decision_to_admit' in n.columns:
        print(f"\n   {'═' * 50}")
        print(f"   DANGEROUS LONG WAITS (>12hrs decision to admit)")
        print(f"   {'═' * 50}")
        print(f"   Total >12hr waits:              {n['over12hrs_decision_to_admit'].sum():>14,.0f}")
        print(f"   Mean monthly:                   {n['over12hrs_decision_to_admit'].mean():>14,.0f}")
        worst_12hr = n.loc[n['over12hrs_decision_to_admit'].idxmax()]
        print(f"   Worst month:                    {worst_12hr['over12hrs_decision_to_admit']:>14,.0f} "
              f"({worst_12hr['period'].strftime('%b %Y')})")


# ============================================================================
# ANALYSIS 2: MONTHLY TRENDS
# ============================================================================

def monthly_trends(national):
    """Month-over-month trend analysis."""
    
    print("\n" + "=" * 80)
    print(" ANALYSIS 2: MONTHLY TRENDS")
    print("=" * 80)
    
    if national is None:
        return
    
    n = national.sort_values('period').copy()
    n['attend_change'] = n['total_attendances'].diff()
    n['attend_change_pct'] = n['total_attendances'].pct_change() * 100
    
    if 'pct_within_4hrs_all' in n.columns:
        n['perf_change'] = n['pct_within_4hrs_all'].diff()
    
    print(f"\n   {'Month':<12} {'Attendances':>14} {'Change':>12} {'%Chg':>7}  "
          f"{'Perf%':>7} {'PerfChg':>8}")
    print(f"   {'─' * 65}")
    
    for _, row in n.iterrows():
        month = row['period'].strftime('%b %Y')
        attend = f"{row['total_attendances']:,.0f}"
        change = f"{row['attend_change']:+,.0f}" if pd.notna(row['attend_change']) else "—"
        chg_pct = f"{row['attend_change_pct']:+.1f}%" if pd.notna(row['attend_change_pct']) else "—"
        perf = f"{row.get('pct_within_4hrs_all', 0):.1f}%" if pd.notna(row.get('pct_within_4hrs_all')) else "—"
        perf_chg = f"{row.get('perf_change', 0):+.1f}pp" if pd.notna(row.get('perf_change')) else "—"
        print(f"   {month:<12} {attend:>14} {change:>12} {chg_pct:>7}  {perf:>7} {perf_chg:>8}")
    
    # Overall direction
    if 'pct_within_4hrs_all' in n.columns and len(n) >= 4:
        first_q = n.head(len(n)//4)['pct_within_4hrs_all'].mean()
        last_q = n.tail(len(n)//4)['pct_within_4hrs_all'].mean()
        trend = "IMPROVING " if last_q > first_q else "DECLINING " if last_q < first_q else "STABLE"
        print(f"\n   Overall trend: {trend}")
        print(f"   First quarter avg: {first_q:.1f}% → Last quarter avg: {last_q:.1f}% "
              f"({last_q - first_q:+.1f}pp)")


# ============================================================================
# ANALYSIS 3: SEASONAL ANALYSIS (WINTER PRESSURES)
# ============================================================================

def seasonal_analysis(national):
    """Test the winter pressures hypothesis."""
    
    print("\n" + "=" * 80)
    print(" ANALYSIS 3: SEASONAL ANALYSIS — Winter Pressures")
    print("=" * 80)
    
    if national is None or 'season' not in national.columns:
        return
    
    # ── By Season ──
    season_order = ['Winter', 'Spring', 'Summer', 'Autumn']
    
    print(f"\n   ── PERFORMANCE BY SEASON ──\n")
    print(f"   {'Season':<10} {'Avg Attend':>14} {'Avg Breaches':>14} "
          f"{'Avg Perf%':>10} {'Min Perf%':>10} {'Max Perf%':>10}")
    print(f"   {'─' * 68}")
    
    for season in season_order:
        s = national[national['season'] == season]
        if len(s) == 0:
            continue
        attend = s['total_attendances'].mean()
        breaches = s['total_breaches_over4hrs'].mean()
        perf = s['pct_within_4hrs_all'].mean() if 'pct_within_4hrs_all' in s.columns else 0
        perf_min = s['pct_within_4hrs_all'].min() if 'pct_within_4hrs_all' in s.columns else 0
        perf_max = s['pct_within_4hrs_all'].max() if 'pct_within_4hrs_all' in s.columns else 0
        
        emoji = {'Winter': '❄️', 'Spring': '🌸', 'Summer': '☀️', 'Autumn': '🍂'}.get(season, '')
        print(f"   {emoji} {season:<8} {attend:>14,.0f} {breaches:>14,.0f} "
              f"{perf:>9.1f}% {perf_min:>9.1f}% {perf_max:>9.1f}%")
    
    if 'pct_within_4hrs_all' in national.columns:
        winter = national[national['season'] == 'Winter']['pct_within_4hrs_all'].mean()
        summer = national[national['season'] == 'Summer']['pct_within_4hrs_all'].mean()
        gap = summer - winter
        
        print(f"\n     Winter avg performance: {winter:.1f}%")
        print(f"     Summer avg performance: {summer:.1f}%")
        print(f"    Winter-to-Summer gap: {gap:.1f} percentage points")
        
        if gap > 0:
            print(f"\n    FINDING: Winter pressures hypothesis CONFIRMED")
            print(f"      Performance drops by {gap:.1f}pp in winter months (Dec-Feb)")
            print(f"      RECOMMENDATION: Pre-allocate resources from October to prepare")
        else:
            print(f"\n    FINDING: No clear winter pressure pattern in this period")
    
    # ── By Individual Month ──
    print(f"\n   ── PERFORMANCE BY MONTH (averaged across years) ──\n")
    
    month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    
    if 'month_name' in national.columns and 'pct_within_4hrs_all' in national.columns:
        monthly = national.groupby('month_name').agg({
            'total_attendances': 'mean',
            'total_breaches_over4hrs': 'mean',
            'pct_within_4hrs_all': 'mean'
        }).round(1)
        
        # Reindex to calendar order
        monthly = monthly.reindex([m for m in month_order if m in monthly.index])
        
        for month_name, row in monthly.iterrows():
            bar_len = int(row['pct_within_4hrs_all'] / 5)
            bar = '█' * bar_len + '░' * (20 - bar_len)
            print(f"   {month_name:<12} {row['pct_within_4hrs_all']:>5.1f}% {bar} "
                  f"Attend: {row['total_attendances']:>12,.0f}")
        
        worst_month = monthly['pct_within_4hrs_all'].idxmin()
        best_month = monthly['pct_within_4hrs_all'].idxmax()
        print(f"\n    Worst month: {worst_month} ({monthly.loc[worst_month, 'pct_within_4hrs_all']:.1f}%)")
        print(f"    Best month:  {best_month} ({monthly.loc[best_month, 'pct_within_4hrs_all']:.1f}%)")


# ============================================================================
# ANALYSIS 4: TRUST-LEVEL PERFORMANCE
# ============================================================================

def trust_performance(df, top_n=10):
    """Rank trusts by performance."""
    
    print("\n" + "=" * 80)
    print(" ANALYSIS 4: TRUST-LEVEL PERFORMANCE RANKINGS")
    print("=" * 80)
    
    if df is None or 'org_code' not in df.columns:
        return None
    
    # Aggregate to one row per trust
    agg_dict = {
        'total_attendances': ['sum', 'mean'],
        'total_breaches_over4hrs': 'sum',
        'period': 'count',
        'region': 'first',
        'org_name': 'first',
    }
    
    if 'pct_within_4hrs_all' in df.columns:
        agg_dict['pct_within_4hrs_all'] = 'mean'
    
    trust = df.groupby('org_code').agg(agg_dict)
    trust.columns = ['_'.join(col).strip('_') if isinstance(col, tuple) else col 
                     for col in trust.columns]
    trust = trust.reset_index()
    
    # Clean up column names from aggregation
    trust = trust.rename(columns={
        'total_attendances_sum': 'total_attend_all_months',
        'total_attendances_mean': 'avg_monthly_attend',
        'total_breaches_over4hrs_sum': 'total_breaches_all_months',
        'period_count': 'months_reported',
        'pct_within_4hrs_all_mean': 'avg_pct_within_4hrs',
        'region_first': 'region',
        'org_name_first': 'org_name',
    })
    
    n_trusts = len(trust)
    print(f"\n   Total trusts: {n_trusts}")
    
    # ── TOP 10 BY VOLUME ──
    print(f"\n   ── TOP {top_n} TRUSTS BY TOTAL ATTENDANCES ──\n")
    top_vol = trust.nlargest(top_n, 'total_attend_all_months')
    for i, (_, row) in enumerate(top_vol.iterrows(), 1):
        name = str(row.get('org_name', ''))[:42]
        total = row['total_attend_all_months']
        avg = row['avg_monthly_attend']
        perf = row.get('avg_pct_within_4hrs', 0)
        print(f"   {i:>3}. {name:<42} Total: {total:>10,.0f}  "
              f"Avg/mo: {avg:>8,.0f}  Perf: {perf:.1f}%")
    
    # ── BEST PERFORMING ──
    if 'avg_pct_within_4hrs' in trust.columns:
        # Only trusts with sufficient data (reported for most months)
        active = trust[trust['months_reported'] >= trust['months_reported'].median()]
        
        print(f"\n   ── TOP {top_n} BEST PERFORMING TRUSTS ──\n")
        best = active.nlargest(top_n, 'avg_pct_within_4hrs')
        for i, (_, row) in enumerate(best.iterrows(), 1):
            name = str(row.get('org_name', ''))[:42]
            perf = row['avg_pct_within_4hrs']
            print(f"   {i:>3}. {name:<42} Avg perf: {perf:>6.1f}%  "
                  f"(Attend/mo: {row['avg_monthly_attend']:>8,.0f})")
        
        print(f"\n   ── TOP {top_n} WORST PERFORMING TRUSTS ──\n")
        worst = active.nsmallest(top_n, 'avg_pct_within_4hrs')
        for i, (_, row) in enumerate(worst.iterrows(), 1):
            name = str(row.get('org_name', ''))[:42]
            perf = row['avg_pct_within_4hrs']
            print(f"   {i:>3}. {name:<42} Avg perf: {perf:>6.1f}%  "
                  f"(Attend/mo: {row['avg_monthly_attend']:>8,.0f})")
        
        # ── Distribution ──
        perf_col = trust['avg_pct_within_4hrs'].dropna()
        print(f"\n   ── PERFORMANCE DISTRIBUTION ──\n")
        print(f"   Mean:       {perf_col.mean():.1f}%")
        print(f"   Median:     {perf_col.median():.1f}%")
        print(f"   Std Dev:    {perf_col.std():.1f}%")
        print(f"   Min:        {perf_col.min():.1f}%")
        print(f"   25th pctl:  {perf_col.quantile(0.25):.1f}%")
        print(f"   75th pctl:  {perf_col.quantile(0.75):.1f}%")
        print(f"   Max:        {perf_col.max():.1f}%")
        
        meet_95 = (perf_col >= 95).sum()
        meet_78 = (perf_col >= 78).sum()
        below_70 = (perf_col < 70).sum()
        print(f"\n   Trusts avg ≥95%: {meet_95} ({meet_95/len(perf_col)*100:.0f}%)")
        print(f"   Trusts avg ≥78%: {meet_78} ({meet_78/len(perf_col)*100:.0f}%)")
        print(f"   Trusts avg <70%: {below_70} ({below_70/len(perf_col)*100:.0f}%)")
    
    # ── By Region ──
    if 'region' in trust.columns and 'avg_pct_within_4hrs' in trust.columns:
        print(f"\n   ── PERFORMANCE BY REGION ──\n")
        region_perf = trust.groupby('region')['avg_pct_within_4hrs'].agg(['mean', 'count']).round(1)
        region_perf = region_perf.sort_values('mean', ascending=False)
        
        for region, row in region_perf.iterrows():
            r_name = str(region)[:45]
            print(f"   {r_name:<45} {row['mean']:>5.1f}%  ({int(row['count'])} trusts)")
    
    # Save trust summary
    trust.to_csv(os.path.join(OUTPUT_FOLDER, '03_trust_summary.csv'), index=False)
    print(f"\n    Saved: data/processed/03_trust_summary.csv")
    
    return trust


# ============================================================================
# ANALYSIS 5: YEAR-OVER-YEAR
# ============================================================================

def year_over_year(national):
    """Compare NHS financial years."""
    
    print("\n" + "=" * 80)
    print(" ANALYSIS 5: YEAR-OVER-YEAR COMPARISON (NHS Financial Year)")
    print("=" * 80)
    
    if national is None or 'nhs_year' not in national.columns:
        return
    
    yearly = national.groupby('nhs_year').agg({
        'total_attendances': ['sum', 'mean'],
        'total_breaches_over4hrs': 'sum',
        'pct_within_4hrs_all': 'mean' if 'pct_within_4hrs_all' in national.columns else 'count',
        'period': 'count',
    })
    yearly.columns = ['total_attend', 'avg_monthly_attend', 'total_breaches', 
                      'avg_perf', 'months']
    yearly = yearly.reset_index()
    
    print(f"\n   {'NHS Year':<15} {'Total Attend':>14} {'Avg Monthly':>14} "
          f"{'Avg Perf':>10} {'Breaches':>14} {'Months':>7}")
    print(f"   {'─' * 75}")
    
    for _, row in yearly.iterrows():
        print(f"   {row['nhs_year']:<15} {row['total_attend']:>14,.0f} "
              f"{row['avg_monthly_attend']:>14,.0f} "
              f"{row['avg_perf']:>9.1f}% {row['total_breaches']:>14,.0f} "
              f"{row['months']:>7.0f}")


# ============================================================================
# ANALYSIS 6: CORRELATION
# ============================================================================

def correlation_analysis(df):
    """Explore relationships between variables."""
    
    print("\n" + "=" * 80)
    print(" ANALYSIS 6: CORRELATION ANALYSIS")
    print("=" * 80)
    
    if df is None:
        return
    
    corr_cols = ['total_attendances', 'total_breaches_over4hrs', 'pct_within_4hrs_all',
                 'total_emergency_admissions', 'over4hrs_decision_to_admit',
                 'over12hrs_decision_to_admit', 'breach_rate', 'admission_rate',
                 'type1_breach_rate']
    
    available = [c for c in corr_cols if c in df.columns]
    
    if len(available) < 2:
        print("     Not enough numeric columns.")
        return
    
    corr = df[available].corr().round(3)
    
    print(f"\n   ── KEY CORRELATIONS ──\n")
    
    pairs = [
        ('total_attendances', 'pct_within_4hrs_all', 'Volume vs Performance'),
        ('total_attendances', 'total_breaches_over4hrs', 'Volume vs Breaches'),
        ('breach_rate', 'admission_rate', 'Breach Rate vs Admission Rate'),
        ('total_breaches_over4hrs', 'over12hrs_decision_to_admit', 'Breaches vs 12hr+ Waits'),
        ('type1_breach_rate', 'pct_within_4hrs_all', 'Type1 Breach Rate vs Overall Perf'),
    ]
    
    for col1, col2, label in pairs:
        if col1 in available and col2 in available:
            r = corr.loc[col1, col2]
            strength = "Strong" if abs(r) > 0.7 else "Moderate" if abs(r) > 0.4 else "Weak"
            direction = "positive" if r > 0 else "negative"
            print(f"   {label:<40} r = {r:>+.3f}  ({strength} {direction})")
    
    corr.to_csv(os.path.join(OUTPUT_FOLDER, '03_correlation_matrix.csv'))
    print(f"\n    Saved: data/processed/03_correlation_matrix.csv")


# ============================================================================
# ANALYSIS 7: KEY FINDINGS
# ============================================================================

def key_findings(national, trust_summary):
    """Auto-generate key findings for README and interview prep."""
    
    print("\n" + "=" * 80)
    print(" KEY FINDINGS (Use in your README & Interview Answers!)")
    print("=" * 80)
    
    findings = []
    
    if national is not None and 'pct_within_4hrs_all' in national.columns:
        avg = national['pct_within_4hrs_all'].mean()
        findings.append(
            f"1. National average 4-hour performance was {avg:.1f}%, "
            f"well below the 95% target and {'above' if avg >= 78 else 'below'} the 78% new standard."
        )
        
        met_95 = (national['pct_within_4hrs_all'] >= 95).sum()
        findings.append(
            f"2. Only {met_95} out of {len(national)} months nationally met the 95% target."
        )
    
    if national is not None and 'season' in national.columns and 'pct_within_4hrs_all' in national.columns:
        winter = national[national['season'] == 'Winter']['pct_within_4hrs_all'].mean()
        summer = national[national['season'] == 'Summer']['pct_within_4hrs_all'].mean()
        gap = summer - winter
        if gap > 0:
            findings.append(
                f"3. Winter pressures confirmed: performance drops {gap:.1f}pp "
                f"(Winter: {winter:.1f}% vs Summer: {summer:.1f}%)."
            )
    
    if national is not None and 'total_breaches_over4hrs' in national.columns:
        total_breaches = national['total_breaches_over4hrs'].sum()
        findings.append(
            f"4. {total_breaches:,.0f} patients breached the 4-hour target over the analysis period."
        )
    
    if trust_summary is not None and 'avg_pct_within_4hrs' in trust_summary.columns:
        meet_95 = (trust_summary['avg_pct_within_4hrs'] >= 95).sum()
        total = len(trust_summary)
        findings.append(
            f"5. Only {meet_95} out of {total} trusts ({meet_95/total*100:.0f}%) averaged ≥95%."
        )
    
    if national is not None and 'over12hrs_decision_to_admit' in national.columns:
        total_12hr = national['over12hrs_decision_to_admit'].sum()
        findings.append(
            f"6. {total_12hr:,.0f} patients waited >12 hours from decision-to-admit — "
            f"a critical patient safety concern."
        )
    
    findings.append(
        "7. RECOMMENDATION: Pre-allocate resources in October before winter surge (Dec-Feb)."
    )
    findings.append(
        "8. RECOMMENDATION: Focus improvement on consistently underperforming trusts "
        "identified in the trust-level analysis."
    )
    
    for f in findings:
        print(f"\n   {f}")
    
    # Save
    with open(os.path.join(OUTPUT_FOLDER, '03_key_findings.txt'), 'w') as file:
        file.write("NHS A&E Performance Analysis — Key Findings\n")
        file.write("=" * 50 + "\n\n")
        for f in findings:
            file.write(f + "\n\n")
    
    print(f"\n    Saved: data/processed/03_key_findings.txt")
    return findings


# ============================================================================
# RUN ALL
# ============================================================================

if __name__ == "__main__":
    
    print("=" * 80)
    print("  NHS A&E PERFORMANCE ANALYSIS — DESCRIPTIVE STATISTICS")
    print("  Project by Ibinabo Adiela")
    print("=" * 80)
    
    df, national = load_clean_data()
    
    if df is not None or national is not None:
        national_overview(national)
        monthly_trends(national)
        seasonal_analysis(national)
        trust_summary = trust_performance(df, top_n=10)
        year_over_year(national)
        correlation_analysis(df)
        findings = key_findings(national, trust_summary)
        
        print(f"\n\n NEXT: Run  python 04_visualize.py")
    else:
        print("\n Run 02_clean_data.py first!")
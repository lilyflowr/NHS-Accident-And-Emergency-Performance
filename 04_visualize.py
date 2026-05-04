"""
===============================================================================
PROJECT 1: NHS A&E Performance & Patient Wait Time Analysis
STEP 4: VISUALIZATIONS
===============================================================================
Author: Ibinabo Adiela
Date: 2026

CHARTS GENERATED:
1. National 4-hour performance trend (line)
2. Monthly attendance volume + breaches (bar + line)
3. Seasonal heatmap (month × year)
4. Trust performance distribution (histogram + boxplot)
5. Top 10 vs Bottom 10 trusts (horizontal bar)
6. Volume vs Performance scatter
7. Seasonal comparison (grouped bar)
8. 12-hour waits trend (area)
9. Executive dashboard summary (multi-panel)

All saved to: outputs/charts/
===============================================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')

# ── Style ──
sns.set_style("whitegrid")
plt.rcParams.update({
    'figure.figsize': (14, 7),
    'figure.dpi': 150,
    'font.size': 12,
    'axes.titlesize': 16,
    'axes.titleweight': 'bold',
    'axes.labelsize': 13,
    'xtick.labelsize': 11,
    'ytick.labelsize': 11,
    'legend.fontsize': 11,
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
    'axes.edgecolor': '#333333',
    'grid.alpha': 0.3,
})

# NHS colors
BLUE = '#005EB8'
DARK_BLUE = '#003087'
LIGHT_BLUE = '#41B6E6'
GREEN = '#009639'
RED = '#DA291C'
YELLOW = '#FAE100'
GREY = '#768692'
ORANGE = '#ED8B00'

OUTPUT = 'outputs/charts/'
os.makedirs(OUTPUT, exist_ok=True)


def load_data():
    """Load all processed data."""
    d = {}
    
    for name, path in [
        ('trust', 'data/processed/02_clean_trust_data.csv'),
        ('national', 'data/processed/02_clean_national_summary.csv'),
        ('trust_summary', 'data/processed/03_trust_summary.csv'),
    ]:
        if os.path.exists(path):
            parse = ['period'] if name != 'trust_summary' else None
            d[name] = pd.read_csv(path, parse_dates=parse) if parse else pd.read_csv(path)
            print(f" {name}: {d[name].shape}")
    
    return d


# ============================================================================
# CHART 1: Performance Trend
# ============================================================================

def chart_01(n):
    fig, ax = plt.subplots(figsize=(14, 7))
    ns = n.sort_values('period')
    
    ax.plot(ns['period'], ns['pct_within_4hrs_all'], color=BLUE, lw=2.5,
            marker='o', markersize=5, label='% Within 4 Hours', zorder=3)
    ax.fill_between(ns['period'], ns['pct_within_4hrs_all'], alpha=0.1, color=BLUE)
    
    ax.axhline(95, color=GREEN, ls='--', lw=1.5, alpha=0.8, label='95% Target (Original)')
    ax.axhline(78, color=ORANGE, ls='--', lw=1.5, alpha=0.8, label='78% Target (2025/26)')
    
    # Annotate best/worst
    best = ns.loc[ns['pct_within_4hrs_all'].idxmax()]
    worst = ns.loc[ns['pct_within_4hrs_all'].idxmin()]
    
    ax.annotate(f"Best: {best['pct_within_4hrs_all']:.1f}%\n{best['period'].strftime('%b %Y')}",
                xy=(best['period'], best['pct_within_4hrs_all']),
                xytext=(15, 15), textcoords='offset points', fontsize=10, color=GREEN,
                fontweight='bold', arrowprops=dict(arrowstyle='->', color=GREEN))
    ax.annotate(f"Worst: {worst['pct_within_4hrs_all']:.1f}%\n{worst['period'].strftime('%b %Y')}",
                xy=(worst['period'], worst['pct_within_4hrs_all']),
                xytext=(15, -25), textcoords='offset points', fontsize=10, color=RED,
                fontweight='bold', arrowprops=dict(arrowstyle='->', color=RED))
    
    ax.set_title('NHS A&E: Percentage of Patients Seen Within 4 Hours\n(National Monthly Trend)', pad=15)
    ax.set_xlabel('Month')
    ax.set_ylabel('% Patients Seen Within 4 Hours')
    ax.legend(loc='lower left')
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b\n%Y'))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.set_ylim(50, 100)
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT}01_performance_trend.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f" 01_performance_trend.png")


# ============================================================================
# CHART 2: Attendance + Breaches
# ============================================================================

def chart_02(n):
    fig, ax1 = plt.subplots(figsize=(14, 7))
    ns = n.sort_values('period')
    x = range(len(ns))
    
    ax1.bar(x, ns['total_attendances'] / 1e6, color=LIGHT_BLUE, alpha=0.7,
            width=0.6, label='Total Attendances', edgecolor='white')
    ax1.set_ylabel('Total Attendances (Millions)', color=BLUE)
    ax1.tick_params(axis='y', labelcolor=BLUE)
    
    ax2 = ax1.twinx()
    ax2.plot(x, ns['total_breaches_over4hrs'] / 1e3, color=RED, lw=2.5,
             marker='s', markersize=5, label='4-Hour Breaches')
    ax2.set_ylabel('Breaches (Thousands)', color=RED)
    ax2.tick_params(axis='y', labelcolor=RED)
    
    labels = ns['period'].dt.strftime('%b\n%Y').tolist()
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=9)
    ax1.set_title('NHS A&E: Monthly Attendance Volume & 4-Hour Breaches', pad=15)
    
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT}02_attendance_breaches.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f" 02_attendance_breaches.png")

# ============================================================================
# CHART 3: Seasonal Heatmap
# ============================================================================

def chart_03(n):
    fig, ax = plt.subplots(figsize=(14, 6))
    
    n['_year'] = n['period'].dt.year
    n['_month'] = n['period'].dt.month
    
    pivot = n.pivot_table(values='pct_within_4hrs_all', index='_month',
                          columns='_year', aggfunc='mean')
    
    month_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    pivot = pivot.reindex(range(1, 13))
    
    sns.heatmap(pivot, annot=True, fmt='.1f', cmap='RdYlGn', center=78,
                vmin=55, vmax=100, linewidths=1, linecolor='white',
                cbar_kws={'label': '% Within 4 Hours', 'shrink': 0.8}, ax=ax)
    
    ax.set_yticklabels(month_labels, rotation=0)
    ax.set_title('NHS A&E Performance Heatmap: % Within 4 Hours by Month & Year\n'
                 '(Red = Poor, Green = Good)', pad=15)
    ax.set_xlabel('Year')
    ax.set_ylabel('Month')
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT}03_seasonal_heatmap.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f" 03_seasonal_heatmap.png")


# ============================================================================
# CHART 4: Trust Distribution
# ============================================================================

def chart_04(ts):
    if 'avg_pct_within_4hrs' not in ts.columns:
        return
    
    perf = ts['avg_pct_within_4hrs'].dropna()
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10),
                                     gridspec_kw={'height_ratios': [3, 1]})
    
    n_bins, bins, patches = ax1.hist(perf, bins=30, color=LIGHT_BLUE,
                                      edgecolor='white', alpha=0.8)
    for patch, left in zip(patches, bins[:-1]):
        if left >= 95: patch.set_facecolor(GREEN)
        elif left >= 78: patch.set_facecolor(LIGHT_BLUE)
        else: patch.set_facecolor(RED)
    
    ax1.axvline(95, color=GREEN, ls='--', lw=2, label='95% Target')
    ax1.axvline(78, color=ORANGE, ls='--', lw=2, label='78% Target')
    ax1.axvline(perf.median(), color=DARK_BLUE, ls='-', lw=2,
                label=f'Median: {perf.median():.1f}%')
    
    meet_95 = (perf >= 95).sum()
    meet_78 = (perf >= 78).sum()
    below_70 = (perf < 70).sum()
    
    txt = (f'Total Trusts: {len(perf)}\n'
           f'Meeting 95%: {meet_95} ({meet_95/len(perf)*100:.0f}%)\n'
           f'Meeting 78%: {meet_78} ({meet_78/len(perf)*100:.0f}%)\n'
           f'Below 70%: {below_70} ({below_70/len(perf)*100:.0f}%)')
    ax1.text(0.98, 0.95, txt, transform=ax1.transAxes, fontsize=11,
             va='top', ha='right', bbox=dict(boxstyle='round', fc='white', alpha=0.8))
    
    ax1.set_title('Distribution of Average A&E Performance Across NHS Trusts', pad=15)
    ax1.set_xlabel('Average % Within 4 Hours')
    ax1.set_ylabel('Number of Trusts')
    ax1.legend(loc='upper left')
    
    bp = ax2.boxplot(perf, vert=False, widths=0.6, patch_artist=True,
                     boxprops=dict(facecolor=LIGHT_BLUE, alpha=0.6),
                     medianprops=dict(color=DARK_BLUE, lw=2),
                     flierprops=dict(marker='o', markerfacecolor=RED, markersize=4))
    ax2.axvline(95, color=GREEN, ls='--', lw=2)
    ax2.axvline(78, color=ORANGE, ls='--', lw=2)
    ax2.set_xlabel('Average % Within 4 Hours')
    ax2.set_yticklabels(['All Trusts'])
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT}04_trust_distribution.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f" 04_trust_distribution.png")


# ============================================================================
# CHART 5: Top vs Bottom Trusts
# ============================================================================

def chart_05(ts, top_n=10):
    if 'avg_pct_within_4hrs' not in ts.columns:
        return
    
    name_col = 'org_name' if 'org_name' in ts.columns else 'org_code'
    active = ts[ts['months_reported'] >= ts['months_reported'].median()]
    
    top = active.nlargest(top_n, 'avg_pct_within_4hrs')
    bot = active.nsmallest(top_n, 'avg_pct_within_4hrs')
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8))
    
    # Best
    names = [str(n)[:35] for n in top[name_col]]
    vals = top['avg_pct_within_4hrs'].values
    bars1 = ax1.barh(range(len(top)), vals, color=GREEN, alpha=0.8, edgecolor='white')
    ax1.set_yticks(range(len(top)))
    ax1.set_yticklabels(names, fontsize=10)
    ax1.set_xlabel('Average % Within 4 Hours')
    ax1.set_title(f'Top {top_n} Best Performing', fontweight='bold')
    ax1.axvline(95, color='black', ls='--', lw=1, alpha=0.3)
    ax1.invert_yaxis()
    for bar, v in zip(bars1, vals):
        ax1.text(v - 2, bar.get_y() + bar.get_height()/2, f'{v:.1f}%',
                va='center', ha='right', fontsize=10, color='white', fontweight='bold')
    
    # Worst
    names2 = [str(n)[:35] for n in bot[name_col]]
    vals2 = bot['avg_pct_within_4hrs'].values
    bars2 = ax2.barh(range(len(bot)), vals2, color=RED, alpha=0.8, edgecolor='white')
    ax2.set_yticks(range(len(bot)))
    ax2.set_yticklabels(names2, fontsize=10)
    ax2.set_xlabel('Average % Within 4 Hours')
    ax2.set_title(f'Top {top_n} Worst Performing', fontweight='bold')
    ax2.axvline(78, color=ORANGE, ls='--', lw=1, alpha=0.5)
    ax2.invert_yaxis()
    for bar, v in zip(bars2, vals2):
        ax2.text(v + 0.5, bar.get_y() + bar.get_height()/2, f'{v:.1f}%',
                va='center', ha='left', fontsize=10, color=RED, fontweight='bold')
    
    plt.suptitle('NHS A&E: Best vs Worst Performing Trusts', fontsize=16,
                 fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(f'{OUTPUT}05_top_bottom_trusts.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f" 05_top_bottom_trusts.png")


# ============================================================================
# CHART 6: Scatter — Volume vs Performance
# ============================================================================

def chart_06(ts):
    if 'avg_pct_within_4hrs' not in ts.columns:
        return
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    acol = 'avg_monthly_attend' if 'avg_monthly_attend' in ts.columns else 'total_attend_all_months'
    data = ts[[acol, 'avg_pct_within_4hrs']].dropna()
    
    sc = ax.scatter(data[acol], data['avg_pct_within_4hrs'], c=data['avg_pct_within_4hrs'],
                    cmap='RdYlGn', s=60, alpha=0.7, edgecolors='white', lw=0.5,
                    vmin=55, vmax=100)
    
    ax.axhline(95, color=GREEN, ls='--', lw=1.5, alpha=0.7, label='95% Target')
    ax.axhline(78, color=ORANGE, ls='--', lw=1.5, alpha=0.7, label='78% Target')
    
    z = np.polyfit(data[acol], data['avg_pct_within_4hrs'], 1)
    p = np.poly1d(z)
    xl = np.linspace(data[acol].min(), data[acol].max(), 100)
    ax.plot(xl, p(xl), color=RED, ls='-', lw=2, alpha=0.5, label='Trend Line')
    
    corr = data[acol].corr(data['avg_pct_within_4hrs'])
    ax.text(0.02, 0.02, f'Correlation: r = {corr:.3f}', transform=ax.transAxes,
            fontsize=12, fontweight='bold',
            bbox=dict(boxstyle='round', fc='white', alpha=0.8))
    
    ax.set_title('Does Higher A&E Volume Lead to Worse Performance?', pad=15)
    ax.set_xlabel('Average Monthly Attendances')
    ax.set_ylabel('Average % Within 4 Hours')
    ax.legend(loc='lower right')
    plt.colorbar(sc, label='% Within 4 Hours', shrink=0.8)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f'{x:,.0f}'))
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT}06_volume_vs_performance.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f" 06_volume_vs_performance.png")


# ============================================================================
# CHART 7: Seasonal Comparison
# ============================================================================

def chart_07(n):
    if 'season' not in n.columns:
        return
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
    
    order = ['Winter', 'Spring', 'Summer', 'Autumn']
    colors = {'Winter': '#4A90D9', 'Spring': '#7BC67E', 'Summer': '#F5A623', 'Autumn': '#D0021B'}
    
    # Performance
    for season in order:
        s = n[n['season'] == season]
        if len(s) == 0:
            continue
        avg = s['pct_within_4hrs_all'].mean()
        std = s['pct_within_4hrs_all'].std()
        bar = ax1.bar(season, avg, yerr=std, color=colors[season], edgecolor='white',
                      alpha=0.85, capsize=5)
        ax1.text(bar[0].get_x() + bar[0].get_width()/2, bar[0].get_height() + 0.5,
                f'{avg:.1f}%', ha='center', fontsize=12, fontweight='bold')
    
    ax1.axhline(95, color='black', ls='--', lw=1, alpha=0.3, label='95% Target')
    ax1.axhline(78, color=ORANGE, ls='--', lw=1, alpha=0.5, label='78% Target')
    ax1.set_title('Average Performance by Season', fontweight='bold')
    ax1.set_ylabel('% Within 4 Hours')
    ax1.set_ylim(50, 100)
    ax1.legend()
    
    # Attendances
    for season in order:
        s = n[n['season'] == season]
        if len(s) == 0:
            continue
        avg = s['total_attendances'].mean() / 1e6
        bar = ax2.bar(season, avg, color=colors[season], edgecolor='white', alpha=0.85)
        ax2.text(bar[0].get_x() + bar[0].get_width()/2, bar[0].get_height() + 0.01,
                f'{avg:.2f}M', ha='center', fontsize=12, fontweight='bold')
    
    ax2.set_title('Average Monthly Attendances by Season', fontweight='bold')
    ax2.set_ylabel('Attendances (Millions)')
    
    plt.suptitle('NHS A&E: Seasonal Patterns — Winter Pressures Analysis',
                 fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(f'{OUTPUT}07_seasonal_comparison.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f" 07_seasonal_comparison.png")


# ============================================================================
# CHART 8: 12-Hour Waits
# ============================================================================

def chart_08(n):
    if 'over12hrs_decision_to_admit' not in n.columns:
        return
    
    fig, ax = plt.subplots(figsize=(14, 7))
    ns = n.sort_values('period')
    
    ax.fill_between(ns['period'], ns['over12hrs_decision_to_admit'], alpha=0.3, color=RED)
    ax.plot(ns['period'], ns['over12hrs_decision_to_admit'], color=RED, lw=2.5,
            label='>12 Hour Waits (Decision to Admit)')
    
    if 'over4hrs_decision_to_admit' in ns.columns:
        ax.plot(ns['period'], ns['over4hrs_decision_to_admit'], color=ORANGE,
                lw=2, ls='--', label='>4 Hour Waits (Decision to Admit)')
    
    ax.set_title('NHS A&E: Patients With Extended Waits After Decision to Admit', pad=15)
    ax.set_xlabel('Month')
    ax.set_ylabel('Number of Patients')
    ax.legend(fontsize=12)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    plt.xticks(rotation=45)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f'{x:,.0f}'))
    
    plt.tight_layout()
    plt.savefig(f'{OUTPUT}08_long_waits_trend.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f" 08_long_waits_trend.png")


# ============================================================================
# CHART 9: Dashboard Summary
# ============================================================================

def chart_09(n, ts):
    fig = plt.figure(figsize=(20, 14))
    fig.suptitle('NHS A&E Performance Dashboard', fontsize=22, fontweight='bold', y=0.98)
    
    gs = fig.add_gridspec(3, 3, hspace=0.35, wspace=0.3)
    ns = n.sort_values('period')
    
    # ── KPI Cards ──
    ax0 = fig.add_subplot(gs[0, :])
    ax0.axis('off')
    
    avg_perf = n['pct_within_4hrs_all'].mean() if 'pct_within_4hrs_all' in n.columns else 0
    total_attend = n['total_attendances'].sum()
    total_breach = n['total_breaches_over4hrs'].sum()
    months = len(n)
    
    kpis = [
        (f'{avg_perf:.1f}%', 'Avg %\nWithin 4hrs', RED if avg_perf < 78 else ORANGE if avg_perf < 95 else GREEN),
        (f'{total_attend/1e6:.1f}M', 'Total\nAttendances', BLUE),
        (f'{total_breach/1e6:.1f}M', 'Total 4hr\nBreaches', RED),
        (f'{months}', 'Months\nAnalyzed', DARK_BLUE),
    ]
    
    for i, (val, label, color) in enumerate(kpis):
        x = 0.125 + i * 0.25
        ax0.text(x, 0.7, val, transform=ax0.transAxes, fontsize=32,
                fontweight='bold', ha='center', va='center', color=color)
        ax0.text(x, 0.2, label, transform=ax0.transAxes, fontsize=13,
                ha='center', va='center', color=GREY)
    
    # ── Performance Trend ──
    ax1 = fig.add_subplot(gs[1, :2])
    if 'pct_within_4hrs_all' in ns.columns:
        ax1.plot(ns['period'], ns['pct_within_4hrs_all'], color=BLUE, lw=2, marker='o', ms=4)
        ax1.axhline(95, color=GREEN, ls='--', lw=1, alpha=0.5)
        ax1.axhline(78, color=ORANGE, ls='--', lw=1, alpha=0.5)
        ax1.fill_between(ns['period'], ns['pct_within_4hrs_all'], alpha=0.1, color=BLUE)
    ax1.set_title('Performance Trend', fontweight='bold')
    ax1.set_ylabel('% Within 4hrs')
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%b\n%y'))
    ax1.set_ylim(50, 100)
    
    # ── Seasonal Boxplot ──
    ax2 = fig.add_subplot(gs[1, 2])
    if 'season' in n.columns and 'pct_within_4hrs_all' in n.columns:
        sorder = ['Winter', 'Spring', 'Summer', 'Autumn']
        sdata = [n[n['season'] == s]['pct_within_4hrs_all'].dropna().values for s in sorder]
        bp = ax2.boxplot(sdata, labels=sorder, patch_artist=True,
                        medianprops=dict(color='black', lw=2))
        scolors = ['#4A90D9', '#7BC67E', '#F5A623', '#D0021B']
        for patch, c in zip(bp['boxes'], scolors):
            patch.set_facecolor(c)
            patch.set_alpha(0.6)
    ax2.set_title('Seasonal Performance', fontweight='bold')
    ax2.set_ylabel('% Within 4hrs')
    
    # ── Attendance Bars ──
    ax3 = fig.add_subplot(gs[2, :2])
    bar_colors = [RED if row.get('pct_within_4hrs_all', 100) < 78 else
                  ORANGE if row.get('pct_within_4hrs_all', 100) < 95 else
                  GREEN for _, row in ns.iterrows()]
    ax3.bar(range(len(ns)), ns['total_attendances'] / 1e6, color=bar_colors,
            alpha=0.7, edgecolor='white')
    ax3.set_title('Monthly Attendances (Colored by Performance)', fontweight='bold')
    ax3.set_ylabel('Millions')
    lbls = ns['period'].dt.strftime('%b %y').tolist()
    ax3.set_xticks(range(len(lbls)))
    ax3.set_xticklabels(lbls, rotation=45, fontsize=8)
    
    # ── Trust Distribution ──
    ax4 = fig.add_subplot(gs[2, 2])
    if ts is not None and 'avg_pct_within_4hrs' in ts.columns:
        p = ts['avg_pct_within_4hrs'].dropna()
        ax4.hist(p, bins=20, color=LIGHT_BLUE, edgecolor='white', alpha=0.8)
        ax4.axvline(95, color=GREEN, ls='--', lw=1.5)
        ax4.axvline(78, color=ORANGE, ls='--', lw=1.5)
        ax4.axvline(p.median(), color=DARK_BLUE, ls='-', lw=2)
    ax4.set_title('Trust Performance Distribution', fontweight='bold')
    ax4.set_xlabel('Avg % Within 4hrs')
    ax4.set_ylabel('# Trusts')
    
    fig.text(0.5, 0.01,
             'Data Source: NHS England A&E Attendances & Emergency Admissions | Analysis by Ibinabo Adiela',
             ha='center', fontsize=10, color=GREY, style='italic')
    
    plt.savefig(f'{OUTPUT}09_dashboard_summary.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ 09_dashboard_summary.png")


# ============================================================================
# RUN ALL
# ============================================================================

if __name__ == "__main__":
    print("=" * 80)
    print("  NHS A&E PERFORMANCE ANALYSIS — VISUALIZATIONS")
    print("  Project by Ibinabo Adiela")
    print("=" * 80)
    
    d = load_data()
    
    if not d:
        print("\n No data found. Run previous scripts first!")
        exit()
    
    n = d.get('national')
    t = d.get('trust')
    ts = d.get('trust_summary')
    
    print(f"\n Generating charts...\n")
    
    if n is not None:
        if 'pct_within_4hrs_all' in n.columns:
            chart_01(n)
        chart_02(n)
        if 'pct_within_4hrs_all' in n.columns:
            chart_03(n)
        chart_07(n)
        chart_08(n)
    
    if ts is not None:
        chart_04(ts)
        chart_05(ts)
        chart_06(ts)
    
    if n is not None:
        chart_09(n, ts)
    
    print(f"\n{'=' * 80}")
    print(f" ALL CHARTS SAVED TO: {OUTPUT}")
    print(f"{'=' * 80}")
    print(f"""
 WHAT TO DO NEXT:
────────────────────
1. Check all 9 charts in '{OUTPUT}'
2. Use chart_09 (dashboard) as your GitHub README hero image
3. Pick the best 4-5 for your Tableau/Power BI dashboard
4. Update your README.md with actual findings
5. Push to GitHub!

 For TABLEAU/POWER BI, recreate these interactively:
   - Chart 1 → Line chart with date slicer
   - Chart 3 → Calendar heatmap
   - Chart 5 → Bar chart with trust filter
   - Chart 6 → Scatter with tooltip
   - Add KPI cards for headline numbers
""")
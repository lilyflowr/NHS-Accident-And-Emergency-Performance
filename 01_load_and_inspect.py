"""
===============================================================================
PROJECT 1: NHS A&E Performance & Patient Wait Time Analysis
STEP 1: LOAD DATA & INSPECT
===============================================================================
Author: Ibinabo Adiela
Date: 2026

PURPOSE:
- Load all 24 months of NHS A&E "AE-by-provider" XLS files from the data/ folder
- Inspect sheet names, shape, data types, null values, and duplicates
- Combine all months into one clean DataFrame


IMPORTANT:
- These are .xls files
- Each file has MULTIPLE SHEETS (e.g., 'Provider Level Data', etc.)
- Headers don't start at row 1 — there are metadata rows at the top
- The script auto-detects sheet names and header positions
===============================================================================
"""

import pandas as pd
import numpy as np
import os
import glob
import re
import warnings
warnings.filterwarnings('ignore')


DATA_FOLDER = 'data/'
OUTPUT_FOLDER = 'data/processed/'


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def extract_month_year(filename):
    """
    Extract the month and year from the NHS filename.
    Examples:
        'April-2024-AE-by-provider-24y7F-revised.xls' → ('April', 2024)
        'January-2026-AE-by-provider-mj588-1.xls'     → ('January', 2026)
    """
    basename = os.path.basename(filename)
    match = re.match(r'(\w+)-(\d{4})', basename)
    if match:
        return match.group(1), int(match.group(2))
    return None, None


def find_header_row(df_raw, search_terms=None):
    """
    Find the row that contains the actual column headers in an NHS Excel sheet.
    NHS files have metadata/title rows at the top before the real data.
    
    We look for rows containing terms like 'Org Code', 'Type 1', 'Attendances'.
    """
    if search_terms is None:
        search_terms = ['Org Code', 'Code', 'Type 1', 'Attendances', 
                        'Total Attendances', 'Provider']
    
    for idx in range(min(20, len(df_raw))):
        row_values = [str(v).strip() for v in df_raw.iloc[idx].values if pd.notna(v)]
        row_text = ' '.join(row_values)
        
        matches = sum(1 for term in search_terms if term.lower() in row_text.lower())
        if matches >= 2:
            return idx
    
    return 0


def find_data_sheet(xls_file):
    """
    Find the correct sheet name in the Excel workbook.
    
    NHS A&E files typically have sheets like:
    - 'Provider Level Data'
    - 'AE-by-provider'  
    - 'Attendances & Admissions'
    - Or just the first/second sheet
    
    We look for sheets that contain trust/provider-level A&E data.
    """
    sheet_names = xls_file.sheet_names
    
    priority_patterns = [
        'provider level',
        'provider',
        'attendances',
        'ae data',
        'monthly',
    ]
    
    for pattern in priority_patterns:
        for sheet in sheet_names:
            if pattern in sheet.lower():
                return sheet
    
    skip_patterns = ['note', 'metadata', 'info', 'contents', 'lookup', 'reference']
    for sheet in sheet_names:
        if not any(skip in sheet.lower() for skip in skip_patterns):
            return sheet
    
    return sheet_names[0]


# ============================================================================
# MAIN LOADING FUNCTION
# ============================================================================

def load_all_monthly_files(folder_path=DATA_FOLDER):
    """
    Load all 24 NHS A&E XLS files, find the right sheet and header row,
    and combine into one DataFrame.
    """
    
    xls_files = sorted(glob.glob(os.path.join(folder_path, '*.xls')))
    
    xlsx_files = sorted(glob.glob(os.path.join(folder_path, '*.xlsx')))
    all_files = xls_files + xlsx_files
    
    if not all_files:
        print(f" No Excel files found in '{folder_path}'")
        print(f"   Make sure your 24 XLS files are in the '{folder_path}' folder.")
        return None
    
    print(f" Found {len(all_files)} Excel files in '{folder_path}'")
    print("=" * 80)
    
    all_dfs = []
    file_details = []
    
    for filepath in all_files:
        filename = os.path.basename(filepath)
        month_name, year = extract_month_year(filename)
        
        try:
            xls = pd.ExcelFile(filepath)
            sheets = xls.sheet_names
            
            data_sheet = find_data_sheet(xls)
            
            df_raw = pd.read_excel(filepath, sheet_name=data_sheet, header=None, 
                                    nrows=20)
            
            header_row = find_header_row(df_raw)
            
            df = pd.read_excel(filepath, sheet_name=data_sheet, header=header_row)
            
            df = df.dropna(how='all')
            
            df['source_file'] = filename
            df['file_month'] = month_name
            df['file_year'] = year
            
            all_dfs.append(df)
            
            detail = {
                'filename': filename,
                'month': month_name,
                'year': year,
                'sheet_used': data_sheet,
                'all_sheets': sheets,
                'header_row': header_row,
                'rows': len(df),
                'cols': len(df.columns)
            }
            file_details.append(detail)
            
            print(f"   {month_name} {year}: {len(df)} rows, {len(df.columns)} cols "
                  f"| Sheet: '{data_sheet}' | Header row: {header_row}")
            
        except Exception as e:
            print(f"   {filename}: ERROR — {str(e)}")
            file_details.append({
                'filename': filename, 'month': month_name, 'year': year,
                'error': str(e)
            })
    
    print("=" * 80)
    
    if not all_dfs:
        print(" No data could be loaded from any file!")
        return None
    
    print(f"\n SHEET NAMES IN FIRST FILE ({file_details[0]['filename']}):")
    for i, sheet in enumerate(file_details[0]['all_sheets']):
        marker = " ← USED" if sheet == file_details[0]['sheet_used'] else ""
        print(f"   {i+1}. {sheet}{marker}")
    
    print(f"\n CHECKING COLUMN CONSISTENCY ACROSS FILES...")
    col_sets = [set(df.columns) for df in all_dfs]
    common_cols = set.intersection(*col_sets)
    all_cols = set.union(*col_sets)
    
    if len(common_cols) == len(all_cols):
        print(f"    All {len(all_dfs)} files have identical columns ({len(common_cols)} cols)")
    else:
        print(f"     Column mismatch detected!")
        print(f"      Common columns across all files: {len(common_cols)}")
        print(f"      Total unique columns across all files: {len(all_cols)}")
        diff_cols = all_cols - common_cols
        if diff_cols:
            print(f"      Columns NOT in every file: {diff_cols}")
    
    print(f"\n Combining all {len(all_dfs)} files...")
    df_combined = pd.concat(all_dfs, ignore_index=True)
    
    print(f"    Combined dataset: {df_combined.shape[0]:,} rows × {df_combined.shape[1]} columns")
    
    return df_combined, file_details


# ============================================================================
# DETAILED INSPECTION
# ============================================================================

def inspect_dataframe(df, name="NHS A&E Combined Data"):
    """
    Comprehensive inspection of the loaded DataFrame.
    """
    
    print("\n" + "=" * 80)
    print(f" DETAILED INSPECTION: {name}")
    print("=" * 80)
    
    # ── 1. SHAPE
    print(f"\n SHAPE")
    print(f"   Rows:    {df.shape[0]:,}")
    print(f"   Columns: {df.shape[1]}")
    
    # ── 2. COLUMN NAMES
    print(f"\n ALL COLUMN NAMES ({len(df.columns)} total):")
    print(f"   {'#':<5} {'Column Name':<65} {'Dtype':<15} {'Non-Null':>10}")
    print(f"   {'─' * 95}")
    for i, col in enumerate(df.columns, 1):
        dtype = str(df[col].dtype)
        non_null = df[col].notna().sum()
        print(f"   {i:<5} {str(col):<65} {dtype:<15} {non_null:>10,}")
    
    # ── 3. FIRST 3 ROWS
    print(f"\n FIRST 3 ROWS (preview):")
    # Print transposed for readability
    for idx in range(min(3, len(df))):
        print(f"\n   ── Row {idx} ──")
        for col in df.columns[:15]:
            val = df.iloc[idx][col]
            print(f"      {str(col)[:50]:<50} = {val}")
        if len(df.columns) > 15:
            print(f"      ... and {len(df.columns) - 15} more columns")
    
    # ── 4. DATA TYPES SUMMARY ──
    print(f"\n DATA TYPE SUMMARY:")
    dtype_counts = df.dtypes.value_counts()
    for dtype, count in dtype_counts.items():
        cols = df.select_dtypes(include=[dtype]).columns.tolist()
        print(f"   {str(dtype):<20} {count} columns")
        for c in cols[:5]:
            print(f"      → {c}")
        if len(cols) > 5:
            print(f"      → ... and {len(cols)-5} more")
    
    # ── 5. MISSING VALUES ──
    print(f"\n  MISSING VALUES ANALYSIS:")
    null_counts = df.isnull().sum()
    null_pcts = (df.isnull().sum() / len(df) * 100).round(2)
    
    null_df = pd.DataFrame({
        'Null Count': null_counts,
        'Null %': null_pcts,
        'Non-Null': df.notna().sum(),
    }).sort_values('Null %', ascending=False)
    
    has_nulls = null_df[null_df['Null Count'] > 0]
    no_nulls = null_df[null_df['Null Count'] == 0]
    
    if len(has_nulls) > 0:
        print(f"     {len(has_nulls)} columns have missing values:")
        for col, row in has_nulls.iterrows():
            bar = '█' * int(row['Null %'] / 5) + '░' * (20 - int(row['Null %'] / 5))
            print(f"      {str(col)[:45]:<45} {row['Null Count']:>8,.0f} nulls "
                  f"({row['Null %']:>5.1f}%) {bar}")
    
    print(f"    {len(no_nulls)} columns have NO missing values")
    print(f"    Total missing cells: {df.isnull().sum().sum():,} / "
          f"{df.shape[0] * df.shape[1]:,} "
          f"({df.isnull().sum().sum() / (df.shape[0] * df.shape[1]) * 100:.2f}%)")
    
    # ── 6. DUPLICATES ──
    print(f"\n DUPLICATE ROWS:")
    dup_count = df.duplicated().sum()
    print(f"   Exact duplicate rows: {dup_count:,} ({dup_count/len(df)*100:.2f}%)")
    
    # Check for duplicate trust-month combinations
    id_cols = [col for col in df.columns if any(term in str(col).lower() 
               for term in ['org code', 'code'])]
    if id_cols and 'file_month' in df.columns:
        dup_key = df.duplicated(subset=[id_cols[0], 'file_month', 'file_year'])
        print(f"   Duplicate trust-month combos: {dup_key.sum():,}")
    
    # ── 7. NUMERIC SUMMARY ──
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        print(f"\n NUMERIC COLUMNS QUICK STATS ({len(numeric_cols)} columns):")
        # Show just the key ones
        key_numeric = [col for col in numeric_cols if any(term in str(col).lower() 
                       for term in ['attendance', 'breach', 'admission', 'percentage', 
                                   'emergency', '>4', '>12', 'total'])]
        if key_numeric:
            stats = df[key_numeric].describe().round(1)
            print(stats.to_string())
        else:
            print(df[numeric_cols[:10]].describe().round(1).to_string())
    
    # ── 8. FILE/MONTH COVERAGE ──
    if 'file_month' in df.columns and 'file_year' in df.columns:
        print(f"\n MONTHLY FILE COVERAGE:")
        coverage = df.groupby(['file_year', 'file_month']).size().reset_index(name='rows')
        for _, row in coverage.iterrows():
            print(f"   {row['file_month']} {row['file_year']}: {row['rows']:,} rows")
        print(f"   Total months: {len(coverage)}")
    
    # ── 9. MEMORY USAGE ──
    mem_mb = df.memory_usage(deep=True).sum() / 1024 / 1024
    print(f"\n Memory: {mem_mb:.2f} MB")
    
    print("\n" + "=" * 80)
    print("INSPECTION COMPLETE")
    print("=" * 80)
    
    return null_df


# ============================================================================
# RUN
# ============================================================================

if __name__ == "__main__":
    
    print("=" * 80)
    print("  NHS A&E PERFORMANCE ANALYSIS — DATA LOADING & INSPECTION")
    print("  Project by Ibinabo Adiela")
    print("=" * 80)
    
    # Load all files
    result = load_all_monthly_files(DATA_FOLDER)
    
    if result is not None:
        df, file_details = result
        
        # Detailed inspection
        null_summary = inspect_dataframe(df)
        
        # Save combined raw data
        os.makedirs(OUTPUT_FOLDER, exist_ok=True)
        output_path = os.path.join(OUTPUT_FOLDER, '01_combined_raw.csv')
        df.to_csv(output_path, index=False)
        print(f"\n Saved combined raw dataset to '{output_path}'")
        print(f"   ({df.shape[0]:,} rows × {df.shape[1]} columns)")
        
        # Save file loading report
        report_df = pd.DataFrame(file_details)
        report_path = os.path.join(OUTPUT_FOLDER, '01_loading_report.csv')
        report_df.to_csv(report_path, index=False)
        print(f" Saved loading report to '{report_path}'")
        
        print(f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║  WHAT TO DO NOW:                                                       ║
║                                                                            ║
║  1. READ the column names printed above carefully                          ║
║  2. Note down which columns contain:                                       ║
║     • Trust/Org identifiers (Code, Name)                                   ║
║     • Type 1 Attendances & Breaches                                        ║
║     • Total Attendances & Breaches                                         ║
║     • Percentage within 4 hours                                            ║
║     • Emergency Admissions                                                 ║
║     • >4hr and >12hr decision-to-admit waits                               ║
║                                                                            ║
║  3. If the columns look correct, run: python 02_clean_data.py              ║
║                                                                            ║
║  4. If the columns look wrong (e.g., all 'Unnamed'), the header row        ║
║     detection may need adjustment — check the print output above.          ║
║                                                                            ║
╚══════════════════════════════════════════════════════════════════════════════╝
        """)
    
    else:
        print(f"""
 NO DATA LOADED!

Make sure your 24 XLS files are in the '{DATA_FOLDER}' folder.
Your files should be named like:
  - April-2024-AE-by-provider-24y7F-revised.xls
  - May-2024-AE-by-provider-uPWkU-1.xls
  - etc.
        """)

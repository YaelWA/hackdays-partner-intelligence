"""
Import All Salesforce Feedback Reports
Combines multiple report exports into a unified dataset
"""

import os
import csv
import json
from datetime import datetime
from pathlib import Path


def load_csv(filepath):
    records = []
    encodings = ['utf-8-sig', 'utf-8', 'latin-1', 'cp1252']
    for encoding in encodings:
        try:
            with open(filepath, 'r', encoding=encoding) as f:
                reader = csv.DictReader(f)
                for row in reader:
                    records.append(dict(row))
            print(f"   Loaded with encoding: {encoding}")
            return records
        except UnicodeDecodeError:
            continue
    print(f"   Failed to load {filepath}")
    return records


def normalize_feedback(records):
    normalized = []
    for record in records:
        feedback = (record.get('Feedback') or record.get('feedback') or 
                   record.get('Product Feedback') or '').strip()
        if not feedback: continue
        
        normalized.append({
            'feedback': feedback,
            'account_name': (record.get('Account: Account Name') or 
                           record.get('Account Name') or 
                           record.get('Account') or '').strip(),
            'product_area_primary': (record.get('Primary Product Family') or 
                                    record.get('Product Area') or '').strip(),
            'product_area_secondary': (record.get('Secondary Product Family') or '').strip(),
            'product_area_tertiary': (record.get('Tertiary Product Family') or '').strip(),
            'feedback_category': (record.get('Feedback Category') or '').strip(),
            'region': (record.get('Account: Region') or 
                      record.get('Region') or '').strip(),
            'revenue': (record.get('Account: Total Annual Revenue (USD)') or 
                       record.get('Opportunity: Total Revenue') or 
                       record.get('Total Revenue') or '').strip(),
            'opportunity_stage': (record.get('Opportunity Stage at Creation') or 
                                 record.get('Stage') or '').strip(),
            'created_date': (record.get('Product Feedback: Created Date') or 
                           record.get('Created Date') or '').strip(),
            'created_by': (record.get('Product Feedback: Created By Alias') or 
                          record.get('Created By') or '').strip(),
        })
    return normalized


def main():
    print("=" * 60)
    print("Salesforce Feedback Report Importer")
    print("=" * 60)
    
    downloads_dir = Path.home() / 'Downloads'
    report_files = list(downloads_dir.glob('report*.csv'))
    
    if not report_files:
        print("\nNo report files found in Downloads.")
        print("Please export your Salesforce reports to CSV and save them to Downloads.")
        print("Files should be named like: report1234567890.csv")
        return
    
    print(f"\nFound {len(report_files)} report files")
    
    all_feedback = []
    for report_path in report_files:
        print(f"\nLoading: {report_path.name}")
        records = load_csv(report_path)
        if records:
            print(f"   Found {len(records)} rows")
            normalized = normalize_feedback(records)
            print(f"   Normalized {len(normalized)} feedback records")
            all_feedback.extend(normalized)
    
    # Deduplicate
    seen = set()
    unique = []
    for record in all_feedback:
        key = record['feedback'][:100] + record.get('account_name', '')
        if key not in seen:
            seen.add(key)
            unique.append(record)
    
    print(f"\n" + "=" * 60)
    print(f"Total records: {len(all_feedback)}")
    print(f"Unique records: {len(unique)}")
    
    # Product area breakdown
    areas = {}
    for record in unique:
        area = record.get('product_area_primary', 'Unknown') or 'Unknown'
        areas[area] = areas.get(area, 0) + 1
    print(f"\nBy Product Area:")
    for area, count in sorted(areas.items(), key=lambda x: -x[1])[:10]:
        print(f"   {area}: {count}")
    
    # Save
    output_dir = Path(__file__).parent.parent / 'data'
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_data = {
        'import_time': datetime.now().isoformat(),
        'source_files': [str(p) for p in report_files],
        'total_records': len(all_feedback),
        'unique_records': len(unique),
        'by_product_area': areas,
        'feedback': unique
    }
    
    with open(output_dir / 'all_feedback_latest.json', 'w') as f:
        json.dump(output_data, f, indent=2)
    with open(output_dir / f'all_feedback_{timestamp}.json', 'w') as f:
        json.dump(output_data, f, indent=2)
    
    print(f"\nSaved to: {output_dir / 'all_feedback_latest.json'}")
    print("\nNext step: Run 'python scripts/ai_analyzer.py' to score opportunities")


if __name__ == "__main__":
    main()

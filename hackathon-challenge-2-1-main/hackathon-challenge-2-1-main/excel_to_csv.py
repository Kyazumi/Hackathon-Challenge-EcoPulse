import pandas as pd
import argparse
import sys
import os
import json
from pathlib import Path
import re

class ExcelToCSVConverter:
    def __init__(self):
        self.converted_files = []
        self.errors = []
    
    def clean_filename(self, filename):
        """Clean filename by removing invalid characters"""
        # Remove or replace invalid characters for filenames
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        filename = re.sub(r'\s+', '_', filename)  # Replace spaces with underscores
        return filename.strip('._')
    
    def convert_excel_to_json(self, excel_file, output_dir=None, prefix=""):
        """
        Convert Excel file to JSON - specifically for hourly vehicle type volumes
        
        Args:
            excel_file (str): Path to Excel file
            output_dir (str): Output directory (optional)
            prefix (str): Prefix for output filenames
        
        Returns:
            list: List of created JSON files
        """
        excel_path = Path(excel_file)
        
        if not excel_path.exists():
            error_msg = f"Error: File '{excel_file}' not found!"
            print(error_msg)
            self.errors.append(error_msg)
            return []
        
        # Set output directory
        if output_dir:
            output_path = Path(output_dir)
        else:
            output_path = excel_path.parent / f"{excel_path.stem}_json"
        
        output_path.mkdir(exist_ok=True)
        
        try:
            print(f"Reading Excel file: {excel_file}")
            created_files = []
            
            # 1. Read Site sheet
            print("Extracting Site information...")
            site_df = pd.read_excel(excel_file, sheet_name='Site')
            site_data = site_df.to_dict('records')
            print(f"   Site records: {len(site_data)}")
            
            # 2. Read and filter Hourly Vehicle Type Volumes sheet
            print("Filtering Hourly Vehicle Type Volumes for: Monday to Sunday, Both Directions")
            df = pd.read_excel(excel_file, sheet_name='Hourly Vehicle Type Volumes')
            print(f"Original data: {len(df)} rows, {len(df.columns)} columns")
            
            # Filter for Monday to Sunday, Both Directions
            filtered_df = df[
                (df['Statistic Type'] == 'Monday to Sunday') & 
                (df['Direction'] == 'Both Directions')
            ].copy()
            
            print(f"Filtered data: {len(filtered_df)} rows")
            
            # Combine both datasets into one JSON file
            combined_data = {
                "site_information": site_data,
                "traffic_data": {}
            }
            
            if not filtered_df.empty:
                # Find the row with TOTAL in the Hour column
                total_row = filtered_df[filtered_df['Hour'] == 'TOTAL']
                
                if not total_row.empty:
                    # Convert the TOTAL row to dictionary
                    total_data = total_row.to_dict('records')[0]  # Get first (and only) record
                    combined_data["traffic_data"] = total_data
                    print(f"✅ Found TOTAL row with data: {total_data}")
                else:
                    print("❌ No TOTAL row found in the filtered data!")
                    combined_data["traffic_data"] = {"error": "No TOTAL row found"}
            else:
                print("❌ No vehicle volumes data found matching the criteria!")
                combined_data["traffic_data"] = {"error": "No data found matching criteria"}
            
            # Save JSON to current working directory
            base_name = excel_path.stem
            # Extract only the numbers before the first dot
            if '.' in base_name:
                json_name = base_name.split('.')[0]
            else:
                json_name = base_name
            
            # Save to current working directory
            json_filename = f"{json_name}.json"
            json_path = Path(json_filename)
            
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(combined_data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ JSON saved to: {json_path.absolute()}")
            return [str(json_path)]
                
        except Exception as e:
            error_msg = f"Error reading Excel file: {str(e)}"
            print(error_msg)
            self.errors.append(error_msg)
            return []
    
    def _convert_sheets_separately(self, all_sheets, output_path, prefix):
        """Convert each sheet to a separate CSV file"""
        created_files = []
        
        for sheet_name, df in all_sheets.items():
            if df.empty:
                print(f"⚠️  Skipping empty sheet: '{sheet_name}'")
                continue
            
            # Create clean filename
            clean_sheet_name = self.clean_filename(sheet_name)
            csv_filename = f"{prefix}{clean_sheet_name}.csv"
            csv_path = output_path / csv_filename
            
            try:
                # Save to CSV
                df.to_csv(csv_path, index=False, encoding='utf-8')
                print(f"✅ '{sheet_name}' → {csv_path} ({len(df)} rows, {len(df.columns)} cols)")
                created_files.append(str(csv_path))
                self.converted_files.append(str(csv_path))
                
            except Exception as e:
                error_msg = f"Error saving sheet '{sheet_name}': {str(e)}"
                print(f"❌ {error_msg}")
                self.errors.append(error_msg)
        
        return created_files
    
    def _merge_sheets_to_csv(self, all_sheets, output_path, base_name, prefix):
        """Merge all sheets into one CSV file"""
        merged_data = []
        
        for sheet_name, df in all_sheets.items():
            if df.empty:
                print(f"⚠️  Skipping empty sheet: '{sheet_name}'")
                continue
            
            # Add source sheet column
            df_copy = df.copy()
            df_copy.insert(0, 'source_sheet', sheet_name)
            merged_data.append(df_copy)
            print(f"✅ Added '{sheet_name}' ({len(df)} rows)")
        
        if not merged_data:
            print("❌ No data to merge!")
            return []
        
        try:
            # Merge all dataframes
            final_df = pd.concat(merged_data, ignore_index=True, sort=False)
            
            # Save merged CSV
            csv_filename = f"{prefix}{base_name}_merged.csv"
            csv_path = output_path / csv_filename
            
            final_df.to_csv(csv_path, index=False, encoding='utf-8')
            
            print(f"🎉 Merged {len(all_sheets)} sheets → {csv_path}")
            print(f"   Total rows: {len(final_df)}, Total columns: {len(final_df.columns)}")
            
            self.converted_files.append(str(csv_path))
            return [str(csv_path)]
            
        except Exception as e:
            error_msg = f"Error merging sheets: {str(e)}"
            print(f"❌ {error_msg}")
            self.errors.append(error_msg)
            return []
    
    def get_excel_info(self, excel_file):
        """Get information about the Excel file"""
        try:
            all_sheets = pd.read_excel(excel_file, sheet_name=None)
            
            print(f"\n📊 Excel File Analysis: {Path(excel_file).name}")
            print("=" * 60)
            
            total_rows = 0
            total_cols = 0
            
            for sheet_name, df in all_sheets.items():
                rows = len(df)
                cols = len(df.columns)
                total_rows += rows
                total_cols = max(total_cols, cols)
                
                print(f"📄 Sheet: '{sheet_name}'")
                print(f"   Rows: {rows:,}")
                print(f"   Columns: {cols}")
                print(f"   Empty: {'Yes' if df.empty else 'No'}")
                print(f"   Sample columns: {', '.join(df.columns[:3].tolist())}" + 
                      ("..." if len(df.columns) > 3 else ""))
                print()
            
            print(f"📈 Summary:")
            print(f"   Total sheets: {len(all_sheets)}")
            print(f"   Total rows: {total_rows:,}")
            print(f"   Max columns: {total_cols}")
            
        except Exception as e:
            print(f"❌ Error reading file: {str(e)}")
    
    def batch_convert(self, folder_path, **kwargs):
        """Convert all Excel files in a folder"""
        folder = Path(folder_path)
        
        if not folder.exists():
            print(f"❌ Folder not found: {folder_path}")
            return
        
        # Find Excel files
        excel_files = []
        for pattern in ['*.xlsx', '*.xls', '*.xlsm']:
            excel_files.extend(folder.glob(pattern))
        
        if not excel_files:
            print(f"❌ No Excel files found in {folder_path}")
            return
        
        print(f"🔍 Found {len(excel_files)} Excel files to convert")
        print("=" * 50)
        
        for excel_file in excel_files:
            print(f"\n📁 Processing: {excel_file.name}")
            print("-" * 40)
            
            # Create output directory for this file
            if kwargs.get('output_dir'):
                output_dir = Path(kwargs['output_dir']) / excel_file.stem
            else:
                output_dir = excel_file.parent / f"{excel_file.stem}_csv"
            
            self.convert_excel_to_csv(
                str(excel_file), 
                str(output_dir),
                **kwargs
            )
        
        print(f"\n🎉 Batch conversion complete!")
        print(f"   Converted files: {len(self.converted_files)}")
        print(f"   Errors: {len(self.errors)}")

def main():
    parser = argparse.ArgumentParser(description='Convert Excel files to CSV')
    parser.add_argument('input', nargs='?', default='50330.2024.xlsx', 
                       help='Excel file or folder path (default: 50330.2024.xlsx)')
    parser.add_argument('--output-dir', '-o', help='Output directory')
    parser.add_argument('--merge', '-m', action='store_true', 
                       help='Merge all sheets into one CSV')
    parser.add_argument('--prefix', '-p', default='', 
                       help='Prefix for output filenames')
    parser.add_argument('--info', '-i', action='store_true',
                       help='Show Excel file information only')
    parser.add_argument('--batch', '-b', action='store_true',
                       help='Process all Excel files in folder')
    
    args = parser.parse_args()
    
    converter = ExcelToCSVConverter()
    
    # Check if input is a file or folder
    input_path = Path(args.input)
    
    if not input_path.exists():
        print(f"❌ Error: '{args.input}' not found!")
        sys.exit(1)
    
    try:
        if args.info:
            # Just show file info
            if input_path.is_file():
                converter.get_excel_info(args.input)
            else:
                print("❌ --info option requires a file, not a folder")
                sys.exit(1)
        
        elif args.batch or input_path.is_dir():
            # Batch convert folder
            converter.batch_convert(
                args.input,
                output_dir=args.output_dir,
                merge=args.merge,
                prefix=args.prefix
            )
        
        else:
            # Convert single file to JSON
            created_files = converter.convert_excel_to_json(
                args.input,
                args.output_dir,
                args.prefix
            )
            
            if created_files:
                print(f"\n🎉 Conversion successful!")
                print(f"Created {len(created_files)} JSON file(s)")
                for file in created_files:
                    print(f"  📄 {file}")
            else:
                print(f"\n🎉 JSON output completed!")
    
    except KeyboardInterrupt:
        print("\n⏹️  Conversion cancelled by user")
        sys.exit(0)
    
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        sys.exit(1)

# Example usage functions
def quick_convert(excel_file, output_folder=None):
    """Quick conversion function for use in other scripts"""
    converter = ExcelToCSVConverter()
    return converter.convert_excel_to_csv(excel_file, output_folder)

def quick_merge(excel_file, output_folder=None):
    """Quick merge function for use in other scripts"""
    converter = ExcelToCSVConverter()
    return converter.convert_excel_to_csv(excel_file, output_folder, merge=True)

if __name__ == "__main__":
    main()

# Usage examples:
"""
Command Line Usage:

1. Convert single Excel file:
   python excel_to_csv.py data.xlsx

2. Convert with custom output directory:
   python excel_to_csv.py data.xlsx --output-dir my_csvs

3. Merge all sheets into one CSV:
   python excel_to_csv.py data.xlsx --merge

4. Show file information:
   python excel_to_csv.py data.xlsx --info

5. Batch convert all Excel files in folder:
   python excel_to_csv.py /path/to/excel/files --batch

6. Convert with filename prefix:
   python excel_to_csv.py data.xlsx --prefix "processed_"

Python Script Usage:

from excel_to_csv import quick_convert, quick_merge

# Quick convert
csv_files = quick_convert('data.xlsx')

# Quick merge
merged_file = quick_merge('data.xlsx', 'output_folder')
"""
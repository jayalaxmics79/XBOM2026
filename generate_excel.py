import pandas as pd
import os

# Read the sample SBOM data
sbom_file = "sbom_sample.csv"
df = pd.read_csv(sbom_file)

# Create a simple Excel report
output_file = "sbom_report.xlsx"

# Create Excel writer
with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
    # Sheet 1: Original Data
    df.to_excel(writer, sheet_name='SBOM Data', index=False)
    
    # Sheet 2: Component Summary
    summary = pd.DataFrame({
        'Metric': ['Total Components', 'Components with Vulnerabilities', 'Components with Dependencies'],
        'Value': [
            len(df),
            len(df[df['vulnerabilities'] > 0]),
            len(df[df['dependency_count'] > 0])
        ]
    })
    summary.to_excel(writer, sheet_name='Summary', index=False)

print(f"\nExcel report generated: {os.path.abspath(output_file)}")

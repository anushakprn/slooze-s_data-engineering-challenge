import argparse
import pandas as pd
import os
from analysis.eda import EDA
from analysis.visualizations import DataVisualizer
from config.settings import DataPaths

def main():
    parser = argparse.ArgumentParser(description="B2B Marketplace Data Analysis")
    parser.add_argument("--data", type=str, required=True, help="Path to data file")
    parser.add_argument("--output", type=str, default="analysis_results", 
                       help="Output directory for reports and visualizations")
    
    args = parser.parse_args()
    
    # Ensure output directory exists
    os.makedirs(args.output, exist_ok=True)
    
    # Load and analyze data
    print("Loading data...")
    eda = EDA(args.data)
    
    print("\nGenerating report...")
    report_path = f"{args.output}/eda_report.json"
    eda.generate_report(report_path)
    
    print("\nCreating visualizations...")
    visualizer = DataVisualizer(eda.df)
    visualizer.create_all_visualizations(args.output)
    
    print("\n" + "="*60)
    print("ANALYSIS COMPLETE")
    print("="*60)
    print(f"Report saved to: {report_path}")
    print(f"Visualizations saved to: {args.output}/")
    print("="*60)
    
    # Display key insights
    summary = eda.summary_statistics()
    print(f"\nKey Insights:")
    print(f"- Total Products: {summary.get('total_products', 0)}")
    print(f"- Unique Companies: {summary.get('total_companies', 0)}")
    print(f"- Categories Covered: {len(summary.get('categories', []))}")
    print(f"- Geographic Locations: {summary.get('total_locations', 0)}")

if __name__ == "__main__":
    main()
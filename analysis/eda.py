import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import List, Dict, Optional, Any
import warnings
warnings.filterwarnings('ignore')

from config.settings import DataPaths

class EDA:
    """Exploratory Data Analysis for scraped B2B data"""
    
    def __init__(self, data_path: Optional[str] = None):
        if data_path:
            self.df = self.load_data(data_path)
        else:
            self.df = pd.DataFrame()
        
        # Set style
        plt.style.use('seaborn-v0_8-darkgrid')
        sns.set_palette("husl")
    
    def load_data(self, data_path: str) -> pd.DataFrame:
        """Load scraped data"""
        if data_path.endswith('.csv'):
            df = pd.read_csv(data_path)
        elif data_path.endswith('.json'):
            df = pd.read_json(data_path, orient='records')
        else:
            raise ValueError("Unsupported file format. Use CSV or JSON")
        
        # Convert scraped_at to datetime if exists
        if 'scraped_at' in df.columns:
            df['scraped_at'] = pd.to_datetime(df['scraped_at'])
        
        return df
    
    def summary_statistics(self) -> Dict[str, Any]:
        """Generate summary statistics"""
        if self.df is None:
            return {}
        
        summary = {
            'total_products': len(self.df),
            'total_companies': self.df['company'].nunique() if 'company' in self.df.columns else 0,
            'total_locations': self.df['location'].nunique() if 'location' in self.df.columns else 0,
            'platforms': self.df['platform'].unique().tolist() if 'platform' in self.df.columns else [],
            'categories': self.df['category'].unique().tolist() if 'category' in self.df.columns else [],
            'date_range': {
                'start': self.df['scraped_at'].min() if 'scraped_at' in self.df.columns else None,
                'end': self.df['scraped_at'].max() if 'scraped_at' in self.df.columns else None
            }
        }
        
        return summary
    
    def analyze_categories(self) -> List[Dict[Any, Any]]:
        """Analyze product categories"""
        if self.df is None or 'category' not in self.df.columns:
            return []
        
        category_stats = self.df['category'].value_counts().reset_index()
        category_stats.columns = ['category', 'count']
        category_stats['percentage'] = (category_stats['count'] / len(self.df)) * 100
        
        return category_stats.to_dict('records')
    
    def analyze_locations(self, top_n: int = 20) -> List[Dict[Any, Any]]:
        """Analyze supplier locations"""
        if self.df is None or 'location' not in self.df.columns:
            return []
        
        location_stats = self.df['location'].value_counts().head(top_n).reset_index()
        location_stats.columns = ['location', 'count']
        
        # Extract city and state if not already done
        location_stats['city'] = location_stats['location'].str.split(',').str[0]
        location_stats['state'] = location_stats['location'].str.split(',').str[1]
        
        return location_stats.to_dict('records')
    
    def analyze_companies(self, top_n: int = 15) -> List[Dict[Any, Any]]:
        """Analyze companies and their product offerings"""
        if self.df is None or 'company' not in self.df.columns:
            return []
        
        company_stats = self.df['company'].value_counts().head(top_n).reset_index()
        company_stats.columns = ['company', 'product_count']
        
        # Get company locations
        company_locations = self.df.groupby('company')['location'].agg(lambda x: x.mode()[0] if not x.mode().empty else 'Unknown')
        company_stats = company_stats.merge(company_locations.reset_index(), on='company')
        
        return company_stats.to_dict('records')
    
    def analyze_prices(self) -> Dict[str, Any]:
        """Analyze price distribution if available"""
        if self.df is None or 'price_numeric' not in self.df.columns:
            return {}
        
        price_df = self.df.dropna(subset=['price_numeric'])
        
        if len(price_df) == 0:
            return {}
        
        price_stats = {
            'count': len(price_df),
            'mean': price_df['price_numeric'].mean(),
            'median': price_df['price_numeric'].median(),
            'std': price_df['price_numeric'].std(),
            'min': price_df['price_numeric'].min(),
            'max': price_df['price_numeric'].max(),
            'q25': price_df['price_numeric'].quantile(0.25),
            'q75': price_df['price_numeric'].quantile(0.75)
        }
        
        # Price ranges
        bins = [0, 100, 500, 1000, 5000, 10000, float('inf')]
        labels = ['<100', '100-500', '500-1K', '1K-5K', '5K-10K', '>10K']
        price_df['price_range'] = pd.cut(price_df['price_numeric'], bins=bins, labels=labels, right=False)
        price_range_stats = price_df['price_range'].value_counts().to_dict()
        
        price_stats['range_distribution'] = price_range_stats
        
        return price_stats
    
    def keyword_analysis(self, top_n: int = 20) -> Dict[str, int]:
        """Extract and analyze keywords from product names"""
        if self.df is None or 'product_name' not in self.df.columns:
            return {}
        
        import re
        from collections import Counter
        
        # Extract keywords
        all_keywords = []
        for name in self.df['product_name'].dropna():
            words = re.findall(r'\b[a-zA-Z]{4,}\b', name.lower())
            all_keywords.extend(words)
        
        # Filter common stop words
        stop_words = {'mask', 'face', 'industrial', 'machine', 'machinery', 
                     'product', 'products', 'supplier', 'manufacturer'}
        filtered_keywords = [word for word in all_keywords if word not in stop_words]
        
        # Count frequencies
        keyword_counts = Counter(filtered_keywords)
        top_keywords = keyword_counts.most_common(top_n)
        
        return dict(top_keywords)
    
    def generate_report(self, output_path: Optional[str] = None):
        """Generate comprehensive EDA report"""
        if self.df is None:
            print("No data loaded. Please load data first.")
            return
        
        print("=" * 80)
        print("EXPLORATORY DATA ANALYSIS REPORT")
        print("=" * 80)
        
        # Summary Statistics
        print("\nSUMMARY STATISTICS")
        print("-" * 40)
        summary = self.summary_statistics()
        for key, value in summary.items():
            if isinstance(value, dict):
                print(f"{key}:")
                for k, v in value.items():
                    print(f"  {k}: {v}")
            else:
                print(f"{key}: {value}")
        
        # Category Analysis
        print("\nCATEGORY DISTRIBUTION")
        print("-" * 40)
        categories = self.analyze_categories()
        for cat in categories:
            print(f"{cat['category']}: {cat['count']} products ({cat['percentage']:.1f}%)")
        
        # Location Analysis
        print("\nTOP SUPPLIER LOCATIONS")
        print("-" * 40)
        locations = self.analyze_locations(10)
        for loc in locations:
            print(f"{loc['location']}: {loc['count']} products")
        
        # Company Analysis
        print("\nTOP COMPANIES BY PRODUCT COUNT")
        print("-" * 40)
        companies = self.analyze_companies(10)
        for comp in companies:
            print(f"{comp['company']}: {comp['product_count']} products")
        
        # Price Analysis
        print("\nPRICE ANALYSIS")
        print("-" * 40)
        prices = self.analyze_prices()
        if prices:
            for key, value in prices.items():
                if key != 'range_distribution':
                    print(f"{key}: {value:,.2f}")
            print("\nPrice Range Distribution:")
            for range_name, count in prices.get('range_distribution', {}).items():
                print(f"  {range_name}: {count} products")
        
        # Keyword Analysis
        print("\nTOP KEYWORDS IN PRODUCT NAMES")
        print("-" * 40)
        keywords = self.keyword_analysis(15)
        for keyword, count in keywords.items():
            print(f"{keyword}: {count}")
        
        print("\n" + "=" * 80)
        print("EDA REPORT COMPLETE")
        print("=" * 80)
        
        # Save report to file
        if output_path:
            with open(output_path, 'w') as f:
                f.write("EXPLORATORY DATA ANALYSIS REPORT\n")
                f.write("=" * 80 + "\n")
                # Write all analysis to file
                import json
                report_data = {
                    'summary': summary,
                    'categories': categories,
                    'locations': locations,
                    'companies': companies,
                    'prices': prices,
                    'keywords': keywords
                }
                json.dump(report_data, f, indent=2, default=str)
            print(f"\nReport saved to: {output_path}")
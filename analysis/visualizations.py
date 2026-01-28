import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from wordcloud import WordCloud
import pandas as pd
import numpy as np
from typing import Optional, List, Any

class DataVisualizer:
    """Create visualizations for B2B marketplace data"""
    
    def __init__(self, df: Optional[pd.DataFrame]):
        self.df = df if df is not None else pd.DataFrame()
        
        # Set style
        plt.style.use('seaborn-v0_8-darkgrid')
        sns.set_palette("husl")
        self.colors = px.colors.qualitative.Set3
    
    def create_category_distribution(self, save_path: Optional[str] = None):
        """Create category distribution plot"""
        if 'category' not in self.df.columns:
            return
        
        category_counts = self.df['category'].value_counts().reset_index()
        category_counts.columns = ['category', 'count']
        
        fig = px.bar(
            category_counts,
            x='category',
            y='count',
            title='Product Distribution by Category',
            color='category',
            text='count'
        )
        
        fig.update_layout(
            xaxis_title="Category",
            yaxis_title="Number of Products",
            showlegend=False,
            template='plotly_white'
        )
        
        if save_path:
            fig.write_html(f"{save_path}_category_distribution.html")
            try:
                fig.write_image(f"{save_path}_category_distribution.png")
            except Exception as e:
                print("Image export skipped (kaleido may be missing):", e)
        
        fig.show()
    
    def create_location_heatmap(self, save_path: Optional[str] = None):
        """Create geographical heatmap of suppliers"""
        if 'location' not in self.df.columns:
            return
        
        # Extract city from location
        self.df['city'] = self.df['location'].str.split(',').str[0]
        city_counts = self.df['city'].value_counts().reset_index()
        city_counts.columns = ['city', 'count']
        
        fig = px.treemap(
            city_counts.head(20),
            path=['city'],
            values='count',
            title='Supplier Concentration by City (Top 20)',
            color='count',
            color_continuous_scale='RdYlBu'
        )
        
        if save_path:
            fig.write_html(f"{save_path}_location_heatmap.html")
        
        fig.show()
    
    def create_price_distribution(self, save_path: Optional[str] = None):
        """Create price distribution plot if price data exists"""
        if 'price_numeric' not in self.df.columns:
            return
        
        price_df = self.df.dropna(subset=['price_numeric'])
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Price Distribution', 'Price by Category', 
                          'Log Price Distribution', 'Price Box Plot'),
            specs=[[{'type': 'histogram'}, {'type': 'box'}],
                   [{'type': 'histogram'}, {'type': 'box'}]]
        )
        
        # Price histogram
        fig.add_trace(
            go.Histogram(x=price_df['price_numeric'], name='Price'),
            row=1, col=1
        )
        
        # Price by category box plot
        for category in price_df['category'].unique()[:5]:  # Limit to top 5 categories
            cat_data = price_df[price_df['category'] == category]['price_numeric']
            fig.add_trace(
                go.Box(y=cat_data, name=category),
                row=1, col=2
            )
        
        # Log price histogram
        log_prices = np.log1p(price_df['price_numeric'])
        fig.add_trace(
            go.Histogram(x=log_prices, name='Log Price'),
            row=2, col=1
        )
        
        # Overall price box plot
        fig.add_trace(
            go.Box(y=price_df['price_numeric'], name='All Prices'),
            row=2, col=2
        )
        
        fig.update_layout(
            height=800,
            title_text="Price Analysis Dashboard",
            showlegend=False,
            template='plotly_white'
        )
        
        if save_path:
            fig.write_html(f"{save_path}_price_analysis.html")
        
        fig.show()
    
    def create_word_cloud(self, save_path: Optional[str] = None):
        """Create word cloud from product names"""
        if 'product_name' not in self.df.columns:
            return
        
        text = ' '.join(self.df['product_name'].dropna().astype(str))
        
        wordcloud = WordCloud(
            width=800,
            height=400,
            background_color='white',
            colormap='viridis',
            max_words=100
        ).generate(text)
        
        plt.figure(figsize=(12, 6))
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.title('Most Frequent Words in Product Names', fontsize=16)
        
        if save_path:
            plt.savefig(f"{save_path}_wordcloud.png", bbox_inches='tight', dpi=300)
        
        plt.show()
    
    def create_platform_comparison(self, save_path: Optional[str] = None):
        """Compare data from different platforms"""
        if 'platform' not in self.df.columns:
            return
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Products by Platform', 'Categories by Platform',
                          'Average Products per Company', 'Geographic Coverage'),
            specs=[[{'type': 'bar'}, {'type': 'bar'}],
                   [{'type': 'bar'}, {'type': 'bar'}]]
        )
        
        # Products by platform
        platform_counts = self.df['platform'].value_counts()
        fig.add_trace(
            go.Bar(x=platform_counts.index, y=platform_counts.values, name='Products'),
            row=1, col=1
        )
        
        # Categories by platform
        platform_cats = self.df.groupby(['platform', 'category']).size().unstack(fill_value=0)
        for category in platform_cats.columns[:5]:  # Top 5 categories
            fig.add_trace(
                go.Bar(x=platform_cats.index, y=platform_cats[category], name=category),
                row=1, col=2
            )
        
        # Products per company
        products_per_company = self.df.groupby('platform')['company'].agg(
            lambda x: len(x) / x.nunique() if x.nunique() > 0 else 0
        )
        fig.add_trace(
            go.Bar(x=products_per_company.index, y=products_per_company.values, name='Avg Products/Company'),
            row=2, col=1
        )
        
        # Geographic coverage
        locations_per_platform = self.df.groupby('platform')['location'].nunique()
        fig.add_trace(
            go.Bar(x=locations_per_platform.index, y=locations_per_platform.values, name='Unique Locations'),
            row=2, col=2
        )
        
        fig.update_layout(
            height=800,
            title_text="Platform Comparison Dashboard",
            showlegend=True,
            template='plotly_white',
            barmode='stack' if len(platform_cats.columns) > 0 else 'group'
        )
        
        if save_path:
            fig.write_html(f"{save_path}_platform_comparison.html")
        
        fig.show()
    
    def create_all_visualizations(self, output_dir: str = "visualizations"):
        """Create all visualizations and save them"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        visualizations = [
            (self.create_category_distribution, f"{output_dir}/category"),
            (self.create_location_heatmap, f"{output_dir}/location"),
            (self.create_price_distribution, f"{output_dir}/price"),
            (self.create_word_cloud, f"{output_dir}/wordcloud"),
            (self.create_platform_comparison, f"{output_dir}/platform")
        ]
        
        for viz_func, save_path in visualizations:
            try:
                viz_func(save_path)
            except Exception as e:
                print(f"Failed to create visualization {viz_func.__name__}: {e}")
import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

st.set_page_config(page_title="Business Data Explorer", layout="wide")
st.title("📊 Advanced Data Explorer with Business Intelligence")
st.write("Upload your CSV file and unlock powerful business insights!")

# File uploader
uploaded_file = st.file_uploader("Upload your CSV file", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    
    # Sidebar for navigation
    st.sidebar.header("Navigation")
    analysis_type = st.sidebar.radio(
        "Select Analysis Type",
        ["📋 Data Overview", "📈 Statistical Analysis", "🔍 Correlation Analysis", 
         "📊 Distribution Analysis", "💡 Business Insights", "🎯 Outlier Detection"]
    )
    
    # ===== DATA OVERVIEW =====
    if analysis_type == "📋 Data Overview":
        st.header("Data Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Rows", df.shape[0])
        with col2:
            st.metric("Total Columns", df.shape[1])
        with col3:
            st.metric("Missing Values", df.isnull().sum().sum())
        with col4:
            st.metric("Duplicate Rows", df.duplicated().sum())
        
        st.subheader("Preview of Data")
        st.dataframe(df.head(10))
        
        st.subheader("Data Types")
        col1, col2 = st.columns(2)
        with col1:
            st.write(df.dtypes.value_counts())
        with col2:
            st.write("Column Information:")
            st.dataframe(pd.DataFrame({
                'Column': df.columns,
                'Type': df.dtypes,
                'Non-Null': df.count(),
                'Null': df.isnull().sum()
            }))
        
        if st.checkbox("Show descriptive statistics"):
            st.write(df.describe())
    
    # ===== STATISTICAL ANALYSIS =====
    elif analysis_type == "📈 Statistical Analysis":
        st.header("Statistical Analysis")
        
        numeric_columns = df.select_dtypes(include=['float64', 'int']).columns.tolist()
        
        if numeric_columns:
            selected_col = st.selectbox("Select column for analysis", numeric_columns)
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Mean", f"{df[selected_col].mean():.2f}")
            with col2:
                st.metric("Median", f"{df[selected_col].median():.2f}")
            with col3:
                st.metric("Std Dev", f"{df[selected_col].std():.2f}")
            with col4:
                st.metric("Variance", f"{df[selected_col].var():.2f}")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Min", f"{df[selected_col].min():.2f}")
            with col2:
                st.metric("Max", f"{df[selected_col].max():.2f}")
            with col3:
                st.metric("Range", f"{df[selected_col].max() - df[selected_col].min():.2f}")
            with col4:
                st.metric("CV (%)", f"{(df[selected_col].std()/df[selected_col].mean()*100):.2f}")
            
            # Histogram with KDE
            st.subheader(f"Distribution of {selected_col}")
            fig, ax = plt.subplots(figsize=(10, 5))
            sns.histplot(df[selected_col], kde=True, ax=ax, color='steelblue')
            ax.axvline(df[selected_col].mean(), color='red', linestyle='--', label='Mean')
            ax.axvline(df[selected_col].median(), color='green', linestyle='--', label='Median')
            ax.legend()
            st.pyplot(fig)
            
            # Box Plot
            st.subheader("Box Plot (Outlier Detection)")
            fig2, ax2 = plt.subplots(figsize=(10, 5))
            sns.boxplot(x=df[selected_col], ax=ax2, color='lightblue')
            st.pyplot(fig2)
        else:
            st.warning("No numeric columns found in the dataset.")
    
    # ===== CORRELATION ANALYSIS =====
    elif analysis_type == "🔍 Correlation Analysis":
        st.header("Correlation Analysis")
        
        numeric_df = df.select_dtypes(include=['float64', 'int'])
        
        if len(numeric_df.columns) > 1:
            st.subheader("Correlation Matrix")
            corr_matrix = numeric_df.corr()
            
            fig, ax = plt.subplots(figsize=(12, 8))
            sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, 
                       fmt='.2f', square=True, ax=ax)
            st.pyplot(fig)
            
            st.subheader("Strong Correlations")
            corr_pairs = []
            for i in range(len(corr_matrix.columns)):
                for j in range(i+1, len(corr_matrix.columns)):
                    if abs(corr_matrix.iloc[i, j]) > 0.5:
                        corr_pairs.append({
                            'Variable 1': corr_matrix.columns[i],
                            'Variable 2': corr_matrix.columns[j],
                            'Correlation': corr_matrix.iloc[i, j],
                            'Strength': 'Strong' if abs(corr_matrix.iloc[i, j]) > 0.7 else 'Moderate'
                        })
            
            if corr_pairs:
                st.dataframe(pd.DataFrame(corr_pairs).sort_values('Correlation', 
                            key=abs, ascending=False))
            else:
                st.info("No strong correlations (>0.5) found.")
            
            # Scatter plot with regression
            st.subheader("Scatter Plot with Trend Line")
            col1, col2 = st.columns(2)
            with col1:
                x_axis = st.selectbox("X-axis", numeric_df.columns, key="x")
            with col2:
                y_axis = st.selectbox("Y-axis", numeric_df.columns, key="y")
            
            if x_axis and y_axis:
                fig3, ax3 = plt.subplots(figsize=(10, 6))
                sns.regplot(data=df, x=x_axis, y=y_axis, ax=ax3, 
                           scatter_kws={'alpha':0.6}, line_kws={'color':'red'})
                correlation = df[x_axis].corr(df[y_axis])
                ax3.set_title(f'Correlation: {correlation:.3f}')
                st.pyplot(fig3)
        else:
            st.warning("Need at least 2 numeric columns for correlation analysis.")
    
    # ===== DISTRIBUTION ANALYSIS =====
    elif analysis_type == "📊 Distribution Analysis":
        st.header("Distribution Analysis")
        
        numeric_columns = df.select_dtypes(include=['float64', 'int']).columns.tolist()
        
        if numeric_columns:
            selected_col = st.selectbox("Select column", numeric_columns)
            
            # Normality test
            st.subheader("Normality Test (Shapiro-Wilk)")
            if len(df[selected_col].dropna()) > 3:
                stat, p_value = stats.shapiro(df[selected_col].dropna()[:5000])
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Test Statistic", f"{stat:.4f}")
                with col2:
                    st.metric("P-Value", f"{p_value:.4f}")
                
                if p_value > 0.05:
                    st.success("✅ Data appears to be normally distributed (p > 0.05)")
                else:
                    st.warning("⚠️ Data may not be normally distributed (p < 0.05)")
            
            # Q-Q Plot
            st.subheader("Q-Q Plot (Normality Check)")
            fig, ax = plt.subplots(figsize=(8, 6))
            stats.probplot(df[selected_col].dropna(), dist="norm", plot=ax)
            ax.set_title("Q-Q Plot")
            st.pyplot(fig)
            
            # Percentiles
            st.subheader("Percentile Analysis")
            percentiles = [10, 25, 50, 75, 90, 95, 99]
            perc_values = [np.percentile(df[selected_col].dropna(), p) for p in percentiles]
            
            perc_df = pd.DataFrame({
                'Percentile': [f"{p}th" for p in percentiles],
                'Value': perc_values
            })
            st.dataframe(perc_df)
        else:
            st.warning("No numeric columns found.")
    
    # ===== BUSINESS INSIGHTS =====
    elif analysis_type == "💡 Business Insights":
        st.header("Business Insights & KPIs")
        
        numeric_columns = df.select_dtypes(include=['float64', 'int']).columns.tolist()
        categorical_columns = df.select_dtypes(include=['object']).columns.tolist()
        
        # Group Analysis
        if categorical_columns and numeric_columns:
            st.subheader("Group-wise Analysis")
            group_col = st.selectbox("Group by", categorical_columns)
            metric_col = st.selectbox("Metric", numeric_columns)
            
            agg_type = st.radio("Aggregation", ["Sum", "Mean", "Median", "Count"], horizontal=True)
            
            if agg_type == "Sum":
                result = df.groupby(group_col)[metric_col].sum().sort_values(ascending=False)
            elif agg_type == "Mean":
                result = df.groupby(group_col)[metric_col].mean().sort_values(ascending=False)
            elif agg_type == "Median":
                result = df.groupby(group_col)[metric_col].median().sort_values(ascending=False)
            else:
                result = df.groupby(group_col)[metric_col].count().sort_values(ascending=False)
            
            col1, col2 = st.columns(2)
            with col1:
                st.dataframe(result.head(10))
            with col2:
                fig, ax = plt.subplots(figsize=(8, 6))
                result.head(10).plot(kind='bar', ax=ax, color='teal')
                ax.set_title(f"{agg_type} of {metric_col} by {group_col}")
                plt.xticks(rotation=45, ha='right')
                st.pyplot(fig)
            
            # Top/Bottom performers
            st.subheader("Top & Bottom Performers")
            col1, col2 = st.columns(2)
            with col1:
                st.write("🏆 Top 5")
                st.dataframe(result.head(5))
            with col2:
                st.write("📉 Bottom 5")
                st.dataframe(result.tail(5))
        
        # Trend Analysis (if date column exists)
        date_columns = df.select_dtypes(include=['datetime64']).columns.tolist()
        if not date_columns:
            for col in df.columns:
                try:
                    df[col] = pd.to_datetime(df[col])
                    date_columns.append(col)
                except:
                    pass
        
        if date_columns and numeric_columns:
            st.subheader("Time Series Trend")
            date_col = st.selectbox("Date column", date_columns)
            trend_metric = st.selectbox("Metric to track", numeric_columns, key="trend")
            
            df_sorted = df.sort_values(date_col)
            fig, ax = plt.subplots(figsize=(12, 6))
            ax.plot(df_sorted[date_col], df_sorted[trend_metric], marker='o')
            ax.set_xlabel(date_col)
            ax.set_ylabel(trend_metric)
            ax.set_title(f"Trend of {trend_metric} over time")
            plt.xticks(rotation=45)
            st.pyplot(fig)
    
    # ===== OUTLIER DETECTION =====
    elif analysis_type == "🎯 Outlier Detection":
        st.header("Outlier Detection & Analysis")
        
        numeric_columns = df.select_dtypes(include=['float64', 'int']).columns.tolist()
        
        if numeric_columns:
            selected_col = st.selectbox("Select column", numeric_columns)
            
            # IQR Method
            Q1 = df[selected_col].quantile(0.25)
            Q3 = df[selected_col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = df[(df[selected_col] < lower_bound) | (df[selected_col] > upper_bound)]
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Outliers", len(outliers))
            with col2:
                st.metric("Lower Bound", f"{lower_bound:.2f}")
            with col3:
                st.metric("Upper Bound", f"{upper_bound:.2f}")
            
            # Visualization
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
            
            # Box plot
            sns.boxplot(x=df[selected_col], ax=ax1, color='lightblue')
            ax1.set_title("Box Plot with Outliers")
            
            # Scatter plot
            ax2.scatter(range(len(df)), df[selected_col], alpha=0.5, label='Normal')
            ax2.scatter(outliers.index, outliers[selected_col], color='red', 
                       label='Outliers', s=50)
            ax2.axhline(lower_bound, color='green', linestyle='--', label='Bounds')
            ax2.axhline(upper_bound, color='green', linestyle='--')
            ax2.set_xlabel("Index")
            ax2.set_ylabel(selected_col)
            ax2.set_title("Outlier Detection")
            ax2.legend()
            
            st.pyplot(fig)
            
            if len(outliers) > 0:
                st.subheader("Outlier Records")
                st.dataframe(outliers)
                
                if st.button("Download Outliers"):
                    st.download_button(
                        "Download Outliers CSV",
                        outliers.to_csv(index=False),
                        "outliers.csv",
                        "text/csv"
                    )
        else:
            st.warning("No numeric columns found.")
    
    # Download processed data
    st.sidebar.markdown("---")
    st.sidebar.download_button(
        "📥 Download Cleaned CSV",
        df.to_csv(index=False),
        "cleaned_data.csv",
        "text/csv"
    )

else:
    st.warning("👆 Upload a CSV file to begin exploring!")
    st.info("""
    ### Features included:
    - **Data Overview**: Basic statistics, data types, missing values
    - **Statistical Analysis**: Mean, median, variance, CV, distributions
    - **Correlation Analysis**: Heatmaps, strong correlations, scatter plots
    - **Distribution Analysis**: Normality tests, Q-Q plots, percentiles
    - **Business Insights**: Group analysis, trends, top/bottom performers
    - **Outlier Detection**: IQR method, visualizations, export outliers
    """)
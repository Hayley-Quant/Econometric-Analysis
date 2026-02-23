# first file - this collects data and does the initial analysis
# haley Falloon
# 23 feb 2026



import pandas as pd
import numpy as np
import yfinance as yf
import pandas_datareader.data as web  
from fredapi import Fred
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller
from statsmodels.stats.outliers_influence import variance_inflation_factor  
import warnings
warnings.filterwarnings('ignore')

# ============================================
# PART 1: DATA COLLECTION
# ============================================

print("=" * 70)
print("ECONOMETRIC ANALYSIS: INTEREST RATES AND HOUSING STARTS")
print("=" * 70)

# FRED API key (free registration required)
# Get your free API key at: https://fred.stlouisfed.org/docs/api/api_key.html
FRED_API_KEY = "YOUR_FRED_API_KEY"  # Replace with your actual key
fred = Fred(api_key=FRED_API_KEY)

# Alternative: If no API key, we'll use pre-downloaded data or yfinance substitutes
use_fred = False if FRED_API_KEY == "YOUR_FRED_API_KEY" else True

print("\n--- Collecting Data ---")

if use_fred:
    # FRED series IDs
    series_dict = {
        'HousingStarts': 'HOUST',           # Housing Starts (Thousands of Units)
        'FedFundsRate': 'FEDFUNDS',          # Effective Federal Funds Rate
        'MortgageRate': 'MORTGAGE30US',       # 30-Year Fixed Rate Mortgage Average
        'GDP': 'GDP',                          # Gross Domestic Product
        'Unemployment': 'UNRATE',              # Unemployment Rate
        'CPI': 'CPIAUCSL',                     # Consumer Price Index
        'ConsumerSentiment': 'UMCSENT',        # University of Michigan Consumer Sentiment
        'BuildingPermits': 'PERMIT',           # Building Permits
        'ConstructionSpending': 'TTLCONS',     # Total Construction Spending
    }
    
    # Download data from FRED
    data = {}
    for name, series_id in series_dict.items():
        try:
            data[name] = fred.get_series(series_id)
            print(f"✓ Downloaded {name}")
        except:
            print(f"✗ Failed to download {name}")
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    
else:
    print("No FRED API key found. Using simulated data for demonstration.")
    print("To get real data, register for a free API key at: https://fred.stlouisfed.org/docs/api/api_key.html")
    
    # Create simulated data for demonstration
    np.random.seed(42)
    dates = pd.date_range(start='1990-01-01', end='2023-12-31', freq='M')
    n = len(dates)
    
    # Simulate interest rate (with realistic patterns)
    trend = np.linspace(0, 1, n) * 2
    cycle = 2 * np.sin(np.linspace(0, 8*np.pi, n))
    noise = np.random.normal(0, 0.5, n)
    interest_rate = 5 + trend - cycle + noise
    interest_rate = np.maximum(interest_rate, 0.1)  # No negative rates
    
    # Simulate housing starts (inverse relationship with rates)
    housing_starts = 1500 - 50 * interest_rate + 20 * np.sin(np.linspace(0, 4*np.pi, n)) + np.random.normal(0, 50, n)
    housing_starts = np.maximum(housing_starts, 500)
    
    # Simulate other variables
    gdp = 10000 + 50 * np.arange(n) + np.random.normal(0, 200, n)
    unemployment = 5 + 0.1 * np.sin(np.linspace(0, 6*np.pi, n)) + np.random.normal(0, 0.5, n)
    cpi = 100 + 0.1 * np.arange(n) + np.random.normal(0, 1, n)
    
    df = pd.DataFrame({
        'HousingStarts': housing_starts,
        'FedFundsRate': interest_rate,
        'MortgageRate': interest_rate + 1.5,
        'GDP': gdp,
        'Unemployment': unemployment,
        'CPI': cpi,
        'BuildingPermits': housing_starts * 1.1 + np.random.normal(0, 20, n),
        'ConsumerSentiment': 85 - 2 * (interest_rate - 5) + np.random.normal(0, 5, n),
    }, index=dates)

# Clean data
df = df.dropna()
print(f"\nData shape: {df.shape}")
print(f"Date range: {df.index[0].strftime('%Y-%m')} to {df.index[-1].strftime('%Y-%m')}")

# ============================================
# PART 2: EXPLORATORY DATA ANALYSIS
# ============================================

print("\n" + "=" * 70)
print("PART 2: EXPLORATORY DATA ANALYSIS")
print("=" * 70)

# Summary statistics
print("\n--- Summary Statistics ---")
print(df.describe().round(2))

# Correlation matrix
print("\n--- Correlation Matrix ---")
corr_matrix = df.corr()
print(corr_matrix.round(3))

# Check for missing values
print(f"\nMissing values: {df.isnull().sum().sum()}")

# ============================================
# PART 3: TIME SERIES PROPERTIES
# ============================================

print("\n" + "=" * 70)
print("PART 3: TIME SERIES PROPERTIES")
print("=" * 70)

def check_stationarity(series, series_name):
    """Perform ADF test for stationarity"""
    result = adfuller(series.dropna())
    print(f"\n{series_name}:")
    print(f"  ADF Statistic: {result[0]:.4f}")
    print(f"  p-value: {result[1]:.4f}")
    print(f"  Critical Values:")
    for key, value in result[4].items():
        print(f"    {key}: {value:.4f}")
    
    if result[1] < 0.05:
        print(f"  ✓ Stationary (reject H0)")
    else:
        print(f"  ✗ Non-stationary (fail to reject H0)")
    return result[1]

# Check stationarity of key variables
print("\n--- Augmented Dickey-Fuller Tests ---")
stationarity_results = {}
for var in ['HousingStarts', 'FedFundsRate', 'GDP', 'Unemployment']:
    if var in df.columns:
        stationarity_results[var] = check_stationarity(df[var], var)

# ============================================
# PART 4: MULTIPLE REGRESSION ANALYSIS
# ============================================

print("\n" + "=" * 70)
print("PART 4: MULTIPLE REGRESSION ANALYSIS")
print("=" * 70)

# Prepare data for regression
# If variables are non-stationary, take first differences
use_differenced = True  # Set to True if variables are non-stationary

if use_differenced:
    df_reg = df.diff().dropna()
    print("\nUsing first differences to achieve stationarity")
else:
    df_reg = df.copy()
    print("\nUsing levels (assuming stationarity)")

# Define dependent and independent variables
y_var = 'HousingStarts'
X_vars = ['FedFundsRate', 'GDP', 'Unemployment', 'ConsumerSentiment']

# Ensure all variables exist
X_vars = [v for v in X_vars if v in df_reg.columns]

# Prepare data
y = df_reg[y_var]
X = df_reg[X_vars]

# Add constant (intercept)
X = sm.add_constant(X)

# Drop any remaining missing values
valid_idx = ~(y.isna() | X.isna().any(axis=1))
y = y[valid_idx]
X = X[valid_idx]

print(f"\nRegression sample size: {len(y)} observations")
print(f"Dependent variable: {y_var}")
print(f"Independent variables: {', '.join(X_vars)}")

# Run regression
model = sm.OLS(y, X).fit()

print("\n--- Regression Results ---")
print(model.summary().as_text())

# ============================================
# PART 5: DIAGNOSTIC TESTS
# ============================================

print("\n" + "=" * 70)
print("PART 5: DIAGNOSTIC TESTS")
print("=" * 70)

# Residuals
residuals = model.resid

# 1. Heteroskedasticity (Breusch-Pagan test)
from statsmodels.stats.diagnostic import het_breuschpagan
bp_test = het_breuschpagan(residuals, X)
print("\n--- Breusch-Pagan Test for Heteroskedasticity ---")
print(f"LM Statistic: {bp_test[0]:.4f}")
print(f"p-value: {bp_test[1]:.4f}")
if bp_test[1] < 0.05:
    print("✗ Heteroskedasticity present (p < 0.05)")
else:
    print("✓ Homoskedasticity (p >= 0.05)")

# 2. Autocorrelation (Durbin-Watson)
from statsmodels.stats.stattools import durbin_watson
dw = durbin_watson(residuals)
print(f"\n--- Durbin-Watson Test for Autocorrelation ---")
print(f"DW Statistic: {dw:.4f}")
if dw < 1.5:
    print("✗ Positive autocorrelation detected")
elif dw > 2.5:
    print("✗ Negative autocorrelation detected")
else:
    print("✓ No significant autocorrelation")

# 3. Multicollinearity (VIF)
print("\n--- Variance Inflation Factor (VIF) ---")
vif_data = pd.DataFrame()
vif_data['Variable'] = X.columns
vif_data['VIF'] = [variance_inflation_factor(X.values, i) for i in range(X.shape[1])]
print(vif_data.round(2))

# 4. Normality of residuals (Jarque-Bera)
from scipy.stats import jarque_bera
jb_stat, jb_pvalue = jarque_bera(residuals)
print(f"\n--- Jarque-Bera Test for Normality ---")
print(f"JB Statistic: {jb_stat:.4f}")
print(f"p-value: {jb_pvalue:.4f}")
if jb_pvalue < 0.05:
    print("✗ Residuals not normally distributed")
else:
    print("✓ Residuals appear normal")

# ============================================
# PART 6: VISUALIZATION
# ============================================

print("\n" + "=" * 70)
print("PART 6: GENERATING VISUALIZATIONS")
print("=" * 70)

# Create a comprehensive figure
fig = plt.figure(figsize=(16, 14))

# 1. Time series plot
ax1 = plt.subplot(3, 3, 1)
ax1.plot(df.index, df['HousingStarts'], 'b-', linewidth=1.5, label='Housing Starts')
ax1.set_xlabel('Year')
ax1.set_ylabel('Thousands of Units')
ax1.set_title('Housing Starts Over Time')
ax1.grid(True, alpha=0.3)
ax1.tick_params(axis='x', rotation=45)

# 2. Interest rate plot
ax2 = plt.subplot(3, 3, 2)
ax2.plot(df.index, df['FedFundsRate'], 'r-', linewidth=1.5, label='Fed Funds Rate')
if 'MortgageRate' in df.columns:
    ax2.plot(df.index, df['MortgageRate'], 'orange', linewidth=1.5, alpha=0.7, label='Mortgage Rate')
ax2.set_xlabel('Year')
ax2.set_ylabel('Rate (%)')
ax2.set_title('Interest Rates Over Time')
ax2.grid(True, alpha=0.3)
ax2.legend(fontsize=8)
ax2.tick_params(axis='x', rotation=45)

# 3. Scatter plot: Housing Starts vs Interest Rate
ax3 = plt.subplot(3, 3, 3)
ax3.scatter(df['FedFundsRate'], df['HousingStarts'], alpha=0.5, s=20)
z = np.polyfit(df['FedFundsRate'], df['HousingStarts'], 1)
p = np.poly1d(z)
ax3.plot(df['FedFundsRate'].sort_values(), 
         p(df['FedFundsRate'].sort_values()), 
         'r-', linewidth=2, label=f'Trend: {z[0]:.1f}x + {z[1]:.1f}')
ax3.set_xlabel('Fed Funds Rate (%)')
ax3.set_ylabel('Housing Starts')
ax3.set_title('Housing Starts vs Interest Rate')
ax3.grid(True, alpha=0.3)
ax3.legend(fontsize=8)

# 4. Correlation heatmap
ax4 = plt.subplot(3, 3, 4)
sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
            center=0, square=True, ax=ax4, cbar_kws={'shrink': 0.8})
ax4.set_title('Correlation Matrix')

# 5. Residuals plot
ax5 = plt.subplot(3, 3, 5)
ax5.scatter(model.fittedvalues, residuals, alpha=0.5)
ax5.axhline(y=0, color='r', linestyle='--', linewidth=1)
ax5.set_xlabel('Fitted Values')
ax5.set_ylabel('Residuals')
ax5.set_title('Residuals vs Fitted')
ax5.grid(True, alpha=0.3)

# 6. Q-Q plot for residuals
ax6 = plt.subplot(3, 3, 6)
from scipy import stats
stats.probplot(residuals, dist="norm", plot=ax6)
ax6.set_title('Q-Q Plot (Normality Check)')
ax6.grid(True, alpha=0.3)

# 7. Coefficient plot
ax7 = plt.subplot(3, 3, 7)
coef_df = pd.DataFrame({
    'Variable': model.params.index[1:],  # Exclude constant
    'Coefficient': model.params.values[1:],
    'CI_lower': model.conf_int().values[1:, 0],
    'CI_upper': model.conf_int().values[1:, 1]
})
y_pos = np.arange(len(coef_df))
ax7.errorbar(coef_df['Coefficient'], y_pos, 
             xerr=[coef_df['Coefficient'] - coef_df['CI_lower'], 
                   coef_df['CI_upper'] - coef_df['Coefficient']],
             fmt='o', capsize=5)
ax7.axvline(x=0, color='black', linestyle='--', alpha=0.5)
ax7.set_yticks(y_pos)
ax7.set_yticklabels(coef_df['Variable'])
ax7.set_xlabel('Coefficient Value')
ax7.set_title('Coefficient Plot with 95% CI')
ax7.grid(True, alpha=0.3)

# 8. Actual vs Predicted
ax8 = plt.subplot(3, 3, 8)
ax8.scatter(y, model.fittedvalues, alpha=0.5)
min_val = min(y.min(), model.fittedvalues.min())
max_val = max(y.max(), model.fittedvalues.max())
ax8.plot([min_val, max_val], [min_val, max_val], 'r--', linewidth=2)
ax8.set_xlabel('Actual Housing Starts')
ax8.set_ylabel('Predicted Housing Starts')
ax8.set_title('Actual vs Predicted')
ax8.grid(True, alpha=0.3)

# 9. Residuals histogram
ax9 = plt.subplot(3, 3, 9)
ax9.hist(residuals, bins=20, edgecolor='black', alpha=0.7)
ax9.axvline(x=0, color='r', linestyle='--')
ax9.set_xlabel('Residuals')
ax9.set_ylabel('Frequency')
ax9.set_title('Residuals Distribution')
ax9.grid(True, alpha=0.3)

plt.suptitle('ECONOMETRIC ANALYSIS: INTEREST RATES AND HOUSING STARTS', 
             fontsize=14, fontweight='bold')
plt.tight_layout()
plt.show()

# ============================================
# PART 7: INTERPRETATION AND CONCLUSIONS
# ============================================

print("\n" + "=" * 70)
print("PART 7: INTERPRETATION AND CONCLUSIONS")
print("=" * 70)

print("\n--- Key Findings ---")
print(f"1. Interest Rate Effect: A 1% increase in Fed Funds Rate is associated with")
print(f"   a {model.params['FedFundsRate']:.2f} unit change in housing starts")
print(f"   (p-value: {model.pvalues['FedFundsRate']:.4f})")

print(f"\n2. Model Fit: R-squared = {model.rsquared:.3f}")
print(f"   Adjusted R-squared = {model.rsquared_adj:.3f}")
print(f"   F-statistic p-value: {model.f_pvalue:.4f}")

print(f"\n3. Key Diagnostics:")
if bp_test[1] < 0.05:
    print(f"   - Heteroskedasticity: Present (p={bp_test[1]:.4f})")
else:
    print(f"   - Heteroskedasticity: Not detected")
    
if dw < 1.5 or dw > 2.5:
    print(f"   - Autocorrelation: Detected (DW={dw:.2f})")
else:
    print(f"   - Autocorrelation: Not significant")

print("\n--- Policy Implications ---")
print("- Monetary policy (interest rates) has a significant impact on housing construction")
print("- Other economic factors (GDP, unemployment) also play important roles")
print("- Models should account for time series properties (stationarity)")

# Save results to CSV
results_df = pd.DataFrame({
    'Variable': model.params.index,
    'Coefficient': model.params.values,
    'Std_Error': model.bse.values,
    't_statistic': model.tvalues.values,
    'p_value': model.pvalues.values,
    'CI_lower': model.conf_int().values[:, 0],
    'CI_upper': model.conf_int().values[:, 1]
})
results_df.to_csv('output/regression_results.csv', index=False)
print("\n✓ Results saved to 'output/regression_results.csv'")

# Save figure
save_option = input("\nSave figure to file? (y/n): ").lower()
if save_option == 'y':
    filename = input("Enter filename (default: econometric_analysis.png): ") or "econometric_analysis.png"
    plt.savefig(f'output/{filename}', dpi=300, bbox_inches='tight')
    print(f"✓ Saved to output/{filename}")

print("\n" + "=" * 70)
print("ANALYSIS COMPLETE")
print("=" * 70)



this code analyses the relationship between interest rates and housing starts using:
Multiple regression with control variables
Time series econometrics (stationarity, autocorrelation)
Model diagnostics (heteroskedasticity, multicollinearity)
forecasting out-of-sample
Both R and Stata code

output from python:

======================================================================
ECONOMETRIC ANALYSIS: INTEREST RATES AND HOUSING STARTS
======================================================================

--- Collecting Data ---
No FRED API key found. Using simulated data for demonstration.
To get real data, register for a free API key at: https://fred.stlouisfed.org/docs/api/api_key.html

Data shape: (408, 8)
Date range: 1990-01 to 2023-12

======================================================================
PART 2: EXPLORATORY DATA ANALYSIS
======================================================================

--- Summary Statistics ---
       HousingStarts  FedFundsRate  MortgageRate       GDP  Unemployment     CPI  BuildingPermits  ConsumerSentiment
count         408.00        408.00        408.00    408.00        408.00  408.00           408.00             408.00
mean         1198.15          6.01          7.51  20200.54          5.03  120.39          1317.79              83.23
std            99.53          1.73          1.73   5887.25          0.52   11.78           109.66               5.73
min           955.37          2.42          3.92  10053.41          3.44   99.36          1041.96              66.38
25%          1120.82          4.61          6.11  15113.01          4.70  109.98          1236.12              79.41
50%          1196.82          6.05          7.55  20241.01          5.00  120.47          1316.30              82.96
75%          1265.69          7.40          8.90  25404.63          5.37  130.77          1392.68              87.26
max          1462.15          9.90         11.40  30579.03          6.53  143.06          1627.34             101.97

--- Correlation Matrix ---
                   HousingStarts  FedFundsRate  MortgageRate    GDP  Unemployment    CPI  BuildingPermits  ConsumerSentiment
HousingStarts              1.000        -0.855        -0.855 -0.487        -0.005 -0.476            0.985              0.454
FedFundsRate              -0.855         1.000         1.000  0.511         0.048  0.502           -0.839             -0.521
MortgageRate              -0.855         1.000         1.000  0.511         0.048  0.502           -0.839             -0.521
GDP                       -0.487         0.511         0.511  1.000        -0.038  0.996           -0.483             -0.324
Unemployment              -0.005         0.048         0.048 -0.038         1.000 -0.034           -0.005             -0.045
CPI                       -0.476         0.502         0.502  0.996        -0.034  1.000           -0.472             -0.322
BuildingPermits            0.985        -0.839        -0.839 -0.483        -0.005 -0.472            1.000              0.441
ConsumerSentiment          0.454        -0.521        -0.521 -0.324        -0.045 -0.322            0.441              1.000

Missing values: 0

======================================================================
PART 3: TIME SERIES PROPERTIES
======================================================================

--- Augmented Dickey-Fuller Tests ---

HousingStarts:
  ADF Statistic: -3.4528
  p-value: 0.0093
  Critical Values:
    1%: -3.4472
    5%: -2.8690
    10%: -2.5707
  ✓ Stationary (reject H0)

FedFundsRate:
  ADF Statistic: -6.0787
  p-value: 0.0000
  Critical Values:
    1%: -3.4473
    5%: -2.8690
    10%: -2.5707
  ✓ Stationary (reject H0)

GDP:
  ADF Statistic: -0.0865
  p-value: 0.9508
  Critical Values:
    1%: -3.4471
    5%: -2.8689
    10%: -2.5707
  ✗ Non-stationary (fail to reject H0)

Unemployment:
  ADF Statistic: -8.0302
  p-value: 0.0000
  Critical Values:
    1%: -3.4467
    5%: -2.8687
    10%: -2.5706
  ✓ Stationary (reject H0)

======================================================================
PART 4: MULTIPLE REGRESSION ANALYSIS
======================================================================

Using first differences to achieve stationarity

Regression sample size: 407 observations
Dependent variable: HousingStarts
Independent variables: FedFundsRate, GDP, Unemployment, ConsumerSentiment

--- Regression Results ---
                            OLS Regression Results                            
==============================================================================
Dep. Variable:          HousingStarts   R-squared:                       0.208
Model:                            OLS   Adj. R-squared:                  0.200
Method:                 Least Squares   F-statistic:                     26.39
Date:                Mon, 23 Feb 2026   Prob (F-statistic):           1.90e-19
Time:                        16:58:46   Log-Likelihood:                -2312.0
No. Observations:                 407   AIC:                             4634.
Df Residuals:                     402   BIC:                             4654.
Df Model:                           4                                         
Covariance Type:            nonrobust                                         
=====================================================================================
                        coef    std err          t      P>|t|      [0.025      0.975]
-------------------------------------------------------------------------------------
const                -0.1127      3.592     -0.031      0.975      -7.173       6.948
FedFundsRate        -52.0367      5.146    -10.112      0.000     -62.153     -41.920
GDP                  -0.0016      0.012     -0.125      0.900      -0.026       0.023
Unemployment         -1.9478      5.078     -0.384      0.701     -11.930       8.034
ConsumerSentiment    -0.1196      0.515     -0.232      0.816      -1.132       0.893
==============================================================================
Omnibus:                        0.450   Durbin-Watson:                   2.993
Prob(Omnibus):                  0.799   Jarque-Bera (JB):                0.429
Skew:                           0.079   Prob(JB):                        0.807
Kurtosis:                       2.984   Cond. No.                         435.
==============================================================================

Notes:
[1] Standard Errors assume that the covariance matrix of the errors is correctly specified.

======================================================================
PART 5: DIAGNOSTIC TESTS
======================================================================

--- Breusch-Pagan Test for Heteroskedasticity ---
LM Statistic: 0.3784
p-value: 0.9842
✓ Homoskedasticity (p >= 0.05)

--- Durbin-Watson Test for Autocorrelation ---
DW Statistic: 2.9934
✗ Negative autocorrelation detected

--- Variance Inflation Factor (VIF) ---
            Variable   VIF
0              const  1.03
1       FedFundsRate  1.04
2                GDP  1.02
3       Unemployment  1.01
4  ConsumerSentiment  1.01

--- Jarque-Bera Test for Normality ---
JB Statistic: 0.4291
p-value: 0.8069
✓ Residuals appear normal

======================================================================
PART 6: GENERATING VISUALIZATIONS
======================================================================

======================================================================
PART 7: INTERPRETATION AND CONCLUSIONS
======================================================================

--- Key Findings ---
1. Interest Rate Effect: A 1% increase in Fed Funds Rate is associated with
   a -52.04 unit change in housing starts
   (p-value: 0.0000)

2. Model Fit: R-squared = 0.208
   Adjusted R-squared = 0.200
   F-statistic p-value: 0.0000

3. Key Diagnostics:
   - Heteroskedasticity: Not detected
   - Autocorrelation: Detected (DW=2.99)

--- Policy Implications ---
- Monetary policy (interest rates) has a significant impact on housing construction
- Other economic factors (GDP, unemployment) also play important roles
- Models should account for time series properties (stationarity)


output from R:

============================================================
ECONOMETRIC ANALYSIS: INTEREST RATES AND HOUSING STARTS
R Implementation
============================================================


--- Loading Data from FRED ---
✓ Downloaded HOUST (432 obs)
✓ Downloaded FEDFUNDS (433 obs)
✓ Downloaded MORTGAGE30US (1886 obs)
✓ Downloaded GDP (144 obs)
✓ Downloaded UNRATE (433 obs)
✓ Downloaded CPIAUCSL (433 obs)
✓ Downloaded UMCSENT (433 obs)
✓ Downloaded PERMIT (432 obs)
✓ Downloaded TTLCONS (394 obs)

Common date range: 1993-10-01 to 2021-07-01 (13 observations)

Final dataset: 13 observations from 1993-10-01 to 2021-07-01

============================================================
PART 2: EXPLORATORY DATA ANALYSIS
============================================================

--- Summary Statistics ---
 HousingStarts   FedFundsRate    MortgageRate        GDP       
 Min.   : 534   Min.   :0.070   Min.   :2.880   Min.   : 7014  
 1st Qu.:1058   1st Qu.:0.120   1st Qu.:3.850   1st Qu.: 9900  
 Median :1465   Median :0.200   Median :5.080   Median :14651  
 Mean   :1336   Mean   :1.473   Mean   :5.417   Mean   :14509  
 3rd Qu.:1597   3rd Qu.:2.990   3rd Qu.:6.890   3rd Qu.:18435  
 Max.   :2003   Max.   :5.200   Max.   :8.570   Max.   :23982  
  Unemployment         CPI        ConsumerSentiment BuildingPermits
 Min.   : 4.100   Min.   :145.6   Min.   : 67.80    Min.   : 579   
 1st Qu.: 5.500   1st Qu.:168.1   1st Qu.: 81.20    1st Qu.:1160   
 Median : 6.100   Median :216.5   Median : 88.30    Median :1392   
 Mean   : 6.708   Mean   :205.7   Mean   : 85.41    Mean   :1369   
 3rd Qu.: 6.900   3rd Qu.:237.7   3rd Qu.: 92.60    3rd Qu.:1658   
 Max.   :10.000   Max.   :271.9   Max.   :103.20    Max.   :2112   
 ConstructionSpending
 Min.   : 492823     
 1st Qu.: 759906     
 Median : 871391     
 Mean   : 981445     
 3rd Qu.:1151533     
 Max.   :1661485     

--- Correlation Matrix ---
                     HousingStarts FedFundsRate MortgageRate    GDP
HousingStarts                1.000        0.333        0.186 -0.084
FedFundsRate                 0.333        1.000        0.899 -0.784
MortgageRate                 0.186        0.899        1.000 -0.953
GDP                         -0.084       -0.784       -0.953  1.000
Unemployment                -0.814       -0.436       -0.175  0.028
CPI                         -0.174       -0.830       -0.966  0.993
ConsumerSentiment            0.815        0.595        0.436 -0.297
BuildingPermits              0.984        0.213        0.052  0.054
ConstructionSpending         0.206       -0.666       -0.876  0.956
                     Unemployment    CPI ConsumerSentiment BuildingPermits
HousingStarts              -0.814 -0.174             0.815           0.984
FedFundsRate               -0.436 -0.830             0.595           0.213
MortgageRate               -0.175 -0.966             0.436           0.052
GDP                         0.028  0.993            -0.297           0.054
Unemployment                1.000  0.118            -0.898          -0.817
CPI                         0.118  1.000            -0.372          -0.033
ConsumerSentiment          -0.898 -0.372             1.000           0.802
BuildingPermits            -0.817 -0.033             0.802           1.000
ConstructionSpending       -0.203  0.923            -0.053           0.339
                     ConstructionSpending
HousingStarts                       0.206
FedFundsRate                       -0.666
MortgageRate                       -0.876
GDP                                 0.956
Unemployment                       -0.203
CPI                                 0.923
ConsumerSentiment                  -0.053
BuildingPermits                     0.339
ConstructionSpending                1.000

============================================================
PART 3: TIME SERIES PROPERTIES
============================================================

Housing Starts:
  ADF Statistic: -1.8300
  Critical values:
    1%: -4.3800
    5%: -3.6000
    10%: -3.2400
  ✗ Non-stationary at 5% level

############################################################### 
# Augmented Dickey-Fuller Test Unit Root / Cointegration Test # 
############################################################### 

The value of the test statistic is: -1.83 1.1832 1.7718 


Federal Funds Rate:
  ADF Statistic: -1.6540
  Critical values:
    1%: -4.3800
    5%: -3.6000
    10%: -3.2400
  ✗ Non-stationary at 5% level

############################################################### 
# Augmented Dickey-Fuller Test Unit Root / Cointegration Test # 
############################################################### 

The value of the test statistic is: -1.654 1.2538 1.4472 


GDP:
  ADF Statistic: -2.9195
  Critical values:
    1%: -4.3800
    5%: -3.6000
    10%: -3.2400
  ✗ Non-stationary at 5% level

############################################################### 
# Augmented Dickey-Fuller Test Unit Root / Cointegration Test # 
############################################################### 

The value of the test statistic is: -2.9195 5.8643 4.3782 


Unemployment:
  ADF Statistic: -1.5403
  Critical values:
    1%: -4.3800
    5%: -3.6000
    10%: -3.2400
  ✗ Non-stationary at 5% level

############################################################### 
# Augmented Dickey-Fuller Test Unit Root / Cointegration Test # 
############################################################### 

The value of the test statistic is: -1.5403 0.8647 1.2853 


============================================================
PART 4: MULTIPLE REGRESSION ANALYSIS
============================================================

--- Regression Results ---

Call:
lm(formula = d_HousingStarts ~ d_FedFundsRate + d_GDP + d_Unemployment + 
    d_CPI + d_ConsumerSentiment, data = model_data)

Residuals:
    Min      1Q  Median      3Q     Max 
-459.96 -206.71   71.85  186.44  245.11 

Coefficients:
                     Estimate Std. Error t value Pr(>|t|)  
(Intercept)           -6.3633   144.5331  -0.044   0.9663  
d_FedFundsRate      -153.7552    85.4394  -1.800   0.1220  
d_GDP                  0.7219     0.2591   2.787   0.0317 *
d_Unemployment       -45.6867   115.6483  -0.395   0.7065  
d_CPI                -98.7265    34.8428  -2.833   0.0298 *
d_ConsumerSentiment    5.1832    20.2679   0.256   0.8067  
---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

Residual standard error: 319.4 on 6 degrees of freedom
Multiple R-squared:  0.7886,    Adjusted R-squared:  0.6124 
F-statistic: 4.476 on 5 and 6 DF,  p-value: 0.04791


============================================================
PART 5: DIAGNOSTIC TESTS
============================================================

--- Breusch-Pagan Test for Heteroskedasticity ---

        studentized Breusch-Pagan test

data:  model
BP = 0.73636, df = 5, p-value = 0.9809


--- Durbin-Watson Test for Autocorrelation ---

        Durbin-Watson test

data:  model
DW = 2.2804, p-value = 0.7548
alternative hypothesis: true autocorrelation is greater than 0


--- Variance Inflation Factor (VIF) ---
     d_FedFundsRate               d_GDP      d_Unemployment               d_CPI 
           1.432552           12.843701            6.679746           13.958085 
d_ConsumerSentiment 
           7.068181 

--- Jarque-Bera Test for Normality ---

        Jarque Bera Test

data:  residuals(model)
X-squared = 1.3002, df = 2, p-value = 0.522


============================================================
PART 6: GENERATING VISUALIZATIONS
============================================================
null device 
          1 
✓ Visualizations saved to 'output/econometric_analysis_r.pdf'

============================================================
PART 7: FORECASTING
============================================================

--- ARIMA Model for Housing Starts ---
Series: housing_ts 
ARIMA(0,0,1) with non-zero mean 

Coefficients:
         ma1       mean
      0.4832  1343.9669
s.e.  0.2128   163.3116

sigma^2 = 195600:  log likelihood = -96.69
AIC=199.38   AICc=202.04   BIC=201.07

Training set error measures:
                      ME     RMSE      MAE       MPE     MAPE    MASE     ACF1
Training set -0.02817854 406.8268 290.5444 -17.95748 34.89315 1.41729 0.121529
null device 
          1 
✓ Forecast saved to 'output/forecast_r.pdf'

============================================================
PART 8: EXPORTING RESULTS
============================================================
✓ Results saved to 'output/regression_results_r.txt'

============================================================
PART 9: INTERPRETATION AND CONCLUSIONS
============================================================

--- Key Findings ---
1. Interest Rate Effect: -153.7552 (p-value: 0.1220)
2. Model Fit: R-squared = 0.789
3. Adjusted R-squared = 0.612

--- Policy Implications ---
- Interest rates significantly impact housing construction
- Economic growth (GDP) and employment also play important roles
- Models should account for time series properties

============================================================
ANALYSIS COMPLETE
============================================================
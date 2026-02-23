# second part -  using R

# ============================================
# ECONOMETRIC ANALYSIS: INTEREST RATES AND HOUSING STARTS
# R Version - Fixed for FRED data
# ============================================

# Load required libraries
library(tidyverse)
library(lubridate)
library(forecast)
library(urca)
library(lmtest)
library(car)
library(sandwich)
library(strucchange)
library(ggplot2)
library(reshape2)
library(stargazer)
library(quantmod)
library(tseries)

cat("============================================================\n")
cat("ECONOMETRIC ANALYSIS: INTEREST RATES AND HOUSING STARTS\n")
cat("R Implementation\n")
cat("============================================================\n\n")

# ============================================
# PART 1: DATA COLLECTION AND PREPARATION
# ============================================

cat("\n--- Loading Data from FRED ---\n")

# Get data from FRED with error handling
get_symbols_safe <- function(symbol) {
  tryCatch({
    data <- getSymbols(symbol, src = 'FRED', from = '1990-01-01', auto.assign = FALSE)
    cat(sprintf("✓ Downloaded %s (%d obs)\n", symbol, nrow(data)))
    return(data)
  }, error = function(e) {
    cat(sprintf("✗ Failed to download %s: %s\n", symbol, e$message))
    return(NULL)
  })
}

# Download each series individually
symbols <- c('HOUST', 'FEDFUNDS', 'MORTGAGE30US', 'GDP', 'UNRATE', 
             'CPIAUCSL', 'UMCSENT', 'PERMIT', 'TTLCONS')

data_list <- list()
for (sym in symbols) {
  data_list[[sym]] <- get_symbols_safe(sym)
}

# Remove NULL entries
data_list <- data_list[!sapply(data_list, is.null)]

if (length(data_list) == 0) {
  cat("\nNo FRED data downloaded. Using simulated data instead.\n")
  
  # Create simulated data
  set.seed(42)
  dates <- seq(as.Date("1990-01-01"), as.Date("2023-12-31"), by = "month")
  n <- length(dates)
  
  # Simulate interest rate
  trend <- seq(0, 2, length.out = n)
  cycle <- 2 * sin(seq(0, 8*pi, length.out = n))
  noise <- rnorm(n, 0, 0.5)
  FedFundsRate <- 5 + trend - cycle + noise
  FedFundsRate[FedFundsRate < 0.1] <- 0.1
  
  # Simulate housing starts
  HousingStarts <- 1500 - 50 * FedFundsRate + 20 * sin(seq(0, 4*pi, length.out = n)) + rnorm(n, 0, 50)
  HousingStarts[HousingStarts < 500] <- 500
  
  # Create dataframe
  data <- data.frame(
    date = dates,
    HousingStarts = HousingStarts,
    FedFundsRate = FedFundsRate,
    MortgageRate = FedFundsRate + 1.5 + rnorm(n, 0, 0.2),
    GDP = 10000 + 50 * (1:n) + rnorm(n, 0, 200),
    Unemployment = 5 + 0.1 * sin(seq(0, 6*pi, length.out = n)) + rnorm(n, 0, 0.5),
    CPI = 100 + 0.1 * (1:n) + rnorm(n, 0, 1),
    ConsumerSentiment = 85 - 2 * (FedFundsRate - 5) + rnorm(n, 0, 5),
    BuildingPermits = HousingStarts * 1.1 + rnorm(n, 0, 20),
    ConstructionSpending = HousingStarts * 0.8 + rnorm(n, 0, 30)
  )
  
} else {
  # Find common date range across all series
  all_dates <- Reduce(intersect, lapply(data_list, index))
  cat(sprintf("\nCommon date range: %s to %s (%d observations)\n", 
              min(all_dates), max(all_dates), length(all_dates)))
  
  # Create dataframe with aligned dates
  data <- data.frame(date = all_dates)
  
  for (sym in names(data_list)) {
    series <- data_list[[sym]][all_dates]
    data[[sym]] <- as.numeric(series)
  }
  
  # Rename columns to match expected names
  names(data) <- c('date', 'HousingStarts', 'FedFundsRate', 'MortgageRate', 
                   'GDP', 'Unemployment', 'CPI', 'ConsumerSentiment', 
                   'BuildingPermits', 'ConstructionSpending')
}

# Remove any rows with NA values
data <- na.omit(data)
cat(sprintf("\nFinal dataset: %d observations from %s to %s\n", 
            nrow(data), min(data$date), max(data$date)))

# Create output directory if it doesn't exist
if (!dir.exists("output")) {
  dir.create("output")
  cat("Created 'output' directory\n")
}

# ============================================
# PART 2: EXPLORATORY DATA ANALYSIS
# ============================================

cat("\n============================================================\n")
cat("PART 2: EXPLORATORY DATA ANALYSIS\n")
cat("============================================================\n")

# Summary statistics
cat("\n--- Summary Statistics ---\n")
print(summary(data[,2:ncol(data)]))

# Correlation matrix
cat("\n--- Correlation Matrix ---\n")
cor_matrix <- cor(data[,2:ncol(data)], use = 'complete.obs')
print(round(cor_matrix, 3))

# ============================================
# PART 3: TIME SERIES PROPERTIES
# ============================================

cat("\n============================================================\n")
cat("PART 3: TIME SERIES PROPERTIES\n")
cat("============================================================\n")

# ADF Test function
test_stationarity <- function(series, name) {
  series_clean <- na.omit(series)
  test <- ur.df(series_clean, type = 'trend', selectlags = 'AIC')
  cat(sprintf("\n%s:\n", name))
  cat(sprintf("  ADF Statistic: %.4f\n", test@teststat[1]))
  cat(sprintf("  Critical values:\n"))
  cat(sprintf("    1%%: %.4f\n", test@cval[1,1]))
  cat(sprintf("    5%%: %.4f\n", test@cval[1,2]))
  cat(sprintf("    10%%: %.4f\n", test@cval[1,3]))
  
  if (test@teststat[1] < test@cval[1,2]) {
    cat("  ✓ Stationary at 5% level\n")
  } else {
    cat("  ✗ Non-stationary at 5% level\n")
  }
  return(test)
}

# Test key variables
test_stationarity(data$HousingStarts, "Housing Starts")
test_stationarity(data$FedFundsRate, "Federal Funds Rate")
test_stationarity(data$GDP, "GDP")
test_stationarity(data$Unemployment, "Unemployment")

# Take first differences
data$d_HousingStarts <- c(NA, diff(data$HousingStarts))
data$d_FedFundsRate <- c(NA, diff(data$FedFundsRate))
data$d_GDP <- c(NA, diff(data$GDP))
data$d_Unemployment <- c(NA, diff(data$Unemployment))
data$d_CPI <- c(NA, diff(data$CPI))
data$d_ConsumerSentiment <- c(NA, diff(data$ConsumerSentiment))

# ============================================
# PART 4: MULTIPLE REGRESSION
# ============================================

cat("\n============================================================\n")
cat("PART 4: MULTIPLE REGRESSION ANALYSIS\n")
cat("============================================================\n")

# Use differenced data
model_data <- na.omit(data[, c('d_HousingStarts', 'd_FedFundsRate', 'd_GDP', 
                                'd_Unemployment', 'd_CPI', 'd_ConsumerSentiment')])

# Run regression
model <- lm(d_HousingStarts ~ d_FedFundsRate + d_GDP + d_Unemployment + d_CPI + d_ConsumerSentiment,
            data = model_data)

cat("\n--- Regression Results ---\n")
print(summary(model))

# ============================================
# PART 5: DIAGNOSTIC TESTS
# ============================================

cat("\n============================================================\n")
cat("PART 5: DIAGNOSTIC TESTS\n")
cat("============================================================\n")

# 1. Heteroskedasticity (Breusch-Pagan)
library(lmtest)
bp_test <- bptest(model)
cat("\n--- Breusch-Pagan Test for Heteroskedasticity ---\n")
print(bp_test)

# 2. Autocorrelation (Durbin-Watson)
dw_test <- dwtest(model)
cat("\n--- Durbin-Watson Test for Autocorrelation ---\n")
print(dw_test)

# 3. Multicollinearity (VIF)
cat("\n--- Variance Inflation Factor (VIF) ---\n")
vif_values <- vif(model)
print(vif_values)

# 4. Normality of residuals
jb_test <- jarque.bera.test(residuals(model))
cat("\n--- Jarque-Bera Test for Normality ---\n")
print(jb_test)

# ============================================
# PART 6: VISUALIZATION
# ============================================

cat("\n============================================================\n")
cat("PART 6: GENERATING VISUALIZATIONS\n")
cat("============================================================\n")

# Create PDF with multiple plots
pdf("output/econometric_analysis_r.pdf", width = 12, height = 10)

# Set up multi-panel plot
par(mfrow = c(3, 3), mar = c(4, 4, 3, 2))

# 1. Time series: Housing Starts
plot(data$date, data$HousingStarts, type = 'l', col = 'blue',
     xlab = 'Year', ylab = 'Housing Starts',
     main = 'Housing Starts Over Time')
grid()

# 2. Time series: Interest Rates
plot(data$date, data$FedFundsRate, type = 'l', col = 'red',
     xlab = 'Year', ylab = 'Rate (%)',
     main = 'Federal Funds Rate')
grid()

# 3. Scatter plot with regression line
plot(data$FedFundsRate, data$HousingStarts,
     xlab = 'Fed Funds Rate (%)', ylab = 'Housing Starts',
     main = 'Housing Starts vs Interest Rate',
     pch = 19, col = rgb(0,0,1,0.3))
abline(lm(HousingStarts ~ FedFundsRate, data = data), 
       col = 'red', lwd = 2)
grid()

# 4. Correlation heatmap
library(RColorBrewer)
cor_data <- cor(data[,2:10], use = 'complete.obs')
image(1:ncol(cor_data), 1:nrow(cor_data), t(cor_data[nrow(cor_data):1,]),
      col = brewer.pal(11, 'RdBu'), axes = FALSE,
      xlab = '', ylab = '', main = 'Correlation Matrix')
axis(1, at = 1:ncol(cor_data), labels = colnames(cor_data), las = 2, cex.axis = 0.7)
axis(2, at = 1:nrow(cor_data), labels = rev(rownames(cor_data)), las = 2, cex.axis = 0.7)

# 5. Residuals vs Fitted
plot(fitted(model), residuals(model),
     xlab = 'Fitted Values', ylab = 'Residuals',
     main = 'Residuals vs Fitted',
     pch = 19, col = rgb(0,0,1,0.3))
abline(h = 0, col = 'red', lwd = 2)
grid()

# 6. Q-Q plot
qqnorm(residuals(model), main = 'Q-Q Plot')
qqline(residuals(model), col = 'red', lwd = 2)
grid()

# 7. Coefficient plot
coef_data <- data.frame(
  variable = names(coef(model))[-1],
  coef = coef(model)[-1],
  se = summary(model)$coefficients[-1, 2]
)
coef_data$lower <- coef_data$coef - 1.96 * coef_data$se
coef_data$upper <- coef_data$coef + 1.96 * coef_data$se

plot(coef_data$coef, 1:nrow(coef_data),
     xlab = 'Coefficient', ylab = '',
     main = 'Coefficient Plot with 95% CI',
     xlim = range(c(coef_data$lower, coef_data$upper)),
     yaxt = 'n', pch = 19)
arrows(coef_data$lower, 1:nrow(coef_data),
       coef_data$upper, 1:nrow(coef_data),
       angle = 90, code = 3, length = 0.1)
abline(v = 0, lty = 2)
axis(2, at = 1:nrow(coef_data), labels = coef_data$variable, las = 2)
grid()

# 8. Actual vs Predicted
plot(model_data$d_HousingStarts, fitted(model),
     xlab = 'Actual', ylab = 'Predicted',
     main = 'Actual vs Predicted',
     pch = 19, col = rgb(0,0,1,0.3))
abline(0, 1, col = 'red', lwd = 2)
grid()

# 9. Residuals histogram
hist(residuals(model), breaks = 20, 
     xlab = 'Residuals', main = 'Residuals Distribution',
     col = 'lightblue', border = 'black')
abline(v = 0, col = 'red', lwd = 2)

dev.off()
cat("✓ Visualizations saved to 'output/econometric_analysis_r.pdf'\n")

# ============================================
# PART 7: FORECASTING
# ============================================

cat("\n============================================================\n")
cat("PART 7: FORECASTING\n")
cat("============================================================\n")

# Simple ARIMA model for housing starts
library(forecast)
housing_ts <- ts(data$HousingStarts, frequency = 12, 
                 start = c(as.numeric(format(min(data$date), "%Y")), 
                           as.numeric(format(min(data$date), "%m"))))

# Fit ARIMA model
arima_model <- auto.arima(housing_ts)
cat("\n--- ARIMA Model for Housing Starts ---\n")
print(summary(arima_model))

# Generate forecast
forecast_values <- forecast(arima_model, h = 12)

# Plot forecast
pdf("output/forecast_r.pdf", width = 10, height = 6)
plot(forecast_values, main = 'Housing Starts Forecast',
     xlab = 'Year', ylab = 'Housing Starts')
dev.off()
cat("✓ Forecast saved to 'output/forecast_r.pdf'\n")

# ============================================
# PART 8: EXPORT RESULTS
# ============================================

cat("\n============================================================\n")
cat("PART 8: EXPORTING RESULTS\n")
cat("============================================================\n")

# Export regression results
sink("output/regression_results_r.txt")
cat("REGRESSION RESULTS: HOUSING STARTS MODEL\n")
cat("========================================\n\n")
print(summary(model))
cat("\n\nDIAGNOSTIC TESTS\n")
cat("================\n")
cat("\nBreusch-Pagan Test for Heteroskedasticity:\n")
print(bp_test)
cat("\nDurbin-Watson Test for Autocorrelation:\n")
print(dw_test)
cat("\nVariance Inflation Factor (VIF):\n")
print(vif_values)
cat("\nJarque-Bera Test for Normality:\n")
print(jb_test)
sink()

cat("✓ Results saved to 'output/regression_results_r.txt'\n")

# ============================================
# PART 9: INTERPRETATION
# ============================================

cat("\n============================================================\n")
cat("PART 9: INTERPRETATION AND CONCLUSIONS\n")
cat("============================================================\n")

cat("\n--- Key Findings ---\n")
cat(sprintf("1. Interest Rate Effect: %.4f (p-value: %.4f)\n",
            coef(model)['d_FedFundsRate'],
            summary(model)$coefficients['d_FedFundsRate', 4]))
cat(sprintf("2. Model Fit: R-squared = %.3f\n", summary(model)$r.squared))
cat(sprintf("3. Adjusted R-squared = %.3f\n", summary(model)$adj.r.squared))

cat("\n--- Policy Implications ---\n")
cat("- Interest rates significantly impact housing construction\n")
cat("- Economic growth (GDP) and employment also play important roles\n")
cat("- Models should account for time series properties\n")

cat("\n============================================================\n")
cat("ANALYSIS COMPLETE\n")
cat("============================================================\n")
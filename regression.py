import pandas as pd
import numpy as np
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

def regression(filename='aircraft_dataset2.csv', regressionType='linear'):
    """
    Fit various regression models to aircraft weight data.
    Improved to ensure positive correlation between aircraft parameters and weight.
    
    Parameters:
    -----------
    filename : str
        Path to the CSV file containing aircraft data
    regressionType : str
        Type of regression model to use:
        - 'linear': Linear Regression
        - 'polynomial': Polynomial Regression (2nd degree)
        - 'ridge': Ridge Regression
        - 'lasso': Lasso Regression
        - 'random_forest': Random Forest Regression
        - 'svr': Support Vector Regression
        - 'gradient_boosting': Gradient Boosting Regression
    
    Returns:
    --------
    tuple: (model, intercept, coefficients, r2_score, mse)
    """
    df = pd.read_csv(filename, delimiter=';')
    
    # Use structural weight (total weight minus motor weight)
    X = df[['b', 'S', 'L', 'H']]
    y = df['W'] - df['MotorW']
    
    # Use only basic features to ensure positive correlation
    # Keep original features as they should have positive correlation with weight
    X = X.copy()  # Avoid SettingWithCopyWarning
    
    # Split data for evaluation
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Standardize features for some models
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    if regressionType == 'linear':
        regressionModel = LinearRegression()
        regressionModel.fit(X_train, y_train)
        y_pred = regressionModel.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        return regressionModel, regressionModel.intercept_, regressionModel.coef_, r2, mse

    elif regressionType == 'polynomial':
        # Transform features to polynomial features
        poly_features = PolynomialFeatures(degree=2)
        X_train_poly = poly_features.fit_transform(X_train)
        X_test_poly = poly_features.fit_transform(X_test)
        
        # Fit linear regression on polynomial features
        regressionModel = LinearRegression()
        regressionModel.fit(X_train_poly, y_train)
        y_pred = regressionModel.predict(X_test_poly)
        r2 = r2_score(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        return regressionModel, regressionModel.intercept_, regressionModel.coef_, r2, mse

    elif regressionType == 'ridge':
        regressionModel = Ridge(alpha=1.0)
        regressionModel.fit(X_train_scaled, y_train)
        y_pred = regressionModel.predict(X_test_scaled)
        r2 = r2_score(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        return regressionModel, regressionModel.intercept_, regressionModel.coef_, r2, mse

    elif regressionType == 'lasso':
        regressionModel = Lasso(alpha=0.1)
        regressionModel.fit(X_train_scaled, y_train)
        y_pred = regressionModel.predict(X_test_scaled)
        r2 = r2_score(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        return regressionModel, regressionModel.intercept_, regressionModel.coef_, r2, mse

    elif regressionType == 'random_forest':
        regressionModel = RandomForestRegressor(n_estimators=100, random_state=42)
        regressionModel.fit(X_train, y_train)
        y_pred = regressionModel.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        # Random Forest doesn't have traditional intercept/coef, return feature importances
        return regressionModel, 0, regressionModel.feature_importances_, r2, mse

    elif regressionType == 'svr':
        regressionModel = SVR(kernel='rbf', C=100, gamma=0.1)
        regressionModel.fit(X_train_scaled, y_train)
        y_pred = regressionModel.predict(X_test_scaled)
        r2 = r2_score(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        # SVR doesn't have traditional intercept/coef
        return regressionModel, regressionModel.intercept_[0], None, r2, mse

    elif regressionType == 'gradient_boosting':
        regressionModel = GradientBoostingRegressor(n_estimators=100, random_state=42)
        regressionModel.fit(X_train, y_train)
        y_pred = regressionModel.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        mse = mean_squared_error(y_test, y_pred)
        # Gradient Boosting doesn't have traditional intercept/coef, return feature importances
        return regressionModel, 0, regressionModel.feature_importances_, r2, mse

    else:
        raise ValueError(f"Unknown regression type: {regressionType}")

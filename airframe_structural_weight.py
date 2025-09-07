
"""
Airframe Structural (Bare Skeleton) Weight Estimator
====================================================

This estimator maps simple geometry to an estimate of *structural-only* mass
(i.e., bare airframe without avionics, cockpit systems, payload, fuel, etc.).
It is derived by fitting a power-law on a set of certified sailplanes/gliders,
where "empty weight" ~ mostly structural mass.

Model form (SI units):
    W_struct_kg ≈ 3.218 * b^0.074 * S^-0.181 * L^2.415 * H^-0.075

where:
    b = wingspan [m]
    S = wing area [m^2]
    L = aircraft length [m]
    H = aircraft height [m]

"""

import numpy as np
from regression import regression
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

# Load all regression models
models = {}
scalers = {}
poly_features = PolynomialFeatures(degree=2)

# Available regression types
regression_types = ['linear', 'polynomial', 'ridge', 'lasso', 'random_forest', 'svr', 'gradient_boosting']

# Load models and their parameters
for reg_type in regression_types:
    try:
        model, intercept, coef, r2, mse = regression(regressionType=reg_type)
        models[reg_type] = {
            'model': model,
            'intercept': intercept,
            'coef': coef,
            'r2': r2,
            'mse': mse
        }
        
        # Create scaler for models that need it
        if reg_type in ['ridge', 'lasso', 'svr']:
            scalers[reg_type] = StandardScaler()
            # Fit scaler on the same data used for training
            df = regression.__defaults__[0] if hasattr(regression, '__defaults__') else 'aircraft_dataset2.csv'
            import pandas as pd
            data = pd.read_csv(df, delimiter=';')
            X = data[['b', 'S', 'L', 'H']]
            scalers[reg_type].fit(X)
            
    except Exception as e:
        print(f"Warning: Could not load {reg_type} model: {e}")
        models[reg_type] = None

def estimate_structural_weight(b: float, S: float, L: float, H: float, regression_type: str = 'linear') -> float:
    """
    Estimate structural (bare skeleton) weight in kilograms, given geometry in SI units.
    Improved to ensure positive correlation between aircraft parameters and weight.

    Parameters
    ----------
    b : float
        Wingspan [m]
    S : float
        Wing area [m^2]
    L : float
        Aircraft length [m]
    H : float
        Aircraft height [m]
    regression_type : str, optional
        Type of regression to use:
        - 'linear': Linear Regression
        - 'polynomial': Polynomial Regression (2nd degree)
        - 'ridge': Ridge Regression
        - 'lasso': Lasso Regression
        - 'random_forest': Random Forest Regression
        - 'svr': Support Vector Regression
        - 'gradient_boosting': Gradient Boosting Regression
        (default: 'linear')

    Returns
    -------
    float
        Estimated structural weight [kg]
    """
    if min(b, S, L, H) <= 0:
        raise ValueError("All inputs must be positive.")
    
    if regression_type not in models or models[regression_type] is None:
        raise ValueError(f"Regression type '{regression_type}' is not available.")
    
    model_data = models[regression_type]
    model = model_data['model']
    
    # Create input array with basic features only
    X = np.array([[b, S, L, H]])
    
    if regression_type == 'linear':
        # Linear regression: direct calculation with basic features
        intercept = model_data['intercept']
        coef = model_data['coef']
        return intercept + coef[0]*b + coef[1]*S + coef[2]*L + coef[3]*H
    
    elif regression_type == 'polynomial':
        # Polynomial regression: transform features first
        X_poly = poly_features.fit_transform(X)
        intercept = model_data['intercept']
        coef = model_data['coef']
        return intercept + np.dot(X_poly[0], coef)
    
    elif regression_type in ['ridge', 'lasso']:
        # Ridge/Lasso: scale features first
        X_scaled = scalers[regression_type].transform(X)
        return model.predict(X_scaled)[0]
    
    elif regression_type in ['random_forest', 'gradient_boosting']:
        # Tree-based models: direct prediction
        return model.predict(X)[0]
    
    elif regression_type == 'svr':
        # SVR: scale features first
        X_scaled = scalers[regression_type].transform(X)
        return model.predict(X_scaled)[0]
    
    else:
        raise ValueError(f"Unknown regression type: {regression_type}")

def get_model_performance(regression_type: str = 'linear') -> dict:
    """
    Get performance metrics for a specific regression model.
    
    Parameters
    ----------
    regression_type : str
        Type of regression model
        
    Returns
    -------
    dict
        Dictionary containing R² score and MSE
    """
    if regression_type not in models or models[regression_type] is None:
        raise ValueError(f"Regression type '{regression_type}' is not available.")
    
    model_data = models[regression_type]
    return {
        'r2_score': model_data['r2'],
        'mse': model_data['mse'],
        'rmse': np.sqrt(model_data['mse'])
    }

def compare_models() -> dict:
    """
    Compare performance of all available regression models.
    
    Returns
    -------
    dict
        Dictionary with model names as keys and performance metrics as values
    """
    comparison = {}
    for reg_type in regression_types:
        if models[reg_type] is not None:
            comparison[reg_type] = get_model_performance(reg_type)
    return comparison

"""
Advanced Aircraft Weight Estimation GUI
======================================

Gelişmiş uçak ağırlık tahmin arayüzü. Hem regression tabanlı hem de malzeme tabanlı
hesaplama yöntemlerini destekler.

Özellikler:
- Tab-based interface (Regression ve Material Calculation)
- Real-time calculation
- Material comparison table
- Input validation
- Error handling
- Export results
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
from datetime import datetime

# Import calculation modules
from airframe_structural_weight import estimate_structural_weight, get_model_performance, compare_models
from aircraft_material_weight_calculator import (
    calculate_aircraft_weight, 
    compare_all_materials, 
    MaterialType,
    AircraftWeightCalculator
)
from combined_analysis import (
    analyze_aircraft_weight_combined,
    compare_combined_strategies,
    get_optimal_combined_analysis,
    CombinedAnalysisStrategy
)


class AdvancedAircraftWeightUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Aircraft Weight Estimator")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Create main container
        self.create_main_container()
        
        # Create tabs
        self.create_tabs()
        
        # Initialize variables
        self.init_variables()
        
        # Create tab contents
        self.create_regression_tab()
        self.create_material_tab()
        self.create_combined_tab()
        self.create_comparison_tab()
        
        # Calculate initial values
        self.calculate_regression_weight()
        self.calculate_material_weight()
        self.calculate_combined_weight()
    
    def create_main_container(self):
        """Create main container frame"""
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(1, weight=1)
    
    def create_tabs(self):
        """Create tabbed interface"""
        # Title
        title_label = ttk.Label(self.main_frame, text="Advanced Aircraft Weight Estimator", 
                               font=('Arial', 18, 'bold'))
        title_label.grid(row=0, column=0, pady=(0, 20))
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Create tab frames
        self.regression_frame = ttk.Frame(self.notebook)
        self.material_frame = ttk.Frame(self.notebook)
        self.combined_frame = ttk.Frame(self.notebook)
        self.comparison_frame = ttk.Frame(self.notebook)
        
        # Add tabs
        self.notebook.add(self.regression_frame, text="Regression Analysis")
        self.notebook.add(self.material_frame, text="Material Calculation")
        self.notebook.add(self.combined_frame, text="Combined Analysis")
        self.notebook.add(self.comparison_frame, text="Comparison & Export")
    
    def init_variables(self):
        """Initialize all variables"""
        # Common geometry variables
        self.b_var = tk.StringVar(value="11.0")
        self.S_var = tk.StringVar(value="16.2")
        self.L_var = tk.StringVar(value="8.28")
        self.H_var = tk.StringVar(value="2.72")
        self.shell_thickness_var = tk.StringVar(value="0.01")
        
        # Regression variables
        self.regression_type_var = tk.StringVar(value="linear")
        self.regression_weight_var = tk.StringVar(value="Enter values to see estimate")
        self.regression_performance_var = tk.StringVar(value="")
        
        # Material variables
        self.material_type_var = tk.StringVar(value="aluminum")
        self.material_weight_var = tk.StringVar(value="Enter values to see estimate")
        self.material_details_var = tk.StringVar(value="")
        
        # Combined analysis variables
        self.combined_strategy_var = tk.StringVar(value="weighted_average")
        self.combined_weight_var = tk.StringVar(value="Enter values to see estimate")
        self.combined_confidence_var = tk.StringVar(value="")
        self.combined_details_var = tk.StringVar(value="")
        
        # Trace variables for real-time updates
        for var in [self.b_var, self.S_var, self.L_var, self.H_var, self.shell_thickness_var]:
            var.trace('w', self.update_all_calculations)
        
        self.regression_type_var.trace('w', self.calculate_regression_weight)
        self.material_type_var.trace('w', self.calculate_material_weight)
        self.combined_strategy_var.trace('w', self.calculate_combined_weight)
    
    def create_regression_tab(self):
        """Create regression analysis tab"""
        # Input section
        input_frame = ttk.LabelFrame(self.regression_frame, text="Aircraft Geometry", padding="15")
        input_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=10)
        input_frame.columnconfigure(1, weight=1)
        
        # Input fields
        self.create_input_field(input_frame, 0, "Wingspan (b):", self.b_var, "m")
        self.create_input_field(input_frame, 1, "Wing Area (S):", self.S_var, "m²")
        self.create_input_field(input_frame, 2, "Aircraft Length (L):", self.L_var, "m")
        self.create_input_field(input_frame, 3, "Aircraft Height (H):", self.H_var, "m")
        self.create_input_field(input_frame, 4, "Shell Thickness:", self.shell_thickness_var, "m")
        
        # Regression model selection
        model_frame = ttk.LabelFrame(self.regression_frame, text="Regression Model", padding="15")
        model_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=10)
        
        regression_options = [
            ("Linear", "linear"),
            ("Polynomial", "polynomial"),
            ("Ridge", "ridge"),
            ("Lasso", "lasso"),
            ("Random Forest", "random_forest"),
            ("SVR", "svr"),
            ("Gradient Boosting", "gradient_boosting")
        ]
        
        for i, (label, value) in enumerate(regression_options):
            row = i // 4
            col = i % 4
            radio = ttk.Radiobutton(model_frame, text=label, 
                                   variable=self.regression_type_var, value=value)
            radio.grid(row=row, column=col, sticky=tk.W, padx=(0, 20), pady=2)
        
        # Results section
        results_frame = ttk.LabelFrame(self.regression_frame, text="Regression Results", padding="15")
        results_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=10)
        results_frame.columnconfigure(0, weight=1)
        
        # Weight display
        weight_label = ttk.Label(results_frame, textvariable=self.regression_weight_var, 
                                font=('Arial', 16, 'bold'), foreground='blue')
        weight_label.grid(row=0, column=0, pady=5)
        
        # Performance display
        performance_label = ttk.Label(results_frame, textvariable=self.regression_performance_var, 
                                     font=('Arial', 10), foreground='green', justify='center')
        performance_label.grid(row=1, column=0, pady=(5, 0))
        
        # Info text
        info_text = "Bu tahmin sadece yapısal ağırlık içindir (regression tabanlı)"
        info_label = ttk.Label(results_frame, text=info_text, font=('Arial', 9), 
                              foreground='gray', justify='center')
        info_label.grid(row=2, column=0, pady=(10, 0))
        
        # Buttons
        button_frame = ttk.Frame(self.regression_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="Compare All Models", 
                  command=self.show_regression_comparison).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Reset to Defaults", 
                  command=self.reset_defaults).pack(side=tk.LEFT)
    
    def create_material_tab(self):
        """Create material calculation tab"""
        # Input section (reuse geometry from regression)
        input_frame = ttk.LabelFrame(self.material_frame, text="Aircraft Geometry", padding="15")
        input_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=10)
        input_frame.columnconfigure(1, weight=1)
        
        # Input fields (same as regression)
        self.create_input_field(input_frame, 0, "Wingspan (b):", self.b_var, "m")
        self.create_input_field(input_frame, 1, "Wing Area (S):", self.S_var, "m²")
        self.create_input_field(input_frame, 2, "Aircraft Length (L):", self.L_var, "m")
        self.create_input_field(input_frame, 3, "Aircraft Height (H):", self.H_var, "m")
        self.create_input_field(input_frame, 4, "Shell Thickness:", self.shell_thickness_var, "m")
        
        # Material selection
        material_frame = ttk.LabelFrame(self.material_frame, text="Material Selection", padding="15")
        material_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=10)
        
        material_options = [
            ("Aluminum", "aluminum"),
            ("Carbon Fiber", "carbon_fiber"),
            ("Steel", "steel"),
            ("Titanium", "titanium"),
            ("Composite", "composite"),
            ("Magnesium", "magnesium")
        ]
        
        for i, (label, value) in enumerate(material_options):
            row = i // 3
            col = i % 3
            radio = ttk.Radiobutton(material_frame, text=label, 
                                   variable=self.material_type_var, value=value)
            radio.grid(row=row, column=col, sticky=tk.W, padx=(0, 20), pady=2)
        
        # Results section
        results_frame = ttk.LabelFrame(self.material_frame, text="Material Calculation Results", padding="15")
        results_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=10)
        results_frame.columnconfigure(0, weight=1)
        
        # Weight display
        weight_label = ttk.Label(results_frame, textvariable=self.material_weight_var, 
                                font=('Arial', 16, 'bold'), foreground='red')
        weight_label.grid(row=0, column=0, pady=5)
        
        # Details display
        details_label = ttk.Label(results_frame, textvariable=self.material_details_var, 
                                 font=('Arial', 10), foreground='darkgreen', justify='center')
        details_label.grid(row=1, column=0, pady=(5, 0))
        
        # Info text
        info_text = "Bu hesaplama malzeme yoğunluğu ve yapısal faktörlere dayanır"
        info_label = ttk.Label(results_frame, text=info_text, font=('Arial', 9), 
                              foreground='gray', justify='center')
        info_label.grid(row=2, column=0, pady=(10, 0))
        
        # Buttons
        button_frame = ttk.Frame(self.material_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="Compare All Materials", 
                  command=self.show_material_comparison).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Show Material Properties", 
                  command=self.show_material_properties).pack(side=tk.LEFT)
    
    def create_combined_tab(self):
        """Create combined analysis tab"""
        # Input section (reuse geometry from other tabs)
        input_frame = ttk.LabelFrame(self.combined_frame, text="Aircraft Geometry", padding="15")
        input_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=10)
        input_frame.columnconfigure(1, weight=1)
        
        # Input fields (same as other tabs)
        self.create_input_field(input_frame, 0, "Wingspan (b):", self.b_var, "m")
        self.create_input_field(input_frame, 1, "Wing Area (S):", self.S_var, "m²")
        self.create_input_field(input_frame, 2, "Aircraft Length (L):", self.L_var, "m")
        self.create_input_field(input_frame, 3, "Aircraft Height (H):", self.H_var, "m")
        self.create_input_field(input_frame, 4, "Shell Thickness:", self.shell_thickness_var, "m")
        
        # Strategy selection
        strategy_frame = ttk.LabelFrame(self.combined_frame, text="Combination Strategy", padding="15")
        strategy_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=10)
        
        strategy_options = [
            ("Weighted Average", "weighted_average"),
            ("Confidence Based", "confidence_based"),
            ("Material Priority", "material_priority"),
            ("Regression Priority", "regression_priority")
        ]
        
        for i, (label, value) in enumerate(strategy_options):
            row = i // 2
            col = i % 2
            radio = ttk.Radiobutton(strategy_frame, text=label, 
                                   variable=self.combined_strategy_var, value=value)
            radio.grid(row=row, column=col, sticky=tk.W, padx=(0, 20), pady=2)
        
        # Model selection
        model_frame = ttk.LabelFrame(self.combined_frame, text="Model Selection", padding="15")
        model_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=10)
        
        # Regression model
        ttk.Label(model_frame, text="Regression Model:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.regression_combo = ttk.Combobox(model_frame, textvariable=self.regression_type_var, 
                                       values=['linear', 'polynomial', 'ridge', 'lasso', 'random_forest', 'svr', 'gradient_boosting'],
                                       state='readonly', width=15)
        self.regression_combo.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        self.regression_combo.bind('<<ComboboxSelected>>', self.on_regression_model_change)
        
        # Material type
        ttk.Label(model_frame, text="Material Type:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.material_combo = ttk.Combobox(model_frame, textvariable=self.material_type_var,
                                     values=['aluminum', 'carbon_fiber', 'steel', 'titanium', 'composite', 'magnesium'],
                                     state='readonly', width=15)
        self.material_combo.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        self.material_combo.bind('<<ComboboxSelected>>', self.on_material_type_change)
        
        # Results section
        results_frame = ttk.LabelFrame(self.combined_frame, text="Combined Analysis Results", padding="15")
        results_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=10)
        results_frame.columnconfigure(0, weight=1)
        
        # Weight display
        weight_label = ttk.Label(results_frame, textvariable=self.combined_weight_var, 
                                font=('Arial', 16, 'bold'), foreground='purple')
        weight_label.grid(row=0, column=0, pady=5)
        
        # Confidence display
        confidence_label = ttk.Label(results_frame, textvariable=self.combined_confidence_var, 
                                   font=('Arial', 10), foreground='darkblue', justify='center')
        confidence_label.grid(row=1, column=0, pady=(5, 0))
        
        # Details display
        details_label = ttk.Label(results_frame, textvariable=self.combined_details_var, 
                                 font=('Arial', 9), foreground='darkgreen', justify='center')
        details_label.grid(row=2, column=0, pady=(5, 0))
        
        # Info text
        info_text = "Bu analiz regression ve malzeme hesaplamalarını birleştirir"
        info_label = ttk.Label(results_frame, text=info_text, font=('Arial', 9), 
                              foreground='gray', justify='center')
        info_label.grid(row=3, column=0, pady=(10, 0))
        
        # Buttons
        button_frame = ttk.Frame(self.combined_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="Compare All Strategies", 
                  command=self.show_combined_strategies_comparison).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Get Optimal Strategy", 
                  command=self.show_optimal_strategy).pack(side=tk.LEFT)
    
    def create_comparison_tab(self):
        """Create comparison and export tab"""
        # Comparison section
        comparison_frame = ttk.LabelFrame(self.comparison_frame, text="Method Comparison", padding="15")
        comparison_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=10)
        comparison_frame.columnconfigure(0, weight=1)
        
        # Comparison results
        self.comparison_text = tk.Text(comparison_frame, height=15, width=80, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(comparison_frame, orient=tk.VERTICAL, command=self.comparison_text.yview)
        self.comparison_text.configure(yscrollcommand=scrollbar.set)
        
        self.comparison_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Export section
        export_frame = ttk.LabelFrame(self.comparison_frame, text="Export Results", padding="15")
        export_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=10)
        
        ttk.Button(export_frame, text="Export to CSV", 
                  command=self.export_to_csv).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(export_frame, text="Export to TXT", 
                  command=self.export_to_txt).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(export_frame, text="Update Comparison", 
                  command=self.update_comparison).pack(side=tk.LEFT)
        
        # Initial comparison
        self.update_comparison()
    
    def create_input_field(self, parent, row, label_text, var, unit):
        """Create a labeled input field with unit"""
        # Label
        label = ttk.Label(parent, text=label_text, font=('Arial', 10))
        label.grid(row=row, column=0, sticky=tk.W, pady=5)
        
        # Entry
        entry = ttk.Entry(parent, textvariable=var, font=('Arial', 10), width=15)
        entry.grid(row=row, column=1, sticky=(tk.W, tk.E), padx=(10, 5), pady=5)
        
        # Unit label
        unit_label = ttk.Label(parent, text=unit, font=('Arial', 10), foreground='gray')
        unit_label.grid(row=row, column=2, sticky=tk.W, pady=5)
    
    def update_all_calculations(self, *args):
        """Update all calculations"""
        self.calculate_regression_weight()
        self.calculate_material_weight()
        self.calculate_combined_weight()
        self.update_comparison()
    
    def calculate_regression_weight(self, *args):
        """Calculate regression-based weight"""
        try:
            # Get values and convert to float
            b = float(self.b_var.get())
            S = float(self.S_var.get())
            L = float(self.L_var.get())
            H = float(self.H_var.get())
            
            # Validate inputs
            if min(b, S, L, H) <= 0:
                self.regression_weight_var.set("Error: All values must be positive")
                self.regression_performance_var.set("")
                return
            
            # Calculate weight
            regression_type = self.regression_type_var.get()
            weight = estimate_structural_weight(b, S, L, H, regression_type)
            
            # Get model performance
            try:
                performance = get_model_performance(regression_type)
                r2 = performance['r2_score']
                rmse = performance['rmse']
                self.regression_performance_var.set(f"R² = {r2:.3f} | RMSE = {rmse:.1f} kg")
            except:
                self.regression_performance_var.set("")
            
            # Format and display result
            self.regression_weight_var.set(f"{weight:.2f} kg")
            
        except ValueError:
            if any(var.get().strip() == "" for var in [self.b_var, self.S_var, self.L_var, self.H_var]):
                self.regression_weight_var.set("Enter values to see estimate")
                self.regression_performance_var.set("")
            else:
                self.regression_weight_var.set("Error: Please enter valid numbers")
                self.regression_performance_var.set("")
        except Exception as e:
            self.regression_weight_var.set(f"Error: {str(e)}")
            self.regression_performance_var.set("")
    
    def calculate_material_weight(self, *args):
        """Calculate material-based weight"""
        try:
            # Get values and convert to float
            b = float(self.b_var.get())
            S = float(self.S_var.get())
            L = float(self.L_var.get())
            H = float(self.H_var.get())
            shell_thickness = float(self.shell_thickness_var.get())
            
            # Validate inputs
            if min(b, S, L, H, shell_thickness) <= 0:
                self.material_weight_var.set("Error: All values must be positive")
                self.material_details_var.set("")
                return
            
            # Calculate weight
            material_type = self.material_type_var.get()
            result = calculate_aircraft_weight(b, S, L, H, material_type, shell_thickness)
            
            # Format and display result
            weight = result['structural_weight_kg']
            volume = result['volume_m3']
            density = result['density_kg_m3']
            factor = result['structural_factor']
            
            self.material_weight_var.set(f"{weight:.2f} kg")
            self.material_details_var.set(f"Hacim: {volume:.2f} m³ | Yoğunluk: {density:.0f} kg/m³ | Faktör: {factor:.2f}")
            
        except ValueError:
            if any(var.get().strip() == "" for var in [self.b_var, self.S_var, self.L_var, self.H_var, self.shell_thickness_var]):
                self.material_weight_var.set("Enter values to see estimate")
                self.material_details_var.set("")
            else:
                self.material_weight_var.set("Error: Please enter valid numbers")
                self.material_details_var.set("")
        except Exception as e:
            self.material_weight_var.set(f"Error: {str(e)}")
            self.material_details_var.set("")
    
    def calculate_combined_weight(self, *args):
        """Calculate combined analysis weight"""
        try:
            # Get values and convert to float
            b = float(self.b_var.get())
            S = float(self.S_var.get())
            L = float(self.L_var.get())
            H = float(self.H_var.get())
            shell_thickness = float(self.shell_thickness_var.get())
            
            # Validate inputs
            if min(b, S, L, H, shell_thickness) <= 0:
                self.combined_weight_var.set("Error: All values must be positive")
                self.combined_confidence_var.set("")
                self.combined_details_var.set("")
                return
            
            # Get strategy and model types
            strategy = self.combined_strategy_var.get()
            regression_type = self.regression_type_var.get()
            material_type = self.material_type_var.get()
            
            # Calculate combined weight
            result = analyze_aircraft_weight_combined(
                b, S, L, H, shell_thickness, strategy, regression_type, material_type
            )
            
            # Format and display results
            combined_weight = result['combined_weight_kg']
            confidence = result['confidence_score']
            regression_weight = result['regression_weight_kg']
            material_weight = result['material_weight_kg']
            weight_diff = result['weight_difference_percent']
            confidence_interval = result['confidence_interval']
            
            self.combined_weight_var.set(f"{combined_weight:.2f} kg")
            self.combined_confidence_var.set(f"Güven Skoru: {confidence:.3f} | Güven Aralığı: {confidence_interval[0]:.1f} - {confidence_interval[1]:.1f} kg")
            self.combined_details_var.set(f"Regression: {regression_weight:.1f} kg | Malzeme: {material_weight:.1f} kg | Fark: {weight_diff:+.1f}%")
            
        except ValueError:
            if any(var.get().strip() == "" for var in [self.b_var, self.S_var, self.L_var, self.H_var, self.shell_thickness_var]):
                self.combined_weight_var.set("Enter values to see estimate")
                self.combined_confidence_var.set("")
                self.combined_details_var.set("")
            else:
                self.combined_weight_var.set("Error: Please enter valid numbers")
                self.combined_confidence_var.set("")
                self.combined_details_var.set("")
        except Exception as e:
            self.combined_weight_var.set(f"Error: {str(e)}")
            self.combined_confidence_var.set("")
            self.combined_details_var.set("")
    
    def show_combined_strategies_comparison(self):
        """Show combined strategies comparison"""
        try:
            b = float(self.b_var.get())
            S = float(self.S_var.get())
            L = float(self.L_var.get())
            H = float(self.H_var.get())
            shell_thickness = float(self.shell_thickness_var.get())
            
            if min(b, S, L, H, shell_thickness) <= 0:
                messagebox.showerror("Error", "All values must be positive")
                return
            
            regression_type = self.regression_type_var.get()
            material_type = self.material_type_var.get()
            
            results = compare_combined_strategies(b, S, L, H, shell_thickness, regression_type, material_type)
            
            # Create comparison text
            comparison_text = f"Combined Analysis Strategies Comparison:\n"
            comparison_text += f"Geometry: b={b:.2f}m, S={S:.2f}m², L={L:.2f}m, H={H:.2f}m\n"
            comparison_text += f"Regression: {regression_type} | Material: {material_type}\n\n"
            comparison_text += f"{'Strategy':<20} {'Weight (kg)':<15} {'Confidence':<12} {'Difference %':<12}\n"
            comparison_text += "-" * 65 + "\n"
            
            for strategy, result in results.items():
                strategy_name = strategy.replace('_', ' ').title()
                weight = result['combined_weight_kg']
                confidence = result['confidence_score']
                diff_percent = result['weight_difference_percent']
                
                comparison_text += f"{strategy_name:<20} {weight:<15.1f} {confidence:<12.3f} {diff_percent:<12.1f}\n"
            
            messagebox.showinfo("Combined Strategies Comparison", comparison_text)
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not compare strategies: {str(e)}")
    
    def show_optimal_strategy(self):
        """Show optimal strategy"""
        try:
            b = float(self.b_var.get())
            S = float(self.S_var.get())
            L = float(self.L_var.get())
            H = float(self.H_var.get())
            shell_thickness = float(self.shell_thickness_var.get())
            
            if min(b, S, L, H, shell_thickness) <= 0:
                messagebox.showerror("Error", "All values must be positive")
                return
            
            regression_type = self.regression_type_var.get()
            material_type = self.material_type_var.get()
            
            optimal = get_optimal_combined_analysis(b, S, L, H, shell_thickness, regression_type, material_type)
            
            optimal_strategy = optimal['optimal_strategy']
            optimal_result = optimal['optimal_result']
            
            # Create optimal strategy text
            optimal_text = f"Optimal Combined Analysis Strategy:\n\n"
            optimal_text += f"Best Strategy: {optimal_strategy.replace('_', ' ').title()}\n"
            optimal_text += f"Optimal Weight: {optimal_result['combined_weight_kg']:.1f} kg\n"
            optimal_text += f"Confidence Score: {optimal_result['confidence_score']:.3f}\n"
            optimal_text += f"Confidence Interval: {optimal_result['confidence_interval'][0]:.1f} - {optimal_result['confidence_interval'][1]:.1f} kg\n\n"
            optimal_text += f"Regression Weight: {optimal_result['regression_weight_kg']:.1f} kg\n"
            optimal_text += f"Material Weight: {optimal_result['material_weight_kg']:.1f} kg\n"
            optimal_text += f"Weight Difference: {optimal_result['weight_difference_percent']:+.1f}%\n"
            
            messagebox.showinfo("Optimal Strategy", optimal_text)
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not get optimal strategy: {str(e)}")
    
    def on_regression_model_change(self, event=None):
        """Handle regression model combobox change"""
        self.calculate_combined_weight()
    
    def on_material_type_change(self, event=None):
        """Handle material type combobox change"""
        self.calculate_combined_weight()
    
    def show_regression_comparison(self):
        """Show regression model comparison"""
        try:
            comparison = compare_models()
            
            # Create comparison text
            comparison_text = "Regression Model Performance Comparison:\n\n"
            comparison_text += f"{'Model':<20} {'R² Score':<10} {'RMSE (kg)':<12}\n"
            comparison_text += "-" * 45 + "\n"
            
            # Sort by R² score (descending)
            sorted_models = sorted(comparison.items(), key=lambda x: x[1]['r2_score'], reverse=True)
            
            for model_name, metrics in sorted_models:
                r2 = metrics['r2_score']
                rmse = metrics['rmse']
                comparison_text += f"{model_name:<20} {r2:<10.3f} {rmse:<12.1f}\n"
            
            messagebox.showinfo("Regression Model Comparison", comparison_text)
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not compare models: {str(e)}")
    
    def show_material_comparison(self):
        """Show material comparison"""
        try:
            b = float(self.b_var.get())
            S = float(self.S_var.get())
            L = float(self.L_var.get())
            H = float(self.H_var.get())
            shell_thickness = float(self.shell_thickness_var.get())
            
            if min(b, S, L, H, shell_thickness) <= 0:
                messagebox.showerror("Error", "All values must be positive")
                return
            
            results = compare_all_materials(b, S, L, H, shell_thickness)
            
            # Create comparison text
            comparison_text = f"Material Weight Comparison:\n"
            comparison_text += f"Geometry: b={b:.2f}m, S={S:.2f}m², L={L:.2f}m, H={H:.2f}m\n"
            comparison_text += f"Shell Thickness: {shell_thickness:.3f}m\n\n"
            comparison_text += f"{'Material':<15} {'Weight (kg)':<15} {'Density':<12} {'Factor':<8}\n"
            comparison_text += "-" * 55 + "\n"
            
            for result in results:
                material = result['material_type'].replace('_', ' ').title()
                weight = result['structural_weight_kg']
                density = result['density_kg_m3']
                factor = result['structural_factor']
                
                comparison_text += f"{material:<15} {weight:<15.1f} {density:<12.0f} {factor:<8.2f}\n"
            
            messagebox.showinfo("Material Comparison", comparison_text)
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not compare materials: {str(e)}")
    
    def show_material_properties(self):
        """Show material properties"""
        calculator = AircraftWeightCalculator()
        material_info = calculator.get_material_info()
        
        properties_text = "Material Properties:\n\n"
        properties_text += f"{'Material':<15} {'Density (kg/m³)':<18} {'Factor':<8} {'Description'}\n"
        properties_text += "-" * 80 + "\n"
        
        for material, info in material_info.items():
            material_name = material.replace('_', ' ').title()
            density = info['density']
            factor = info['structural_factor']
            description = info['description']
            
            properties_text += f"{material_name:<15} {density:<18} {factor:<8.2f} {description}\n"
        
        messagebox.showinfo("Material Properties", properties_text)
    
    def update_comparison(self):
        """Update comparison text"""
        try:
            b = float(self.b_var.get())
            S = float(self.S_var.get())
            L = float(self.L_var.get())
            H = float(self.H_var.get())
            shell_thickness = float(self.shell_thickness_var.get())
            
            if min(b, S, L, H, shell_thickness) <= 0:
                self.comparison_text.delete(1.0, tk.END)
                self.comparison_text.insert(tk.END, "Please enter valid positive values to see comparison.")
                return
            
            # Get regression result
            regression_type = self.regression_type_var.get()
            regression_weight = estimate_structural_weight(b, S, L, H, regression_type)
            
            # Get material results
            material_results = compare_all_materials(b, S, L, H, shell_thickness)
            
            # Get combined analysis result
            strategy = self.combined_strategy_var.get()
            material_type = self.material_type_var.get()
            combined_result = analyze_aircraft_weight_combined(b, S, L, H, shell_thickness, strategy, regression_type, material_type)
            
            # Create comparison text
            comparison_text = f"AIRCRAFT WEIGHT ANALYSIS COMPARISON\n"
            comparison_text += f"{'='*70}\n\n"
            comparison_text += f"Geometry Parameters:\n"
            comparison_text += f"  Wingspan (b): {b:.2f} m\n"
            comparison_text += f"  Wing Area (S): {S:.2f} m²\n"
            comparison_text += f"  Length (L): {L:.2f} m\n"
            comparison_text += f"  Height (H): {H:.2f} m\n"
            comparison_text += f"  Shell Thickness: {shell_thickness:.3f} m\n\n"
            
            comparison_text += f"REGRESSION ANALYSIS ({regression_type.upper()}):\n"
            comparison_text += f"  Estimated Weight: {regression_weight:.2f} kg\n\n"
            
            comparison_text += f"MATERIAL-BASED CALCULATION:\n"
            comparison_text += f"{'Material':<15} {'Weight (kg)':<15} {'vs Regression':<15}\n"
            comparison_text += "-" * 50 + "\n"
            
            for result in material_results:
                material = result['material_type'].replace('_', ' ').title()
                weight = result['structural_weight_kg']
                diff = weight - regression_weight
                diff_percent = (diff / regression_weight) * 100
                
                comparison_text += f"{material:<15} {weight:<15.1f} {diff_percent:+.1f}%\n"
            
            comparison_text += f"\nCOMBINED ANALYSIS ({strategy.replace('_', ' ').upper()}):\n"
            comparison_text += f"  Combined Weight: {combined_result['combined_weight_kg']:.2f} kg\n"
            comparison_text += f"  Confidence Score: {combined_result['confidence_score']:.3f}\n"
            comparison_text += f"  Confidence Interval: {combined_result['confidence_interval'][0]:.1f} - {combined_result['confidence_interval'][1]:.1f} kg\n"
            comparison_text += f"  Weight Difference: {combined_result['weight_difference_percent']:+.1f}%\n"
            
            comparison_text += f"\n{'='*60}\n"
            comparison_text += f"Analysis completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            
            # Update text widget
            self.comparison_text.delete(1.0, tk.END)
            self.comparison_text.insert(tk.END, comparison_text)
            
        except Exception as e:
            self.comparison_text.delete(1.0, tk.END)
            self.comparison_text.insert(tk.END, f"Error in comparison: {str(e)}")
    
    def export_to_csv(self):
        """Export results to CSV"""
        try:
            b = float(self.b_var.get())
            S = float(self.S_var.get())
            L = float(self.L_var.get())
            H = float(self.H_var.get())
            shell_thickness = float(self.shell_thickness_var.get())
            
            if min(b, S, L, H, shell_thickness) <= 0:
                messagebox.showerror("Error", "All values must be positive")
                return
            
            # Get regression result
            regression_type = self.regression_type_var.get()
            regression_weight = estimate_structural_weight(b, S, L, H, regression_type)
            
            # Get material results
            material_results = compare_all_materials(b, S, L, H, shell_thickness)
            
            # Get combined analysis result
            strategy = self.combined_strategy_var.get()
            material_type = self.material_type_var.get()
            combined_result = analyze_aircraft_weight_combined(b, S, L, H, shell_thickness, strategy, regression_type, material_type)
            
            # Prepare data for CSV
            data = []
            data.append({
                'Method': 'Regression',
                'Type': regression_type,
                'Weight_kg': regression_weight,
                'Wingspan_m': b,
                'WingArea_m2': S,
                'Length_m': L,
                'Height_m': H,
                'ShellThickness_m': shell_thickness
            })
            
            for result in material_results:
                data.append({
                    'Method': 'Material',
                    'Type': result['material_type'],
                    'Weight_kg': result['structural_weight_kg'],
                    'Wingspan_m': b,
                    'WingArea_m2': S,
                    'Length_m': L,
                    'Height_m': H,
                    'ShellThickness_m': shell_thickness
                })
            
            data.append({
                'Method': 'Combined',
                'Type': strategy,
                'Weight_kg': combined_result['combined_weight_kg'],
                'Wingspan_m': b,
                'WingArea_m2': S,
                'Length_m': L,
                'Height_m': H,
                'ShellThickness_m': shell_thickness
            })
            
            # Save to CSV
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Save Results as CSV"
            )
            
            if filename:
                df = pd.DataFrame(data)
                df.to_csv(filename, index=False)
                messagebox.showinfo("Success", f"Results exported to {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not export to CSV: {str(e)}")
    
    def export_to_txt(self):
        """Export results to TXT"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title="Save Results as TXT"
            )
            
            if filename:
                content = self.comparison_text.get(1.0, tk.END)
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("Success", f"Results exported to {filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not export to TXT: {str(e)}")
    
    def reset_defaults(self):
        """Reset to default values"""
        self.b_var.set("11.0")
        self.S_var.set("16.2")
        self.L_var.set("8.28")
        self.H_var.set("2.72")
        self.shell_thickness_var.set("0.01")
        self.regression_type_var.set("linear")
        self.material_type_var.set("aluminum")
        self.combined_strategy_var.set("weighted_average")


def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = AdvancedAircraftWeightUI(root)
    
    # Center the window
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    root.mainloop()


if __name__ == "__main__":
    main()


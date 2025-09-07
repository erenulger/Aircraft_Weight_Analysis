"""
Combined Aircraft Weight Analysis
=================================

Bu modül, regression tabanlı ve malzeme tabanlı analizleri birleştirerek
daha doğru ve güvenilir uçak ağırlık tahminleri yapar.

Özellikler:
- Regression ve malzeme analizlerini birleştirir
- Ağırlıklı ortalama hesaplar
- Güven aralığı sağlar
- Farklı birleştirme stratejileri sunar
"""

from typing import Dict, List, Tuple
from airframe_structural_weight import estimate_structural_weight, get_model_performance
from aircraft_material_weight_calculator import calculate_aircraft_weight, compare_all_materials


class CombinedAnalysisStrategy:
    """Birleştirme stratejileri enum"""
    WEIGHTED_AVERAGE = "weighted_average"
    CONFIDENCE_BASED = "confidence_based"
    MATERIAL_PRIORITY = "material_priority"
    REGRESSION_PRIORITY = "regression_priority"


class CombinedAircraftWeightAnalyzer:
    """Birleşik uçak ağırlık analiz sınıfı"""
    
    def __init__(self):
        self.regression_models = ['linear', 'polynomial', 'ridge', 'lasso', 'random_forest', 'svr', 'gradient_boosting']
        self.material_types = ['aluminum', 'carbon_fiber', 'steel', 'titanium', 'composite', 'magnesium']
    
    def analyze_combined_weight(self, b: float, S: float, L: float, H: float, 
                              shell_thickness: float = 0.01,
                              strategy: str = CombinedAnalysisStrategy.WEIGHTED_AVERAGE,
                              regression_type: str = 'linear',
                              material_type: str = 'aluminum') -> Dict[str, any]:
        """
        Birleşik ağırlık analizi yap
        
        Parameters:
        -----------
        b : float
            Kanat açıklığı [m]
        S : float
            Kanat alanı [m²]
        L : float
            Uçak uzunluğu [m]
        H : float
            Uçak yüksekliği [m]
        shell_thickness : float
            Kabuk kalınlığı [m]
        strategy : str
            Birleştirme stratejisi
        regression_type : str
            Regression model türü
        material_type : str
            Malzeme türü
            
        Returns:
        --------
        Dict[str, any]
            Birleşik analiz sonuçları
        """
        # Regression analizi
        regression_weight = estimate_structural_weight(b, S, L, H, regression_type)
        regression_performance = get_model_performance(regression_type)
        
        # Malzeme analizi
        material_result = calculate_aircraft_weight(b, S, L, H, material_type, shell_thickness)
        material_weight = material_result['structural_weight_kg']
        
        # Birleştirme stratejisine göre hesaplama
        if strategy == CombinedAnalysisStrategy.WEIGHTED_AVERAGE:
            combined_weight, confidence = self._weighted_average_strategy(
                regression_weight, material_weight, regression_performance
            )
        elif strategy == CombinedAnalysisStrategy.CONFIDENCE_BASED:
            combined_weight, confidence = self._confidence_based_strategy(
                regression_weight, material_weight, regression_performance
            )
        elif strategy == CombinedAnalysisStrategy.MATERIAL_PRIORITY:
            combined_weight, confidence = self._material_priority_strategy(
                regression_weight, material_weight, regression_performance
            )
        elif strategy == CombinedAnalysisStrategy.REGRESSION_PRIORITY:
            combined_weight, confidence = self._regression_priority_strategy(
                regression_weight, material_weight, regression_performance
            )
        else:
            raise ValueError(f"Bilinmeyen strateji: {strategy}")
        
        # Güven aralığı hesaplama
        weight_diff = abs(regression_weight - material_weight)
        confidence_interval = self._calculate_confidence_interval(
            combined_weight, weight_diff, confidence
        )
        
        return {
            'combined_weight_kg': combined_weight,
            'regression_weight_kg': regression_weight,
            'material_weight_kg': material_weight,
            'weight_difference_kg': weight_diff,
            'weight_difference_percent': (weight_diff / combined_weight) * 100,
            'confidence_score': confidence,
            'confidence_interval': confidence_interval,
            'strategy_used': strategy,
            'regression_type': regression_type,
            'material_type': material_type,
            'regression_performance': regression_performance,
            'material_details': material_result
        }
    
    def _weighted_average_strategy(self, regression_weight: float, material_weight: float, 
                                 regression_performance: Dict) -> Tuple[float, float]:
        """Ağırlıklı ortalama stratejisi"""
        # Eğer regression negatif ise, sadece malzeme analizini kullan
        if regression_weight < 0:
            return material_weight, 0.7
        
        # R² skoruna göre ağırlık belirle
        r2_score = max(0, min(1, regression_performance['r2_score']))  # 0-1 arasında sınırla
        regression_weight_factor = r2_score
        material_weight_factor = 1 - r2_score
        
        # Normalize et
        total_factor = regression_weight_factor + material_weight_factor
        regression_weight_factor /= total_factor
        material_weight_factor /= total_factor
        
        combined_weight = (regression_weight * regression_weight_factor + 
                          material_weight * material_weight_factor)
        
        confidence = (regression_weight_factor * r2_score + 
                     material_weight_factor * 0.8)  # Malzeme analizi için sabit güven
        
        return combined_weight, confidence
    
    def _confidence_based_strategy(self, regression_weight: float, material_weight: float, 
                                 regression_performance: Dict) -> Tuple[float, float]:
        """Güven tabanlı strateji"""
        # Eğer regression negatif ise, sadece malzeme analizini kullan
        if regression_weight < 0:
            return material_weight, 0.7
        
        r2_score = max(0, min(1, regression_performance['r2_score']))  # 0-1 arasında sınırla
        rmse = regression_performance['rmse']
        
        # Regression güveni
        regression_confidence = r2_score * (1 - min(1, rmse / 1000))  # RMSE'yi normalize et
        
        # Malzeme güveni (sabit)
        material_confidence = 0.75
        
        # Daha yüksek güveni olan yöntemi tercih et
        if regression_confidence > material_confidence:
            combined_weight = regression_weight
            confidence = regression_confidence
        else:
            combined_weight = material_weight
            confidence = material_confidence
        
        return combined_weight, confidence
    
    def _material_priority_strategy(self, regression_weight: float, material_weight: float, 
                                  regression_performance: Dict) -> Tuple[float, float]:
        """Malzeme öncelikli strateji"""
        # Eğer regression negatif ise, sadece malzeme analizini kullan
        if regression_weight < 0:
            return material_weight, 0.8
        
        # Malzeme analizini %70, regression'ı %30 ağırlıkla birleştir
        combined_weight = material_weight * 0.7 + regression_weight * 0.3
        confidence = 0.8  # Malzeme analizi güveni
        
        return combined_weight, confidence
    
    def _regression_priority_strategy(self, regression_weight: float, material_weight: float, 
                                    regression_performance: Dict) -> Tuple[float, float]:
        """Regression öncelikli strateji"""
        # Eğer regression negatif ise, sadece malzeme analizini kullan
        if regression_weight < 0:
            return material_weight, 0.7
        
        # Regression'ı %70, malzeme analizini %30 ağırlıkla birleştir
        r2_score = max(0, min(1, regression_performance['r2_score']))  # 0-1 arasında sınırla
        combined_weight = regression_weight * 0.7 + material_weight * 0.3
        confidence = r2_score * 0.9  # Regression güveni
        
        return combined_weight, confidence
    
    def _calculate_confidence_interval(self, weight: float, weight_diff: float, 
                                     confidence: float) -> Tuple[float, float]:
        """Güven aralığı hesapla"""
        # Güven aralığı = ağırlık farkının yarısı * (1 - güven skoru)
        margin = (weight_diff / 2) * (1 - confidence)
        lower_bound = weight - margin
        upper_bound = weight + margin
        
        return (lower_bound, upper_bound)
    
    def compare_all_strategies(self, b: float, S: float, L: float, H: float, 
                             shell_thickness: float = 0.01,
                             regression_type: str = 'linear',
                             material_type: str = 'aluminum') -> Dict[str, Dict]:
        """Tüm stratejileri karşılaştır"""
        strategies = [
            CombinedAnalysisStrategy.WEIGHTED_AVERAGE,
            CombinedAnalysisStrategy.CONFIDENCE_BASED,
            CombinedAnalysisStrategy.MATERIAL_PRIORITY,
            CombinedAnalysisStrategy.REGRESSION_PRIORITY
        ]
        
        results = {}
        for strategy in strategies:
            results[strategy] = self.analyze_combined_weight(
                b, S, L, H, shell_thickness, strategy, regression_type, material_type
            )
        
        return results
    
    def get_optimal_strategy(self, b: float, S: float, L: float, H: float, 
                           shell_thickness: float = 0.01,
                           regression_type: str = 'linear',
                           material_type: str = 'aluminum') -> Dict[str, any]:
        """En optimal stratejiyi belirle"""
        all_results = self.compare_all_strategies(b, S, L, H, shell_thickness, regression_type, material_type)
        
        # En yüksek güven skoruna sahip stratejiyi seç
        best_strategy = max(all_results.keys(), 
                          key=lambda s: all_results[s]['confidence_score'])
        
        return {
            'optimal_strategy': best_strategy,
            'optimal_result': all_results[best_strategy],
            'all_results': all_results
        }


def analyze_aircraft_weight_combined(b: float, S: float, L: float, H: float, 
                                   shell_thickness: float = 0.01,
                                   strategy: str = CombinedAnalysisStrategy.WEIGHTED_AVERAGE,
                                   regression_type: str = 'linear',
                                   material_type: str = 'aluminum') -> Dict[str, any]:
    """
    Ana birleşik analiz fonksiyonu
    
    Parameters:
    -----------
    b : float
        Kanat açıklığı [m]
    S : float
        Kanat alanı [m²]
    L : float
        Uçak uzunluğu [m]
    H : float
        Uçak yüksekliği [m]
    shell_thickness : float
        Kabuk kalınlığı [m]
    strategy : str
        Birleştirme stratejisi
    regression_type : str
        Regression model türü
    material_type : str
        Malzeme türü
        
    Returns:
    --------
    Dict[str, any]
        Birleşik analiz sonuçları
    """
    analyzer = CombinedAircraftWeightAnalyzer()
    return analyzer.analyze_combined_weight(b, S, L, H, shell_thickness, strategy, regression_type, material_type)


def compare_combined_strategies(b: float, S: float, L: float, H: float, 
                              shell_thickness: float = 0.01,
                              regression_type: str = 'linear',
                              material_type: str = 'aluminum') -> Dict[str, Dict]:
    """Tüm birleştirme stratejilerini karşılaştır"""
    analyzer = CombinedAircraftWeightAnalyzer()
    return analyzer.compare_all_strategies(b, S, L, H, shell_thickness, regression_type, material_type)


def get_optimal_combined_analysis(b: float, S: float, L: float, H: float, 
                                shell_thickness: float = 0.01,
                                regression_type: str = 'linear',
                                material_type: str = 'aluminum') -> Dict[str, any]:
    """En optimal birleşik analizi al"""
    analyzer = CombinedAircraftWeightAnalyzer()
    return analyzer.get_optimal_strategy(b, S, L, H, shell_thickness, regression_type, material_type)

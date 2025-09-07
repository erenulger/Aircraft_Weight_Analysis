"""
Aircraft Material-Based Weight Calculator
=========================================

Bu tool, uçak geometrik parametrelerini (kanat açıklığı, kanat alanı, uzunluk, yükseklik) 
ve kullanılan malzeme türünü alarak uçağın gövde/iskelet ağırlığını hesaplar.

Malzeme türleri:
- Alüminyum (Al): Hafif, yaygın kullanım
- Karbon Fiber (CF): Çok hafif, yüksek mukavemet
- Çelik (Steel): Ağır, yüksek mukavemet
- Titanyum (Ti): Hafif, yüksek mukavemet, pahalı
- Kompozit (Composite): Orta ağırlık, yüksek mukavemet
- Magnezyum (Mg): Çok hafif, düşük mukavemet

Hesaplama yöntemi:
1. Geometrik parametrelerden hacim hesaplama
2. Malzeme yoğunluğu ile çarpma
3. Yapısal faktörler uygulama
"""

import math
from typing import Dict, List
from enum import Enum


class MaterialType(Enum):
    """Malzeme türleri enum"""
    ALUMINUM = "aluminum"
    CARBON_FIBER = "carbon_fiber"
    STEEL = "steel"
    TITANIUM = "titanium"
    COMPOSITE = "composite"
    MAGNESIUM = "magnesium"


class MaterialProperties:
    """Malzeme özellikleri sınıfı"""
    
    # Malzeme yoğunlukları (kg/m³)
    DENSITIES = {
        MaterialType.ALUMINUM: 2700,      # Alüminyum
        MaterialType.CARBON_FIBER: 1600,  # Karbon fiber
        MaterialType.STEEL: 7850,         # Çelik
        MaterialType.TITANIUM: 4500,      # Titanyum
        MaterialType.COMPOSITE: 1800,     # Kompozit
        MaterialType.MAGNESIUM: 1740      # Magnezyum
    }
    
    # Yapısal faktörler (malzeme verimliliği)
    STRUCTURAL_FACTORS = {
        MaterialType.ALUMINUM: 0.15,      # %15 yapısal verimlilik
        MaterialType.CARBON_FIBER: 0.12,  # %12 yapısal verimlilik
        MaterialType.STEEL: 0.20,         # %20 yapısal verimlilik
        MaterialType.TITANIUM: 0.10,      # %10 yapısal verimlilik
        MaterialType.COMPOSITE: 0.13,     # %13 yapısal verimlilik
        MaterialType.MAGNESIUM: 0.18      # %18 yapısal verimlilik
    }
    
    # Malzeme açıklamaları
    DESCRIPTIONS = {
        MaterialType.ALUMINUM: "Alüminyum - Hafif, yaygın kullanım, orta mukavemet",
        MaterialType.CARBON_FIBER: "Karbon Fiber - Çok hafif, yüksek mukavemet, pahalı",
        MaterialType.STEEL: "Çelik - Ağır, yüksek mukavemet, ekonomik",
        MaterialType.TITANIUM: "Titanyum - Hafif, yüksek mukavemet, çok pahalı",
        MaterialType.COMPOSITE: "Kompozit - Orta ağırlık, yüksek mukavemet",
        MaterialType.MAGNESIUM: "Magnezyum - Çok hafif, düşük mukavemet"
    }


class AircraftGeometry:
    """Uçak geometrisi sınıfı"""
    
    def __init__(self, wingspan: float, wing_area: float, length: float, height: float, shell_thickness: float = 0.01):
        """
        Uçak geometrik parametrelerini başlat
        
        Parameters:
        -----------
        wingspan : float
            Kanat açıklığı [m]
        wing_area : float
            Kanat alanı [m²]
        length : float
            Uçak uzunluğu [m]
        height : float
            Uçak yüksekliği [m]
        shell_thickness : float
            Dış kabuk kalınlığı [m] (default: 0.01m = 1cm)
        """
        if any(param <= 0 for param in [wingspan, wing_area, length, height, shell_thickness]):
            raise ValueError("Tüm geometrik parametreler pozitif olmalıdır")
        
        self.wingspan = wingspan
        self.wing_area = wing_area
        self.length = length
        self.height = height
        self.shell_thickness = shell_thickness
    
    def calculate_volume_estimate(self) -> float:
        """
        İçi boş uçak gövdesi hacmini tahmin et (sadece malzeme hacmi)
        
        Returns:
        --------
        float
            Tahmini malzeme hacmi [m³]
        """
        # Gövde hacmi hesaplama (içi boş elipsoid)
        body_width = self.wingspan * 0.15  # Kanat açıklığının %15'i
        
        # Dış elipsoid hacmi
        outer_volume = (4/3) * math.pi * (self.length/2) * (self.height/2) * (body_width/2)
        
        # İç elipsoid hacmi (kabuk kalınlığı kadar küçültülmüş)
        inner_length = self.length - 2 * self.shell_thickness
        inner_height = self.height - 2 * self.shell_thickness
        inner_width = body_width - 2 * self.shell_thickness
        
        # İç hacmin pozitif olduğundan emin ol
        if inner_length > 0 and inner_height > 0 and inner_width > 0:
            inner_volume = (4/3) * math.pi * (inner_length/2) * (inner_height/2) * (inner_width/2)
        else:
            inner_volume = 0
        
        # Gövde malzeme hacmi = dış hacim - iç hacim
        body_material_volume = outer_volume - inner_volume
        
        # Kanat hacmi hesaplama (içi boş)
        avg_chord = self.wing_area / self.wingspan
        wing_thickness = 0.1  # Ortalama kanat kalınlığı [m]
        
        # Kanat dış hacmi
        wing_outer_volume = self.wing_area * wing_thickness
        
        # Kanat iç hacmi (kabuk kalınlığı kadar küçültülmüş)
        wing_inner_thickness = max(0, wing_thickness - 2 * self.shell_thickness)
        wing_inner_volume = self.wing_area * wing_inner_thickness
        
        # Kanat malzeme hacmi
        wing_material_volume = wing_outer_volume - wing_inner_volume
        
        # Kuyruk yüzeyleri hacmi (içi boş)
        tail_thickness = 0.05  # 5cm kalınlık
        tail_area = self.wing_area * 0.1  # Kanat alanının %10'u
        
        # Kuyruk dış hacmi
        tail_outer_volume = tail_area * tail_thickness
        
        # Kuyruk iç hacmi
        tail_inner_thickness = max(0, tail_thickness - 2 * self.shell_thickness)
        tail_inner_volume = tail_area * tail_inner_thickness
        
        # Kuyruk malzeme hacmi
        tail_material_volume = tail_outer_volume - tail_inner_volume
        
        # Toplam malzeme hacmi
        total_material_volume = body_material_volume + wing_material_volume + tail_material_volume
        
        return total_material_volume
    
    def get_geometry_info(self) -> Dict[str, float]:
        """Geometri bilgilerini döndür"""
        return {
            "wingspan": self.wingspan,
            "wing_area": self.wing_area,
            "length": self.length,
            "height": self.height,
            "shell_thickness": self.shell_thickness,
            "estimated_material_volume": self.calculate_volume_estimate()
        }


class AircraftWeightCalculator:
    """Uçak ağırlık hesaplayıcısı ana sınıfı"""
    
    def __init__(self):
        self.material_props = MaterialProperties()
    
    def calculate_structural_weight(self, geometry: AircraftGeometry, 
                                  material_type: MaterialType) -> Dict[str, float]:
        """
        Malzeme türüne göre yapısal ağırlığı hesapla
        
        Parameters:
        -----------
        geometry : AircraftGeometry
            Uçak geometrisi
        material_type : MaterialType
            Kullanılacak malzeme türü
            
        Returns:
        --------
        Dict[str, float]
            Hesaplama sonuçları
        """
        # Hacim hesaplama
        volume = geometry.calculate_volume_estimate()
        
        # Malzeme özellikleri
        density = self.material_props.DENSITIES[material_type]
        structural_factor = self.material_props.STRUCTURAL_FACTORS[material_type]
        
        # Brüt ağırlık (hacim × yoğunluk)
        gross_weight = volume * density
        
        # Yapısal ağırlık (brüt ağırlık × yapısal faktör)
        structural_weight = gross_weight * structural_factor
        
        # Sonuçları döndür
        return {
            "structural_weight_kg": structural_weight,
            "gross_weight_kg": gross_weight,
            "volume_m3": volume,
            "density_kg_m3": density,
            "structural_factor": structural_factor,
            "material_type": material_type.value,
            "material_description": self.material_props.DESCRIPTIONS[material_type]
        }
    
    def compare_materials(self, geometry: AircraftGeometry) -> List[Dict[str, float]]:
        """
        Tüm malzeme türleri için ağırlık karşılaştırması yap
        
        Parameters:
        -----------
        geometry : AircraftGeometry
            Uçak geometrisi
            
        Returns:
        --------
        List[Dict[str, float]]
            Tüm malzeme türleri için hesaplama sonuçları
        """
        results = []
        
        for material in MaterialType:
            result = self.calculate_structural_weight(geometry, material)
            results.append(result)
        
        # Ağırlığa göre sırala (en hafiften en ağıra)
        results.sort(key=lambda x: x["structural_weight_kg"])
        
        return results
    
    def get_material_info(self) -> Dict[str, Dict[str, any]]:
        """Tüm malzeme bilgilerini döndür"""
        info = {}
        for material in MaterialType:
            info[material.value] = {
                "density": self.material_props.DENSITIES[material],
                "structural_factor": self.material_props.STRUCTURAL_FACTORS[material],
                "description": self.material_props.DESCRIPTIONS[material]
            }
        return info


def calculate_aircraft_weight(wingspan: float, wing_area: float, length: float, 
                            height: float, material_type: str, shell_thickness: float = 0.01) -> Dict[str, float]:
    """
    Ana hesaplama fonksiyonu - kolay kullanım için
    
    Parameters:
    -----------
    wingspan : float
        Kanat açıklığı [m]
    wing_area : float
        Kanat alanı [m²]
    length : float
        Uçak uzunluğu [m]
    height : float
        Uçak yüksekliği [m]
    material_type : str
        Malzeme türü ("aluminum", "carbon_fiber", "steel", "titanium", "composite", "magnesium")
    shell_thickness : float
        Dış kabuk kalınlığı [m] (default: 0.01m = 1cm)
        
    Returns:
    --------
    Dict[str, float]
        Hesaplama sonuçları
    """
    try:
        # Malzeme türünü enum'a çevir
        material_enum = MaterialType(material_type.lower())
    except ValueError:
        available_materials = [m.value for m in MaterialType]
        raise ValueError(f"Geçersiz malzeme türü: {material_type}. "
                        f"Kullanılabilir türler: {available_materials}")
    
    # Geometri oluştur
    geometry = AircraftGeometry(wingspan, wing_area, length, height, shell_thickness)
    
    # Hesaplayıcı oluştur ve hesapla
    calculator = AircraftWeightCalculator()
    result = calculator.calculate_structural_weight(geometry, material_enum)
    
    return result


def compare_all_materials(wingspan: float, wing_area: float, length: float, 
                         height: float, shell_thickness: float = 0.01) -> List[Dict[str, float]]:
    """
    Tüm malzeme türleri için karşılaştırma yap
    
    Parameters:
    -----------
    wingspan : float
        Kanat açıklığı [m]
    wing_area : float
        Kanat alanı [m²]
    length : float
        Uçak uzunluğu [m]
    height : float
        Uçak yüksekliği [m]
    shell_thickness : float
        Dış kabuk kalınlığı [m] (default: 0.01m = 1cm)
        
    Returns:
    --------
    List[Dict[str, float]]
        Tüm malzeme türleri için hesaplama sonuçları
    """
    geometry = AircraftGeometry(wingspan, wing_area, length, height, shell_thickness)
    calculator = AircraftWeightCalculator()
    return calculator.compare_materials(geometry)


def print_weight_comparison(wingspan: float, wing_area: float, length: float, height: float, shell_thickness: float = 0.01):
    """
    Ağırlık karşılaştırmasını güzel formatta yazdır
    
    Parameters:
    -----------
    wingspan : float
        Kanat açıklığı [m]
    wing_area : float
        Kanat alanı [m²]
    length : float
        Uçak uzunluğu [m]
    height : float
        Uçak yüksekliği [m]
    shell_thickness : float
        Dış kabuk kalınlığı [m] (default: 0.01m = 1cm)
    """
    results = compare_all_materials(wingspan, wing_area, length, height, shell_thickness)
    
    print(f"\n{'='*80}")
    print(f"UÇAK YAPISAL AĞIRLIK KARŞILAŞTIRMASI")
    print(f"{'='*80}")
    print(f"Geometrik Parametreler:")
    print(f"  Kanat Açıklığı: {wingspan:.2f} m")
    print(f"  Kanat Alanı: {wing_area:.2f} m²")
    print(f"  Uçak Uzunluğu: {length:.2f} m")
    print(f"  Uçak Yüksekliği: {height:.2f} m")
    print(f"  Kabuk Kalınlığı: {shell_thickness:.3f} m")
    print(f"  Tahmini Malzeme Hacmi: {results[0]['volume_m3']:.2f} m³")
    print(f"\n{'Malzeme':<15} {'Ağırlık (kg)':<15} {'Yoğunluk':<12} {'Faktör':<8} {'Açıklama'}")
    print(f"{'-'*80}")
    
    for result in results:
        material = result['material_type'].replace('_', ' ').title()
        weight = result['structural_weight_kg']
        density = result['density_kg_m3']
        factor = result['structural_factor']
        description = result['material_description'].split(' - ')[1]
        
        print(f"{material:<15} {weight:<15.1f} {density:<12.0f} {factor:<8.2f} {description}")
    
    print(f"{'='*80}")

# variabilidad.py
"""Inyección controlada de variabilidad en las 7 categorías clínicas"""

import random
from datetime import datetime, timedelta
from typing import Dict, Optional
from config import config


class GeneradorVariabilidad:
    """
    Genera variaciones sistemáticas de las 7 variables clínicas.
    
    Variables generadas:
    - edad (18-90 años)
    - sexo (varón/mujer)
    - procedencia (origen del paciente)
    - motivo_ingreso (razón del ingreso en UCI)
    - diagnostico (diagnóstico principal)
    - fecha_ingreso_uci (últimos 2 años)
    - fecha_alta_uci (estancia típica UCI o EXITUS)
    """
    
    def __init__(self):
        """Inicializa el generador con los rangos definidos en config"""
        self.rangos = config.RANGOS_VARIABLES
        self.edades = self.rangos["edad"]
        self.sexos = self.rangos["sexo"]
        self.procedencias = self.rangos["procedencia"]
        self.motivos = self.rangos["motivo_ingreso"]
        self.diagnosticos = self.rangos["diagnostico"]
        
        # Probabilidad de exitus (10-12%)
        self.PROBABILIDAD_EXITUS = 0.11
        
        # Días de estancia en UCI (min, max)
        self.ESTANCIA_MIN_DIAS = 2
        self.ESTANCIA_MAX_DIAS = 45
        
        # Ventana temporal para fechas (días hacia atrás)
        self.DIAS_ATRAS_MAX = 730  # 2 años
        
    def generar_variante(self) -> Dict:
        """
        Genera un conjunto aleatorio de valores para las 7 variables.
        
        Returns:
            Diccionario con las 7 variables plus campos auxiliares
        """
        # Fechas
        fecha_ingreso = self._generar_fecha_ingreso()
        es_exitus = self._generar_exitus()
        
        if es_exitus:
            fecha_alta = "EXITUS"
        else:
            estancia_dias = self._generar_estancia_dias()
            fecha_alta = self._calcular_fecha_alta(fecha_ingreso, estancia_dias)
        
        return {
            # Variables principales del estudio
            "edad": self._generar_edad(),
            "sexo": self._generar_sexo(),
            "procedencia": self._generar_procedencia(),
            "motivo_ingreso": self._generar_motivo(),
            "diagnostico": self._generar_diagnostico(),
            "fecha_ingreso_uci": fecha_ingreso,
            "fecha_alta_uci": fecha_alta,
            
            # Campos auxiliares (útiles para depuración)
            "_es_exitus": es_exitus,
            "_estancia_dias": None if es_exitus else estancia_dias
        }
    
    def generar_variante_con_diagnostico_especifico(self, categoria: str) -> Dict:
        """
        Genera una variante forzando un diagnóstico de una categoría específica.
        
        Args:
            categoria: "cardiovascular", "oncologico", "neurologico", 
                      "respiratorio", "digestivo", "sepsis", 
                      "traumatologico", "metabolico"
        
        Returns:
            Diccionario con las 7 variables
        """
        # Mapeo de categorías a listas de diagnósticos
        diagnosticos_por_categoria = {
            "cardiovascular": config.DIAGNOSTICOS_CARDIOVASCULARES,
            "oncologico": config.DIAGNOSTICOS_ONCOLOGICOS,
            "neurologico": config.DIAGNOSTICOS_NEUROLOGICOS,
            "respiratorio": config.DIAGNOSTICOS_RESPIRATORIOS,
            "digestivo": config.DIAGNOSTICOS_DIGESTIVOS,
            "sepsis": config.DIAGNOSTICOS_SEPSIS,
            "traumatologico": config.DIAGNOSTICOS_TRAUMATOLOGICOS,
            "metabolico": config.DIAGNOSTICOS_METABOLICOS
        }
        
        lista = diagnosticos_por_categoria.get(categoria, config.DIAGNOSTICOS_TOTALES)
        diagnostico = random.choice(lista)
        
        # Generar el resto de variables normalmente
        variante = self.generar_variante()
        variante["diagnostico"] = diagnostico
        
        return variante
    
    def _generar_edad(self) -> int:
        """Genera edad aleatoria entre 16 y 99 años"""
        return random.choice(self.edades)
    
    def _generar_sexo(self) -> str:
        """Genera sexo aleatorio (varón/mujer)"""
        return random.choice(self.sexos)
    
    def _generar_procedencia(self) -> str:
        """Genera procedencia aleatoria"""
        return random.choice(self.procedencias)
    
    def _generar_motivo(self) -> str:
        """Genera motivo de ingreso aleatorio"""
        return random.choice(self.motivos)
    
    def _generar_diagnostico(self) -> str:
        """Genera diagnóstico aleatorio de todas las categorías"""
        return random.choice(self.diagnosticos)
    
    def _generar_fecha_ingreso(self) -> str:
        """
        Genera fecha de ingreso aleatoria en los últimos 2 años.
        
        Returns:
            Fecha en formato DD/MM/YYYY
        """
        fecha_base = datetime.now()
        dias_atras = random.randint(1, self.DIAS_ATRAS_MAX)
        fecha_ingreso = fecha_base - timedelta(days=dias_atras)
        return fecha_ingreso.strftime("%d/%m/%Y")
    
    def _generar_exitus(self) -> bool:
        """Decide aleatoriamente si el paciente fallece"""
        return random.random() < self.PROBABILIDAD_EXITUS
    
    def _generar_estancia_dias(self) -> int:
        """Genera días de estancia en UCI (2-45 días)"""
        return random.randint(self.ESTANCIA_MIN_DIAS, self.ESTANCIA_MAX_DIAS)
    
    def _calcular_fecha_alta(self, fecha_ingreso_str: str, estancia_dias: int) -> str:
        """
        Calcula fecha de alta sumando días a la fecha de ingreso.
        
        Args:
            fecha_ingreso_str: Fecha en formato DD/MM/YYYY
            estancia_dias: Número de días de estancia
        
        Returns:
            Fecha de alta en formato DD/MM/YYYY
        """
        fecha_ingreso = datetime.strptime(fecha_ingreso_str, "%d/%m/%Y")
        fecha_alta = fecha_ingreso + timedelta(days=estancia_dias)
        return fecha_alta.strftime("%d/%m/%Y")
    
    def generar_lote_variantes(self, n: int) -> list:
        """
        Genera un lote de N variantes.
        
        Args:
            n: Número de variantes a generar
            
        Returns:
            Lista de diccionarios con las variantes
        """
        variantes = []
        for _ in range(n):
            variantes.append(self.generar_variante())
        return variantes
    
    def obtener_estadisticas_variantes(self, variantes: list) -> Dict:
        """
        Calcula estadísticas de un lote de variantes generadas.
        
        Args:
            variantes: Lista de variantes generadas
            
        Returns:
            Diccionario con estadísticas
        """
        if not variantes:
            return {"total": 0}
        
        n = len(variantes)
        
        # Contar exitus
        n_exitus = sum(1 for v in variantes if v.get("_es_exitus", False))
        
        # Distribución de sexos
        n_varones = sum(1 for v in variantes if v["sexo"] == "varón")
        n_mujeres = n - n_varones
        
        # Edad media
        edades = [v["edad"] for v in variantes]
        edad_media = sum(edades) / n
        
        # Procedencias más comunes
        from collections import Counter
        procedencias_counter = Counter(v["procedencia"] for v in variantes)
        top_procedencias = procedencias_counter.most_common(3)
        
        # Diagnósticos más comunes
        diagnosticos_counter = Counter(v["diagnostico"] for v in variantes)
        top_diagnosticos = diagnosticos_counter.most_common(3)
        
        return {
            "total": n,
            "exitus": n_exitus,
            "porcentaje_exitus": (n_exitus / n) * 100,
            "varones": n_varones,
            "mujeres": n_mujeres,
            "edad_media": round(edad_media, 1),
            "edad_min": min(edades),
            "edad_max": max(edades),
            "top_procedencias": top_procedencias,
            "top_diagnosticos": top_diagnosticos
        }


# ==========================================
# EJECUCIÓN DIRECTA PARA PRUEBAS
# ==========================================
if __name__ == "__main__":
    print("\n" + "="*50)
    print("Prueba del Generador de Variabilidad")
    print("="*50)
    
    # Crear generador
    generador = GeneradorVariabilidad()
    
    # Generar 10 variantes de ejemplo
    print("\n🔬 Generando 10 variantes de ejemplo:")
    print("-" * 50)
    
    for i in range(10):
        variante = generador.generar_variante()
        print(f"\n📋 Variante {i+1}:")
        print(f"   Edad: {variante['edad']} años")
        print(f"   Sexo: {variante['sexo']}")
        print(f"   Procedencia: {variante['procedencia']}")
        print(f"   Fecha ingreso: {variante['fecha_ingreso_uci']}")
        print(f"   Fecha alta: {variante['fecha_alta_uci']}")
        print(f"   Motivo: {variante['motivo_ingreso']}")
        print(f"   Diagnóstico: {variante['diagnostico']}")
        if variante['_es_exitus']:
            print(f"   ⚠️ EXITUS")
    
    # Generar lote y estadísticas
    print("\n" + "="*50)
    print("📊 Estadísticas con lote de 1000 variantes")
    print("="*50)
    
    lote = generador.generar_lote_variantes(1000)
    stats = generador.obtener_estadisticas_variantes(lote)
    
    print(f"\n   Total: {stats['total']}")
    print(f"   Exitus: {stats['exitus']} ({stats['porcentaje_exitus']:.1f}%)")
    print(f"   Varones: {stats['varones']}")
    print(f"   Mujeres: {stats['mujeres']}")
    print(f"   Edad media: {stats['edad_media']} años (rango: {stats['edad_min']}-{stats['edad_max']})")
    print(f"\n   Top procedencias:")
    for proc, count in stats['top_procedencias']:
        print(f"      - {proc}: {count}")
    print(f"\n   Top diagnósticos:")
    for dx, count in stats['top_diagnosticos']:
        # Truncar diagnóstico si es muy largo
        dx_short = dx[:50] + "..." if len(dx) > 50 else dx
        print(f"      - {dx_short}: {count}")
    
    # Probar generación por categoría específica
    print("\n" + "="*50)
    print("🎯 Prueba de diagnóstico por categoría específica")
    print("="*50)
    
    categorias = ["cardiovascular", "oncologico", "neurologico"]
    for cat in categorias:
        variante = generador.generar_variante_con_diagnostico_especifico(cat)
        print(f"\n   Categoría {cat}: {variante['diagnostico'][:60]}...")
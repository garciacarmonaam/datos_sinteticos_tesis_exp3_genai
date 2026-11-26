# cargador_pdfs.py
"""Carga automática de PDFs semilla (Hist*.pdf) para usar como few-shot examples"""

from pathlib import Path
from typing import List, Dict, Optional
from PyPDF2 import PdfReader


class CargadorSemillas:
    """Carga y extrae texto de los PDFs semilla"""
    
    def __init__(self, carpeta_pdfs: Path):
        """
        Inicializa el cargador de semillas.
        
        Args:
            carpeta_pdfs: Ruta a la carpeta que contiene los PDFs semilla
        """
        self.carpeta = Path(carpeta_pdfs)
        self.semillas = []
    
    def cargar_todos(self) -> List[Dict]:
        """
        Busca y carga todos los PDFs con patrón Hist*.pdf en la carpeta.
        
        Returns:
            Lista de diccionarios con las semillas cargadas
        """
        # Buscar PDFs con diferentes patrones (mayúsculas/minúsculas)
        pdfs = []
        for patron in ["Hist*.pdf", "hist*.pdf", "HIST*.pdf", "*.pdf"]:
            pdfs.extend(self.carpeta.glob(patron))
        
        # Eliminar duplicados y ordenar
        pdfs = sorted(list(set(pdfs)))
        
        if not pdfs:
            print(f"❌ No se encontraron PDFs en {self.carpeta}")
            print(f"   Patrones buscados: Hist*.pdf, hist*.pdf, HIST*.pdf, *.pdf")
            print(f"   Archivos en carpeta: {list(self.carpeta.glob('*'))}")
            return []
        
        print(f"📂 Encontrados {len(pdfs)} PDFs semilla:")
        
        for pdf_path in pdfs:
            texto = self._extraer_texto(pdf_path)
            
            if texto and len(texto) > 50:
                semilla = {
                    "id": pdf_path.stem,  # "Hist1", "Hist2", etc.
                    "archivo": pdf_path.name,
                    "texto": texto.strip(),
                    "longitud": len(texto),
                    "num_lineas": len(texto.split('\n'))
                }
                self.semillas.append(semilla)
                print(f"   ✅ {pdf_path.name}: {len(texto)} caracteres, {semilla['num_lineas']} líneas")
            else:
                print(f"   ⚠️ {pdf_path.name}: Texto insuficiente ({len(texto)} caracteres)")
        
        return self.semillas
    
    def _extraer_texto(self, pdf_path: Path) -> str:
        """
        Extrae texto de un PDF completo.
        
        Args:
            pdf_path: Ruta al archivo PDF
            
        Returns:
            Texto extraído del PDF
        """
        texto_completo = []
        try:
            with open(pdf_path, 'rb') as f:
                reader = PdfReader(f)
                num_paginas = len(reader.pages)
                
                for pagina_num, page in enumerate(reader.pages, 1):
                    try:
                        texto = page.extract_text()
                        if texto:
                            texto_completo.append(texto)
                        else:
                            print(f"      Advertencia: Página {pagina_num} sin texto extraíble")
                    except Exception as e:
                        print(f"      Error en página {pagina_num}: {e}")
                        
        except Exception as e:
            print(f"      Error leyendo archivo: {e}")
            return ""
        
        return "\n".join(texto_completo)
    
    def obtener_semilla_aleatoria(self) -> Optional[Dict]:
        """
        Devuelve una semilla aleatoria del conjunto cargado.
        
        Returns:
            Diccionario de la semilla o None si no hay semillas
        """
        if not self.semillas:
            return None
        import random
        return random.choice(self.semillas)
    
    def obtener_semilla_por_indice(self, indice: int) -> Optional[Dict]:
        """
        Devuelve una semilla por su índice.
        
        Args:
            indice: Índice de la semilla (0-based)
            
        Returns:
            Diccionario de la semilla o None si no existe
        """
        if 0 <= indice < len(self.semillas):
            return self.semillas[indice]
        return None
    
    def obtener_resumen(self) -> Dict:
        """
        Obtiene un resumen estadístico de las semillas cargadas.
        
        Returns:
            Diccionario con estadísticas
        """
        if not self.semillas:
            return {"total": 0, "cargadas": False}
        
        longitudes = [s["longitud"] for s in self.semillas]
        lineas = [s["num_lineas"] for s in self.semillas]
        
        return {
            "total": len(self.semillas),
            "cargadas": True,
            "longitud_media": sum(longitudes) / len(longitudes),
            "longitud_min": min(longitudes),
            "longitud_max": max(longitudes),
            "lineas_media": sum(lineas) / len(lineas),
            "archivos": [s["archivo"] for s in self.semillas],
            "ids": [s["id"] for s in self.semillas]
        }
    
    def mostrar_muestra(self, num_muestra: int = 1) -> None:
        """
        Muestra una porción del texto de una semilla para verificación.
        
        Args:
            num_muestra: Número de semilla a mostrar (1-indexado)
        """
        if not self.semillas:
            print("No hay semillas cargadas")
            return
        
        idx = num_muestra - 1
        if idx >= len(self.semillas):
            print(f"Solo hay {len(self.semillas)} semillas")
            return
        
        semilla = self.semillas[idx]
        print(f"\n{'='*60}")
        print(f"MUESTRA DE SEMILLA: {semilla['archivo']}")
        print(f"{'='*60}")
        print(f"Longitud: {semilla['longitud']} caracteres")
        print(f"Número de líneas: {semilla['num_lineas']}")
        print(f"\n--- INICIO DEL TEXTO ---")
        # Mostrar primeras 500 caracteres
        print(semilla['texto'][:500])
        print("...")
        print(f"--- FIN DE LA MUESTRA ---\n")


# ==========================================
# EJECUCIÓN DIRECTA PARA PRUEBAS
# ==========================================
if __name__ == "__main__":
    from config import config
    
    print("\n" + "="*50)
    print("Prueba del Cargador de Semillas")
    print("="*50)
    
    # Crear cargador
    cargador = CargadorSemillas(config.CARPETA_SEMILLAS)
    
    # Cargar todas las semillas
    semillas = cargador.cargar_todos()
    
    if semillas:
        # Mostrar resumen
        resumen = cargador.obtener_resumen()
        print(f"\n📊 RESUMEN:")
        print(f"   - Total semillas: {resumen['total']}")
        print(f"   - Longitud media: {resumen['longitud_media']:.0f} caracteres")
        print(f"   - Archivos: {resumen['archivos']}")
        
        # Mostrar muestra de la primera semilla
        cargador.mostrar_muestra(1)
        
        # Probar obtener semilla aleatoria
        semilla_aleatoria = cargador.obtener_semilla_aleatoria()
        print(f"🎲 Semilla aleatoria seleccionada: {semilla_aleatoria['archivo']}")
    else:
        print("\n❌ No se cargaron semillas. Verifica que:")
        print("   1. La carpeta './semillas' existe")
        print("   2. Contiene archivos PDF (Hist1.pdf, Hist2.pdf, etc.)")
        print("   3. Los PDFs tienen texto extraíble (no son solo imágenes)")
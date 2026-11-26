# main.py
"""Pipeline principal de generación de datos sintéticos
   Orquesta: carga de semillas → variabilidad → generación LLM → exportación PDF
   CON GUARDADO INMEDIATO para no perder progreso
"""

import sys
import time
import random
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import json

# Importar módulos del pipeline
from config import config
from cargador_pdfs import CargadorSemillas
from variabilidad import GeneradorVariabilidad
from ollama_generator import OllamaGenerator
from exportador_pdfs import ExportadorPDF


class PipelineSintetico:
    """
    Pipeline completo de generación de datos sintéticos.
    
    Flujo:
    1. Carga semillas desde PDFs en ./semillas/
    2. Para cada historia a generar:
       a. Selecciona semilla aleatoria
       b. Genera variante de las 7 variables
       c. Construye mega-prompt
       d. Llama a Qwen3 vía Ollama
       e. Exporta resultado a PDF (INMEDIATO)
       f. Guarda metadato (INMEDIATO)
    3. Prepara test cegado para validación clínica
    """
    
    def __init__(self):
        """Inicializa el pipeline con todos sus componentes"""
        print("\n" + "="*60)
        print("🚀 PIPELINE DE GENERACIÓN DE DATOS SINTÉTICOS")
        print("="*60)
        
        # Inicializar componentes
        self.cargador = CargadorSemillas(config.CARPETA_SEMILLAS)
        self.variabilidad = GeneradorVariabilidad()
        self.generador = OllamaGenerator()
        self.exportador = ExportadorPDF(config.CARPETA_SINTETICOS)
        
        # Estado del pipeline
        self.semillas = []
        self.dataset = []  # Almacena metadata de generaciones
        self.errores = []
        
        # Estadísticas
        self.stats = {
            "inicio": datetime.now(),
            "total_generadas": 0,
            "total_exitos": 0,
            "total_errores": 0,
            "tiempos": []
        }
    
    def _cargar_ids_generados(self) -> set:
        """Carga los IDs ya generados desde los PDFs existentes"""
        ids = set()
        
        # Verificar PDFs existentes
        if config.CARPETA_SINTETICOS.exists():
            pdfs = list(config.CARPETA_SINTETICOS.glob("SYN_*.pdf"))
            for pdf in pdfs:
                nombre = pdf.stem  # "SYN_0001"
                ids.add(nombre)
        
        # También verificar metadatos existentes
        metadatos_path = config.CARPETA_SALIDA / "dataset_metadatos.json"
        if metadatos_path.exists():
            try:
                with open(metadatos_path, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
                    for reg in existing_data:
                        ids.add(reg.get("id_sintetico", ""))
            except:
                pass
        
        return ids
    
    def _append_metadato(self, registro: Dict):
        """Añade un registro al archivo de metadatos (append seguro)"""
        metadatos_path = config.CARPETA_SALIDA / "dataset_metadatos.json"
        
        # Leer existente o crear nuevo
        if metadatos_path.exists():
            try:
                with open(metadatos_path, 'r', encoding='utf-8') as f:
                    datos = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                datos = []
        else:
            datos = []
        
        # Añadir nuevo registro
        datos.append(registro)
        
        # Guardar
        with open(metadatos_path, 'w', encoding='utf-8') as f:
            json.dump(datos, f, indent=2, ensure_ascii=False)
    
    def _append_error(self, error_reg: Dict):
        """Añade un error al archivo de errores (append)"""
        errores_path = config.CARPETA_SALIDA / "errores_generacion.json"
        
        if errores_path.exists():
            try:
                with open(errores_path, 'r', encoding='utf-8') as f:
                    datos = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                datos = []
        else:
            datos = []
        
        datos.append(error_reg)
        
        with open(errores_path, 'w', encoding='utf-8') as f:
            json.dump(datos, f, indent=2, ensure_ascii=False)
    
    def _guardar_metadatos_final(self):
        """Guarda el dataset completo en JSON (al final, por si acaso)"""
        metadatos_path = config.CARPETA_SALIDA / "dataset_metadatos_final.json"
        
        with open(metadatos_path, 'w', encoding='utf-8') as f:
            json.dump(self.dataset, f, indent=2, ensure_ascii=False)
        
        print(f"   ✅ Backup final guardado: {metadatos_path}")
    
    def ejecutar(self, n_historias: Optional[int] = None) -> bool:
        """
        Ejecuta el pipeline completo CON GUARDADO INMEDIATO.
        
        Args:
            n_historias: Número de historias a generar (usa config si None)
        
        Returns:
            True si completó con éxito, False en caso contrario
        """
        n = n_historias or config.N_SINTETICOS
        
        # ==========================================
        # FASE 1: Cargar semillas
        # ==========================================
        print("\n📂 FASE 1: Cargando semillas desde PDFs")
        print("-" * 40)
        
        self.semillas = self.cargador.cargar_todos()
        
        if not self.semillas:
            print("\n❌ ERROR: No se encontraron semillas en la carpeta")
            print(f"   Carpeta: {config.CARPETA_SEMILLAS}")
            print("   Asegúrate de que contiene archivos Hist1.pdf, Hist2.pdf, etc.")
            return False
        
        resumen_semillas = self.cargador.obtener_resumen()
        print(f"\n✅ Semillas cargadas: {resumen_semillas['total']}")
        print(f"   Longitud media: {resumen_semillas['longitud_media']:.0f} caracteres")
        
        # ==========================================
        # Cargar progreso previo
        # ==========================================
        ids_generados = self._cargar_ids_generados()
        start_idx = len(ids_generados)
        
        # Cargar dataset previo desde metadatos
        metadatos_path = config.CARPETA_SALIDA / "dataset_metadatos.json"
        if metadatos_path.exists() and self.dataset == []:
            try:
                with open(metadatos_path, 'r', encoding='utf-8') as f:
                    self.dataset = json.load(f)
                print(f"\n📂 Cargados {len(self.dataset)} registros previos desde metadatos")
            except:
                pass
        
        if start_idx > 0:
            print(f"\n📂 Reanudando ejecución:")
            print(f"   - Ya generados: {start_idx}")
            print(f"   - Faltan: {n - start_idx}")
        
        # ==========================================
        # FASE 2: Generación masiva CON GUARDADO INMEDIATO
        # ==========================================
        print(f"\n🤖 FASE 2: Generando {n} historias clínicas sintéticas")
        print("-" * 40)
        print(f"   Modelo: {config.MODELO_OLLAMA}")
        print(f"   Temperatura: aleatoria entre {config.TEMPERATURA_MIN} y {config.TEMPERATURA_MAX}")
        print(f"   Guardado: INMEDIATO (PDF + metadato por iteración)")
        print()
        
        inicio_total = time.time()
        
        for i in range(start_idx, n):
            idx_actual = i + 1
            porcentaje = (idx_actual) / n * 100
            print(f"\r   Progreso: [{idx_actual}/{n}] {porcentaje:.1f}%", end="", flush=True)
            
            # Seleccionar semilla aleatoria
            semilla = random.choice(self.semillas)
            
            # Generar variante de las 7 variables
            variante = self.variabilidad.generar_variante()
            
            # Construir mega-prompt
            prompt = config.construir_mega_prompt(semilla["texto"], variante)
            
            # Generar texto con temperatura aleatoria
            temperatura = config.get_temperatura_aleatoria()
            inicio_gen = time.time()
            texto_generado = self.generador.generar(prompt, temperatura=temperatura)
            tiempo_gen = time.time() - inicio_gen
            
            if texto_generado and len(texto_generado) > 100:
                # Crear registro completo
                registro = {
                    "id_sintetico": f"SYN_{idx_actual:04d}",
                    "semilla_base": semilla["id"],
                    "fecha_generacion": datetime.now().isoformat(),
                    "tiempo_generacion_seg": round(tiempo_gen, 2),
                    "temperatura_usada": temperatura,
                    "texto_clinico": texto_generado,
                    "longitud_caracteres": len(texto_generado),
                    # Las 7 variables
                    "edad": variante["edad"],
                    "sexo": variante["sexo"],
                    "procedencia": variante["procedencia"],
                    "fecha_ingreso_uci": variante["fecha_ingreso_uci"],
                    "fecha_alta_uci": variante["fecha_alta_uci"],
                    "motivo_ingreso": variante["motivo_ingreso"],
                    "diagnostico": variante["diagnostico"],
                    "_es_exitus": variante["_es_exitus"]
                }
                
                # 1. Guardar en memoria
                self.dataset.append(registro)
                
                # 2. Exportar PDF INMEDIATAMENTE
                metadatos_pdf = {
                    'id_sintetico': registro['id_sintetico'],
                    'semilla_base': registro['semilla_base'],
                    'fecha_generacion': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'temperatura': temperatura
                }
                self.exportador.exportar(
                    texto=registro['texto_clinico'],
                    nombre=registro['id_sintetico'],
                    metadatos=metadatos_pdf
                )
                
                # 3. Guardar metadato en JSON (append)
                self._append_metadato(registro)
                
                self.stats["total_exitos"] += 1
                self.stats["tiempos"].append(tiempo_gen)
                
            else:
                # Error: registrar para depuración
                error_reg = {
                    "indice": idx_actual,
                    "semilla": semilla["id"],
                    "variante": variante,
                    "error": texto_generado if texto_generado else "Texto vacío o demasiado corto"
                }
                self.errores.append(error_reg)
                self._append_error(error_reg)
                self.stats["total_errores"] += 1
            
            self.stats["total_generadas"] = idx_actual
            
            # Pequeña pausa entre generaciones para no saturar Ollama
            time.sleep(0.2)
        
        tiempo_total = time.time() - inicio_total
        self.stats["fin"] = datetime.now()
        self.stats["tiempo_total_seg"] = round(tiempo_total, 2)
        
        print()  # Nueva línea después del progreso
        
        # ==========================================
        # FASE 3: Backup final (por si acaso)
        # ==========================================
        print(f"\n💾 FASE 3: Guardando backup final")
        print("-" * 40)
        
        self._guardar_metadatos_final()
        
        if self.errores:
            print(f"   ⚠️ Errores registrados: {len(self.errores)}")
        
        # ==========================================
        # RESUMEN FINAL
        # ==========================================
        self._mostrar_resumen()
        
        return len(self.dataset) > 0
    
    def _mostrar_resumen(self):
        """Muestra resumen estadístico del pipeline"""
        print("\n" + "="*60)
        print("📊 RESUMEN DEL PIPELINE")
        print("="*60)
        
        # Estadísticas generales
        print(f"\n📈 ESTADÍSTICAS DE GENERACIÓN:")
        print(f"   - Total solicitadas: {self.stats['total_generadas']}")
        print(f"   - Completadas exitosamente: {self.stats['total_exitos']}")
        print(f"   - Errores: {self.stats['total_errores']}")
        
        if self.stats['total_exitos'] > 0:
            tasa_exito = self.stats['total_exitos'] / max(self.stats['total_generadas'], 1) * 100
            print(f"   - Tasa de éxito: {tasa_exito:.1f}%")
        
        # Tiempos
        print(f"\n⏱️ TIEMPOS:")
        print(f"   - Tiempo total: {self.stats['tiempo_total_seg']:.1f} segundos")
        
        if self.stats['tiempos']:
            tiempo_medio = sum(self.stats['tiempos']) / len(self.stats['tiempos'])
            print(f"   - Tiempo medio por historia: {tiempo_medio:.1f} segundos")
        
        # Longitud de textos
        if self.dataset:
            longitudes = [r['longitud_caracteres'] for r in self.dataset]
            print(f"\n📝 LONGITUD DE TEXTOS:")
            print(f"   - Media: {sum(longitudes)/len(longitudes):.0f} caracteres")
            print(f"   - Mínimo: {min(longitudes)}")
            print(f"   - Máximo: {max(longitudes)}")
        
        # Distribución de variables
        if self.dataset:
            print(f"\n👥 DISTRIBUCIÓN DE VARIABLES:")
            
            # Sexo
            n_varones = sum(1 for r in self.dataset if r.get('sexo') == 'varón')
            n_mujeres = len(self.dataset) - n_varones
            print(f"   - Sexo: {n_varones} varones ({n_varones/len(self.dataset)*100:.1f}%), {n_mujeres} mujeres ({n_mujeres/len(self.dataset)*100:.1f}%)")
            
            # Edad
            edades = [r.get('edad', 0) for r in self.dataset]
            print(f"   - Edad media: {sum(edades)/len(edades):.1f} años")
            
            # Exitus
            n_exitus = sum(1 for r in self.dataset if r.get('_es_exitus', False))
            print(f"   - Exitus: {n_exitus} ({n_exitus/len(self.dataset)*100:.1f}%)")
            
            # Top procedencias
            from collections import Counter
            procedencias = Counter(r.get('procedencia', 'unknown') for r in self.dataset)
            print(f"   - Top procedencias:")
            for proc, count in procedencias.most_common(3):
                print(f"     • {proc}: {count} ({count/len(self.dataset)*100:.1f}%)")
        
        # Archivos generados
        print(f"\n📁 ARCHIVOS GENERADOS:")
        print(f"   - PDFs: {config.CARPETA_SINTETICOS}")
        resumen_pdfs = self.exportador.obtener_resumen()
        print(f"     • Total PDFs: {resumen_pdfs['total_pdfs']}")
        
        # Metadatos
        metadatos_path = config.CARPETA_SALIDA / "dataset_metadatos.json"
        if metadatos_path.exists():
            print(f"   - Metadatos: {metadatos_path}")
        
        print(f"\n✅ Pipeline completado con éxito")
    
    def preparar_test_cegado(self, n_sinteticos: int = 50):
        """
        Prepara el test de Turing médico con muestras ciegas.
        
        Dado que solo tenemos 6 historias reales, se repiten varias veces.
        
        Args:
            n_sinteticos: Número de historias sintéticas a incluir (default: 50)
        """
        print("\n" + "="*60)
        print("🔬 PREPARANDO TEST DE TURING MÉDICO")
        print("="*60)
        
        print("\n⚠️ NOTA: Solo hay 6 historias reales disponibles.")
        print("   Se repetirán varias veces para alcanzar ~100 muestras totales.")
        
        # Verificar que hay suficientes datos
        semillas_reales = self.semillas
        n_reales_disponibles = len(semillas_reales)
        
        if n_reales_disponibles == 0:
            print("❌ No hay semillas reales cargadas")
            return
        
        if len(self.dataset) < n_sinteticos:
            print(f"   ⚠️ Solo {len(self.dataset)} sintéticos disponibles, usando todos")
            n_sinteticos = len(self.dataset)
        
        # Calcular repeticiones para reales (para tener ~50 reales)
        repeticiones_por_real = (n_sinteticos // n_reales_disponibles) + 1
        n_reales_total = n_reales_disponibles * repeticiones_por_real
        
        print(f"\n📊 Configuración del test:")
        print(f"   - Reales únicos: {n_reales_disponibles}")
        print(f"   - Repeticiones por real: {repeticiones_por_real}")
        print(f"   - Total muestras reales (con repetición): {n_reales_total}")
        print(f"   - Sintéticos únicos: {n_sinteticos}")
        print(f"   - TOTAL MUESTRAS: {n_reales_total + n_sinteticos}")
        
        # Construir muestras reales (con repetición)
        reales_sample = []
        for semilla in semillas_reales:
            for repeticion in range(repeticiones_por_real):
                reales_sample.append({
                    "texto": semilla["texto"],
                    "tipo_real": "real",
                    "semilla_id": semilla["id"],
                    "repeticion": repeticion + 1
                })
        
        # Seleccionar sintéticos (sin repetición)
        sinteticos_sample = random.sample(self.dataset, min(n_sinteticos, len(self.dataset)))
        sinteticos_para_test = []
        for s in sinteticos_sample:
            sinteticos_para_test.append({
                "texto": s["texto_clinico"],
                "tipo_real": "sintetico",
                "sintetico_id": s["id_sintetico"]
            })
        
        # Combinar todas las muestras
        test_items = []
        
        for r in reales_sample:
            test_items.append({
                "id_muestra": len(test_items) + 1,
                "texto": r["texto"],
                "tipo_real": r["tipo_real"],
                "metadata": f"Real: {r['semilla_id']} (rep {r['repeticion']})"
            })
        
        for s in sinteticos_para_test:
            test_items.append({
                "id_muestra": len(test_items) + 1,
                "texto": s["texto"],
                "tipo_real": s["tipo_real"],
                "metadata": f"Sintético: {s['sintetico_id']}"
            })
        
        # Mezclar aleatoriamente
        random.shuffle(test_items)
        
        import csv
        
        # ARCHIVO 1: Para clínicos (CSV)
        test_path = config.CARPETA_TEST / "test_cegado_clinicos.csv"
        with open(test_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["ID Muestra", "Historia Clínica"])
            for item in test_items:
                texto_limpio = item["texto"].replace('\n', ' ').replace('\r', ' ')
                writer.writerow([item["id_muestra"], texto_limpio])
        
        print(f"\n📋 Archivo para clínicos (CSV): {test_path}")
        
        # ARCHIVO 2: Ground truth
        truth_path = config.CARPETA_TEST / "ground_truth.csv"
        with open(truth_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["ID Muestra", "Tipo Real", "Nota"])
            for item in test_items:
                writer.writerow([item["id_muestra"], item["tipo_real"], item["metadata"]])
        
        print(f"📋 Ground truth: {truth_path}")
        
        # ARCHIVO 3: Plantilla de respuesta
        respuesta_path = config.CARPETA_TEST / "plantilla_respuesta_clinicos.csv"
        with open(respuesta_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["ID Muestra", "Clasificación (Humano/IA)", "Confianza (1-5)", "Comentarios"])
            for item in test_items:
                writer.writerow([item["id_muestra"], "", "", ""])
        
        print(f"📋 Plantilla respuesta: {respuesta_path}")
        
        print(f"\n📊 Métrica de éxito:")
        print("   Si los clínicos NO distinguen reales de sintéticos")
        print("   (precisión cercana al 50% = tirar una moneda),")
        print("   el dataset sintético queda VALIDADO CLÍNICAMENTE.")


# ==========================================
# EJECUCIÓN PRINCIPAL
# ==========================================
def main():
    """Función principal de ejecución"""
    
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║     PIPELINE DE GENERACIÓN DE DATOS SINTÉTICOS PARA UCI      ║
    ║                                                              ║
    ║   Basado en:                                                 ║
    ║   - 6 PDFs semilla (Hist1.pdf a Hist6.pdf)                  ║
    ║   - Modelo: Qwen3 vía Ollama                                ║
    ║   - 7 variables clínicas con variabilidad controlada        ║
    ║   - Salida: PDFs de texto libre                             ║
    ║   - Guardado: INMEDIATO (no se pierde progreso)             ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Crear y ejecutar pipeline
    pipeline = PipelineSintetico()
    
    # Ejecutar generación
    exito = pipeline.ejecutar()
    
    if exito and pipeline.dataset:
        # Preguntar por test de validación clínica
        print("\n" + "="*60)
        respuesta = input("¿Deseas preparar el test de validación clínica? (s/n): ")
        if respuesta.lower() == 's':
            pipeline.preparar_test_cegado()
    
    print("\n🏁 Pipeline finalizado.")


if __name__ == "__main__":
    main()
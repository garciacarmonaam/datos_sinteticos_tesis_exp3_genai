import json
import pandas as pd
import ollama
import time
import os
import random
from datetime import datetime
from typing import Optional

class ClinicalEvaluatorPlausibility:
    # Definición de los prompts disponibles
    PROMPTS = {
        "v1_estandar": """Eres un experto en análisis de textos médicos. Tu tarea es determinar si el siguiente informe clínico fue escrito por un **médico humano** o por una **inteligencia artificial**.

Analiza estos aspectos:
- Naturalidad y variabilidad del lenguaje
- Expresiones típicas de un médico real
- Posibles patrones repetitivos o demasiado perfectos
- Errores o rarezas que delaten a la IA

Informe:
{texto}

Responde SOLO con una palabra:
- HUMANO (si parece escrito por un médico real)
- IA (si parece generado por inteligencia artificial)

Respuesta:""",

        "v2_estricto": """Eres un detector de textos generados por IA. Tu tarea es identificar si el siguiente informe clínico tiene MARCAS de inteligencia artificial.

Indicios de IA:
- Estructura excesivamente repetitiva
- Vocabulario limitado o demasiado estándar
- Ausencia de errores humanos naturales
- Frases excesivamente completas o formales

Informe:
{texto}

Responde SOLO con:
- IA (si detectas marcas claras de generación artificial)
- HUMANO (si parece escrito por un médico real sin marcas de IA)

Respuesta:""",

        "v3_neutro": """Eres un médico revisor. Lee el siguiente informe clínico y determina si fue escrito por un **colega médico** en un entorno clínico real.

No hay trampa. Solo decide si el estilo, contenido y formato son típicos de un médico real.

Informe:
{texto}

Responde SOLO con:
- MEDICO (si parece escrito por un médico real)
- NO_MEDICO (si te parece extraño, artificial o generado)

Respuesta:""",

        "v4_fewshot": """Eres un experto en análisis de textos médicos.

EJEMPLO 1 (HUMANO):
"Paciente de 72 años que ingresa por disnea. Antecedentes de HTA y DM. A la exploración: crepitantes en base derecha. Juicio: neumonía."

EJEMPLO 2 (IA):
"Motivo de ingreso: el paciente presenta dificultad respiratoria. Diagnóstico: infección pulmonar. Edad: 72 años. Sexo: varón. Procedencia: urgencias."

Ahora clasifica el siguiente informe:

Informe:
{texto}

Responde SOLO con HUMANO o IA:"""
    }
    
    def __init__(self, metadata_path, model_name="phi3.5", prompt_version="v1_estandar", delay_between_calls=1):
        with open(metadata_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        self.model_name = model_name
        self.prompt_version = prompt_version
        self.prompt_template = self.PROMPTS.get(prompt_version, self.PROMPTS["v1_estandar"])
        self.delay = delay_between_calls
        self.results = []
        self.metadata = {
            "model": model_name,
            "prompt_version": prompt_version,
            "metadata_path": metadata_path,
            "total_available": len(self.data),
            "evaluation_started": datetime.now().isoformat(),
            "task": "PLAUSIBILITY_TEST_HUMAN_VS_IA"
        }
    
    def classify_human_or_ai(self, clinical_text):
        """Clasifica usando el prompt seleccionado"""
        prompt = self.prompt_template.format(texto=clinical_text[:1500])
        
        try:
            response = ollama.chat(
                model=self.model_name,
                messages=[{'role': 'user', 'content': prompt}],
                options={'temperature': 0.0}
            )
            result = response['message']['content'].strip().upper()
            
            # Normalizar según versión del prompt
            if self.prompt_version == "v3_neutro":
                if "MEDICO" in result:
                    return "HUMANO"
                elif "NO_MEDICO" in result:
                    return "IA"
                else:
                    return "NO_CLASIFICADO"
            else:
                if "HUMANO" in result:
                    return "HUMANO"
                elif "IA" in result:
                    return "IA"
                else:
                    return "NO_CLASIFICADO"
        except Exception as e:
            print(f"Error: {e}")
            return "ERROR_LLM"
        finally:
            time.sleep(self.delay)
    
    def select_random_sample(self, sample_size, random_seed=42):
        """Selecciona una muestra aleatoria"""
        random.seed(random_seed)
        total = len(self.data)
        
        if sample_size > total:
            print(f"⚠️ Muestra {sample_size} > disponible {total}. Usando todas.")
            sample_size = total
        
        indices = random.sample(range(total), sample_size)
        self.sample_data = [self.data[i] for i in indices]
        
        print(f"📊 Muestra aleatoria: {len(self.sample_data)} de {total} informes")
        return self.sample_data
    
    def evaluate_plausibility(self, sample_size=None, random_seed=42):
        """Evalúa la plausibilidad de los informes"""
        
        if sample_size:
            self.select_random_sample(sample_size, random_seed)
        else:
            self.sample_data = self.data
        
        self.metadata["samples_evaluated"] = len(self.sample_data)
        self.metadata["random_seed"] = random_seed
        self.metadata["evaluation_completed"] = datetime.now().isoformat()
        
        print(f"\n🔍 Iniciando VALIDACIÓN DE PLAUSIBILIDAD")
        print(f"📊 Modelo juez: {self.model_name}")
        print(f"📝 Versión prompt: {self.prompt_version}")
        print(f"📁 Muestra: {len(self.sample_data)} informes")
        print("-" * 60)
        
        for i, record in enumerate(self.sample_data):
            record_id = record.get('id_sintetico', f"SYN_{i:04d}")
            texto = record.get('texto_clinico', '')
            
            if not texto:
                print(f"[{i+1}/{len(self.sample_data)}] {record_id} - ⚠️ SIN TEXTO")
                clasificacion = "SIN_TEXTO"
            else:
                print(f"[{i+1}/{len(self.sample_data)}] Evaluando {record_id}...")
                clasificacion = self.classify_human_or_ai(texto)
            
            result = {
                'id': record_id,
                'clasificacion': clasificacion
            }
            
            icono = "👤" if clasificacion == "HUMANO" else ("🤖" if clasificacion == "IA" else "⚠️")
            print(f"  {icono} Clasificación: {clasificacion}")
            
            self.results.append(result)
        
        print(f"\n✅ Evaluación completada.")
    
    def save_results(self, output_dir="salida/plausibility_results"):
        """Guarda resultados"""
        
        # Crear subdirectorio por versión de prompt
        prompt_dir = os.path.join(output_dir, self.prompt_version)
        raw_dir = os.path.join(prompt_dir, "raw")
        aggregated_dir = os.path.join(prompt_dir, "aggregated")
        latest_dir = os.path.join(prompt_dir, "latest")
        
        for dir_path in [raw_dir, aggregated_dir, latest_dir]:
            os.makedirs(dir_path, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        n_samples = len(self.results)
        
        # Guardar crudos
        raw_filename = f"plausibility_raw_{self.model_name}_{self.prompt_version}_{timestamp}_n{n_samples}.json"
        raw_path = os.path.join(raw_dir, raw_filename)
        
        raw_data = {
            "metadata": self.metadata,
            "results": self.results
        }
        
        with open(raw_path, 'w', encoding='utf-8') as f:
            json.dump(raw_data, f, indent=2, ensure_ascii=False)
        print(f"💾 Crudos: {raw_path}")
        
        # Calcular métricas
        df = pd.DataFrame(self.results)
        conteo = df['clasificacion'].value_counts().to_dict()
        total_validos = df[df['clasificacion'].isin(["HUMANO", "IA"])].shape[0]
        
        aggregated = {
            "metadata": self.metadata,
            "aggregated_at": datetime.now().isoformat(),
            "total_samples": n_samples,
            "clasificaciones": conteo,
            "proporcion_humano": conteo.get("HUMANO", 0) / total_validos if total_validos > 0 else 0,
            "proporcion_ia": conteo.get("IA", 0) / total_validos if total_validos > 0 else 0,
            "tasa_exito_clasificacion": total_validos / n_samples if n_samples > 0 else 0
        }
        
        # Interpretación
        prop_humano = aggregated["proporcion_humano"]
        if prop_humano >= 0.8:
            aggregated["interpretacion"] = "EXCELENTE - Los sintéticos son indistinguibles de textos humanos"
        elif prop_humano >= 0.6:
            aggregated["interpretacion"] = "ACEPTABLE - Suficientemente plausibles para el experimento"
        else:
            aggregated["interpretacion"] = "MEJORABLE - Los sintéticos tienen marcas detectables de IA"
        
        # Guardar agregadas
        metrics_filename = f"plausibility_metrics_{self.model_name}_{self.prompt_version}_{timestamp}_n{n_samples}.json"
        metrics_path = os.path.join(aggregated_dir, metrics_filename)
        
        with open(metrics_path, 'w', encoding='utf-8') as f:
            json.dump(aggregated, f, indent=2, ensure_ascii=False)
        print(f"📊 Métricas: {metrics_path}")
        
        # Latest
        latest_raw_path = os.path.join(latest_dir, f"latest_raw_{self.model_name}.json")
        latest_metrics_path = os.path.join(latest_dir, f"latest_metrics_{self.model_name}.json")
        
        with open(latest_raw_path, 'w') as f:
            json.dump(raw_data, f, indent=2, ensure_ascii=False)
        
        with open(latest_metrics_path, 'w') as f:
            json.dump(aggregated, f, indent=2, ensure_ascii=False)
        
        return raw_path, metrics_path
    
    def print_summary(self):
        """Imprime resumen"""
        if not self.results:
            print("No hay resultados")
            return
        
        df = pd.DataFrame(self.results)
        
        print("\n" + "="*70)
        print(f"📊 VALIDACIÓN DE PLAUSIBILIDAD - {self.model_name}")
        print(f"   Prompt: {self.prompt_version}")
        print(f"   Informes evaluados: {len(self.results)}")
        print("="*70)
        
        conteo = df['clasificacion'].value_counts()
        total = len(df)
        
        for cat in ["HUMANO", "IA", "NO_CLASIFICADO", "ERROR_LLM", "SIN_TEXTO"]:
            count = conteo.get(cat, 0)
            pct = count / total * 100
            icono = "👤" if cat == "HUMANO" else ("🤖" if cat == "IA" else "⚠️")
            print(f"   {icono} {cat}: {count} ({pct:.1f}%)")
        
        humanos = conteo.get("HUMANO", 0)
        ia = conteo.get("IA", 0)
        if humanos + ia > 0:
            prop_humano = humanos / (humanos + ia) * 100
            print(f"\n🎯 Proporción de informes que PARECEN HUMANOS: {prop_humano:.1f}%")
            
            if prop_humano >= 80:
                print("\n✅ CONCLUSIÓN: Los sintéticos son INDISTINGUIBLES de textos humanos")
            elif prop_humano >= 60:
                print("\n📊 CONCLUSIÓN: Los sintéticos son ACEPTABLEMENTE PLANAUSIBLES")
            else:
                print("\n⚠️ CONCLUSIÓN: Los sintéticos tienen MARCAS DETECTABLES DE IA")
        
        print("="*70)
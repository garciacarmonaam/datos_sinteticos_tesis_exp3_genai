# ollama_generator.py
"""Generador de texto clínico usando Ollama con qwen3"""

import requests
import json
import time
from typing import Dict, Optional, List
from config import config


class OllamaGenerator:
    """
    Generador de texto clínico usando Ollama.
    
    Modelo: qwen3 (qwen3)
    Temperatura: aleatoria entre 0.5 y 1.25 para variabilidad natural
    """
    
    def __init__(self):
        """Inicializa el generador con la configuración de Ollama"""
        self.modelo = config.MODELO_OLLAMA
        self.host = config.OLLAMA_HOST
        self.api_url = f"{self.host}/api/generate"
        self.api_tags_url = f"{self.host}/api/tags"
        
        # Verificar conexión al iniciar
        self._verificar_conexion()
    
    def _verificar_conexion(self) -> bool:
        """
        Verifica que Ollama está corriendo y el modelo está disponible.
        
        Returns:
            True si todo está correcto, False en caso contrario
        """
        try:
            # Verificar que Ollama está corriendo
            response = requests.get(self.api_tags_url, timeout=5)
            if response.status_code != 200:
                print(f"⚠️ Ollama no responde correctamente. Status: {response.status_code}")
                return False
            
            # Verificar que el modelo está instalado
            modelos = response.json().get("models", [])
            modelos_nombres = [m.get("name", "") for m in modelos]
            
            # Buscar modelo (puede ser "qwen3" o similar)
            modelo_encontrado = None
            for m in modelos_nombres:
                if "nemotron" in m.lower():
                    modelo_encontrado = m
                    break
            
            if modelo_encontrado:
                print(f"✅ Ollama conectado. Modelo disponible: {modelo_encontrado}")
                self.modelo = modelo_encontrado  # Usar el nombre exacto
                return True
            else:
                print(f"⚠️ Modelo '{self.modelo}' no encontrado en Ollama")
                print(f"   Modelos disponibles: {modelos_nombres}")
                print(f"   Instálalo con: ollama pull qwen3")
                return False
                
        except requests.exceptions.ConnectionError:
            print(f"❌ No se pudo conectar a Ollama en {self.host}")
            print("   Asegúrate de que Ollama está corriendo: 'ollama serve'")
            return False
        except Exception as e:
            print(f"❌ Error verificando conexión: {e}")
            return False
    
    def generar(self, prompt: str, temperatura: float = None) -> Optional[str]:
        """
        Genera texto clínico usando Ollama.
        
        Args:
            prompt: El prompt completo para el modelo
            temperatura: Si es None, se usa temperatura aleatoria (0.5 - 1.25)
        
        Returns:
            Texto generado o None si hay error
        """
        # Temperatura aleatoria si no se especifica
        if temperatura is None:
            temperatura = config.get_temperatura_aleatoria()
        
        # Construir payload para Ollama
        payload = {
            "model": self.modelo,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperatura,
                "num_predict": config.MAX_TOKENES,
                "top_p": 0.95,
                "top_k": 40,
                "repeat_penalty": 1.1
            }
        }
        
        try:
            start_time = time.time()
            
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=900  # 15 minutos máximo para generaciones largas
            )
            
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                resultado = response.json()
                texto_generado = resultado.get("response", "").strip()
                
                # Limpiar respuesta
                texto_generado = self._limpiar_respuesta(texto_generado)
                
                # Mostrar progreso (opcional, silencioso por defecto)
                # print(f"   ✅ Generado en {elapsed:.1f}s (temp={temperatura:.2f})")
                
                return texto_generado
            else:
                print(f"  ❌ Error Ollama: HTTP {response.status_code}")
                print(f"     {response.text[:200]}")
                return None
                
        except requests.exceptions.Timeout:
            print(f"  ❌ Timeout: El modelo tardó más de 900 segundos")
            return None
        except requests.exceptions.ConnectionError:
            print(f"  ❌ Error de conexión: ¿Ollama sigue corriendo?")
            return None
        except Exception as e:
            print(f"  ❌ Error generando: {e}")
            return None
    
    def _limpiar_respuesta(self, texto: str) -> str:
        """
        Limpia la respuesta del modelo eliminando prefijos no deseados.
        
        Args:
            texto: Texto original generado
            
        Returns:
            Texto limpio
        """
        # Eliminar posibles prefijos comunes
        prefijos_a_eliminar = [
            "Historia clínica:",
            "Historia clínica generada:",
            "## HISTORIA CLÍNICA GENERADA:",
            "HISTORIA CLÍNICA:",
            "Informe clínico:",
        ]
        
        for prefijo in prefijos_a_eliminar:
            if texto.startswith(prefijo):
                texto = texto[len(prefijo):].strip()
        
        # Eliminar posibles comillas al inicio/final
        if texto.startswith('"') and texto.endswith('"'):
            texto = texto[1:-1]
        
        # Eliminar saltos de línea excesivos
        while "\n\n\n" in texto:
            texto = texto.replace("\n\n\n", "\n\n")
        
        return texto
    
    def generar_lote(self, prompts: List[str], temperaturas: List[float] = None) -> List[Optional[str]]:
        """
        Genera múltiples textos en lote.
        
        Args:
            prompts: Lista de prompts
            temperaturas: Lista opcional de temperaturas (si None, se usan aleatorias)
            
        Returns:
            Lista de textos generados (None si error)
        """
        resultados = []
        
        for i, prompt in enumerate(prompts):
            temp = temperaturas[i] if temperaturas and i < len(temperaturas) else None
            texto = self.generar(prompt, temp)
            resultados.append(texto)
            
            # Pequeña pausa entre generaciones para no saturar
            if i < len(prompts) - 1:
                time.sleep(0.5)
        
        return resultados
    
    def generar_con_reintento(self, prompt: str, max_intentos: int = 3) -> Optional[str]:
        """
        Genera texto con reintentos automáticos en caso de error.
        
        Args:
            prompt: El prompt para el modelo
            max_intentos: Número máximo de intentos
            
        Returns:
            Texto generado o None después de todos los intentos
        """
        for intento in range(max_intentos):
            resultado = self.generar(prompt)
            if resultado is not None and len(resultado) > 50:
                return resultado
            
            if intento < max_intentos - 1:
                wait_time = 2 ** intento  # Backoff exponencial: 1, 2, 4 segundos
                print(f"     Reintentando en {wait_time}s... (intento {intento + 2}/{max_intentos})")
                time.sleep(wait_time)
        
        print(f"  ❌ Falló después de {max_intentos} intentos")
        return None
    
    def test_generacion(self, prompt_test: str = None) -> bool:
        """
        Prueba una generación corta para verificar que todo funciona.
        
        Returns:
            True si la generación fue exitosa, False en caso contrario
        """
        if prompt_test is None:
            prompt_test = "Eres un médico. Genera una frase de prueba: 'Todo funciona correctamente.'"
        
        print("\n🔧 Probando generación con Ollama...")
        resultado = self.generar(prompt_test, temperatura=0.5)
        
        if resultado:
            print(f"   ✅ Generación exitosa: {resultado[:100]}...")
            return True
        else:
            print("   ❌ Generación fallida")
            return False


# ==========================================
# EJECUCIÓN DIRECTA PARA PRUEBAS
# ==========================================
if __name__ == "__main__":
    print("\n" + "="*50)
    print("Prueba del Generador Ollama")
    print("="*50)
    
    # Crear generador
    generador = OllamaGenerator()
    
    # Probar generación simple
    prompt_prueba = """Eres un médico intensivista. Genera una breve historia clínica de ejemplo:

Paciente de 65 años, varón, procedente de Urgencias.
Motivo: insuficiencia respiratoria aguda.
Diagnóstico: Neumonía bilateral.

Genera la historia clínica en texto libre:"""
    
    print("\n📝 Generando historia de prueba...")
    resultado = generador.generar_con_reintento(prompt_prueba)
    
    if resultado:
        print("\n" + "="*50)
        print("RESULTADO:")
        print("="*50)
        print(resultado)
        print("\n✅ Prueba completada con éxito")
    else:
        print("\n❌ Prueba fallida. Verifica que Ollama está corriendo.")
        print("   Comandos útiles:")
        print("   - ollama serve    # Iniciar servidor Ollama")
        print("   - ollama pull qwen3   # Descargar modelo")
        print("   - ollama list     # Ver modelos instalados")
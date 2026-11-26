# config.py
"""Configuración global del pipeline de datos sintéticos
   Usando Ollama con qwen3
   Temperatura aleatoria entre 0.5 y 1.25 para variabilidad natural
"""

from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict
import random


@dataclass
class Config:
    """Configuración del pipeline de datos sintéticos"""
    
    # ==========================================
    # RUTAS
    # ==========================================
    CARPETA_SEMILLAS: Path = Path("./semillas")
    CARPETA_SALIDA: Path = Path("./salida")
    CARPETA_SINTETICOS: Path = Path("./salida/sinteticos")
    CARPETA_TEST: Path = Path("./salida/test_cegado")
    
    # ==========================================
    # PARÁMETROS DE GENERACIÓN CON OLLAMA
    # ==========================================
    N_SINTETICOS: int = 1000
    
    # Modelo Ollama
    MODELO_OLLAMA: str = "llama3.2:latest"
    OLLAMA_HOST: str = "http://127.0.0.1:11434"
    
    # Temperatura: aleatoria entre 0.5 y 1.25 para variabilidad natural
    TEMPERATURA_MIN: float = 0.5
    TEMPERATURA_MAX: float = 1.25
    
    # Tokens máximos (opcional, Ollama tiene su propio límite por defecto)
    MAX_TOKENES: int = 800
    
    # ==========================================
    # MÉTODO PARA TEMPERATURA ALEATORIA
    # ==========================================
    def get_temperatura_aleatoria(self) -> float:
        """Devuelve temperatura aleatoria entre min y max"""
        return random.uniform(self.TEMPERATURA_MIN, self.TEMPERATURA_MAX)
    
    # ==========================================
    # LAS 7 VARIABLES DEL ESTUDIO
    # ==========================================
    VARIABLES: List[str] = field(default_factory=lambda: [
        "edad", "sexo", "fecha_ingreso_uci", "fecha_alta_uci",
        "motivo_ingreso", "diagnostico", "procedencia"
    ])
    
    # ==========================================
    # RANGOS PARA VARIABLES DEMOGRÁFICAS
    # ==========================================
    EDADES: List[int] = field(default_factory=lambda: list(range(16, 99)))
    SEXOS: List[str] = field(default_factory=lambda: ["varón", "mujer"])
    
    # ==========================================
    # ORÍGENES / PROCEDENCIAS
    # ==========================================
    PROCEDENCIAS: List[str] = field(default_factory=lambda: [
        "Urgencias", "Quirófano", "Planta de Medicina Interna",
        "Planta de Cardiología", "Planta de Neumología", "Planta de Neurología",
        "Vía pública (SAMUR)", "Domicilio", "Otro centro hospitalario",
        "Consulta externa", "UCI de otro centro", "Residencia geriátrica"
    ])
    
    # ==========================================
    # MOTIVOS DE INGRESO (ACCIDENTES, EVENTOS AGUDOS)
    # ==========================================
    MOTIVOS_INGRESO: List[str] = field(default_factory=lambda: [
        # Accidentes
        "accidente de tráfico con politraumatismo",
        "caída desde altura", 
        "accidente laboral con traumatismo severo",
        "ahogamiento / casi ahogamiento",
        "quemadura grave (>20% SCQ)",
        "electrocución severa",
        "herida por arma blanca",
        "herida por arma de fuego",
        "aplastamiento por atropello",
        "accidente de moto con TCE",
        
        # Eventos cardiovasculares agudos
        "parada cardiorrespiratoria extrahospitalaria",
        "síncope de origen cardíaco",
        "dolor torácico agudo",
        "palpitaciones con inestabilidad hemodinámica",
        "edema agudo de pulmón",
        "shock cardiogénico",
        "disección aórtica aguda",
        "taponamiento cardíaco",
        
        # Eventos neurológicos agudos
        "pérdida súbita de conciencia",
        "déficit motor agudo (hemiplejía)",
        "convulsiones tónico-clónicas generalizadas",
        "estatus epiléptico",
        "cefalea súbita en trueno",
        "alteración del lenguaje (afasia)",
        "traumatismo craneoencefálico severo",
        
        # Otras causas agudas
        "insuficiencia respiratoria aguda",
        "shock séptico",
        "shock hemorrágico",
        "insuficiencia cardíaca descompensada",
        "hemorragia digestiva alta masiva",
        "hemorragia digestiva baja severa",
        "intoxicación medicamentosa aguda",
        "reacción anafiláctica severa"
    ])
    
    # ==========================================
    # DIAGNÓSTICOS CARDIOVASCULARES
    # ==========================================
    DIAGNOSTICOS_CARDIOVASCULARES: List[str] = field(default_factory=lambda: [
        "IAMCST anterior", "IAMCST inferior", "IAMCST lateral", "IAMCST posterior",
        "SCASEST de alto riesgo", "angina inestable refractaria",
        "insuficiencia cardíaca con fracción de eyección reducida (ICFER)",
        "insuficiencia cardíaca con FE preservada (ICFEp)",
        "miocardiopatía dilatada", "miocardiopatía hipertrófica",
        "miocarditis aguda fulminante", "endocarditis infecciosa",
        "estenosis aórtica severa", "insuficiencia aórtica severa",
        "fibrilación auricular de alto riesgo", "taquicardia ventricular sostenida",
        "disección aórtica tipo A", "disección aórtica tipo B",
        "tromboembolismo pulmonar masivo", "síndrome de Takotsubo"
    ])
    
    # ==========================================
    # DIAGNÓSTICOS ONCOLÓGICOS
    # ==========================================
    DIAGNOSTICOS_ONCOLOGICOS: List[str] = field(default_factory=lambda: [
        "carcinoma de pulmón no microcítico (CPNM) estadio IV",
        "carcinoma microcítico de pulmón", "mesotelioma pleural",
        "adenocarcinoma colorrectal metastásico", "cáncer de páncreas localmente avanzado",
        "carcinoma hepatocelular", "colangiocarcinoma intrahepático",
        "glioblastoma multiforme (GBM)", "astrocitoma grado IV",
        "metástasis cerebrales múltiples", "linfoma primario del SNC",
        "leucemia mieloide aguda (LMA)", "linfoma difuso de célula grande B",
        "mieloma múltiple en recaída"
    ])
    
    # ==========================================
    # DIAGNÓSTICOS NEUROLÓGICOS
    # ==========================================
    DIAGNOSTICOS_NEUROLOGICOS: List[str] = field(default_factory=lambda: [
        "ictus isquémico extenso (ACM media)", "infarto maligno de ACM",
        "hemorragia intraparenquimatosa espontánea",
        "hemorragia subaracnoidea por aneurisma (grado IV-V)",
        "trombosis venosa cerebral profunda", "TCE grave con hematoma subdural",
        "TCE con contusión hemorrágica múltiple", "lesión axonal difusa",
        "estatus epiléptico convulsivo refractario", "encefalitis herpética",
        "absceso cerebral", "síndrome de Guillain-Barré con fallo respiratorio",
        "miastenia gravis en crisis", "ELA avanzada con afectación bulbar",
        "meningitis bacteriana aguda grave", "encefalopatía metabólica severa"
    ])
    
    # ==========================================
    # DIAGNÓSTICOS RESPIRATORIOS
    # ==========================================
    DIAGNOSTICOS_RESPIRATORIOS: List[str] = field(default_factory=lambda: [
        "neumonía adquirida en la comunidad grave", "neumonía nosocomial",
        "neumonía asociada a ventilación mecánica (NAVM)",
        "neumonía por SARS-CoV-2 severa", "SDRA severo", "SDRA moderado",
        "EPOC exacerbado grave con hipercapnia", "estatus asmático",
        "neumotórax a tensión", "hemotórax masivo", "hemorragia alveolar difusa"
    ])
    
    # ==========================================
    # DIAGNÓSTICOS DIGESTIVOS
    # ==========================================
    DIAGNOSTICOS_DIGESTIVOS: List[str] = field(default_factory=lambda: [
        "pancreatitis aguda grave", "pancreatitis necrohemorrágica",
        "peritonitis fecal", "isquemia mesentérica aguda", "perforación intestinal",
        "hemorragia digestiva alta masiva", "fallo hepático fulminante",
        "encefalopatía hepática grado IV", "colangitis aguda supurativa"
    ])
    
    # ==========================================
    # DIAGNÓSTICOS DE SEPSIS
    # ==========================================
    DIAGNOSTICOS_SEPSIS: List[str] = field(default_factory=lambda: [
        "sepsis de origen urinario", "shock séptico de origen urinario",
        "sepsis de origen biliar", "sepsis de origen respiratorio",
        "sepsis de origen intraabdominal", "sepsis de foco desconocido",
        "shock séptico postquirúrgico", "endocarditis infecciosa con sepsis"
    ])
    
    # ==========================================
    # DIAGNÓSTICOS TRAUMATOLÓGICOS
    # ==========================================
    DIAGNOSTICOS_TRAUMATOLOGICOS: List[str] = field(default_factory=lambda: [
        "politraumatismo severo (ISS > 25)", "traumatismo torácico cerrado inestable",
        "traumatismo abdominal abierto", "traumatismo pélvico inestable",
        "volet costal", "contusión pulmonar bilateral", "síndrome de aplastamiento",
        "gran quemado (>20% SCQ)", "quemadura de vía aérea"
    ])
    
    # ==========================================
    # DIAGNÓSTICOS METABÓLICOS
    # ==========================================
    DIAGNOSTICOS_METABOLICOS: List[str] = field(default_factory=lambda: [
        "cetoacidosis diabética grave", "estado hiperosmolar hiperglucémico",
        "tormenta tiroidea", "coma mixedematoso", "crisis adrenal aguda",
        "fracaso renal agudo anúrico", "rabdomiólisis severa",
        "hiperpotasemia con alteraciones ECG", "hiponatremia severa sintomática"
    ])
    
    # ==========================================
    # AGREGAR TODOS LOS DIAGNÓSTICOS
    # ==========================================
    @property
    def DIAGNOSTICOS_TOTALES(self) -> List[str]:
        """Combina todos los diagnósticos en una sola lista"""
        return (
            self.DIAGNOSTICOS_CARDIOVASCULARES +
            self.DIAGNOSTICOS_ONCOLOGICOS +
            self.DIAGNOSTICOS_NEUROLOGICOS +
            self.DIAGNOSTICOS_RESPIRATORIOS +
            self.DIAGNOSTICOS_DIGESTIVOS +
            self.DIAGNOSTICOS_SEPSIS +
            self.DIAGNOSTICOS_TRAUMATOLOGICOS +
            self.DIAGNOSTICOS_METABOLICOS
        )
    
    # ==========================================
    # DICCIONARIO PARA INYECCIÓN DE VARIABILIDAD
    # ==========================================
    @property
    def RANGOS_VARIABLES(self) -> Dict:
        """Diccionario completo para inyección de variabilidad"""
        return {
            "edad": self.EDADES,
            "sexo": self.SEXOS,
            "procedencia": self.PROCEDENCIAS,
            "motivo_ingreso": self.MOTIVOS_INGRESO,
            "diagnostico": self.DIAGNOSTICOS_TOTALES
        }
    
    # ==========================================
    # MEGA-PROMPT TEMPLATE
    # ==========================================
    MEGA_PROMPT_TEMPLATE: str = """Eres un médico intensivista senior en una UCI de un hospital de tercer nivel en España.

    ## TAREA:
    Generar una historia clínica REALISTA en formato texto libre, siguiendo EXACTAMENTE el estilo del ejemplo proporcionado.

    ## VARIABLES OBLIGATORIAS A INCLUIR (de forma natural en el texto):
    - Edad: {edad} años
    - Sexo: {sexo}
    - Procedencia: {procedencia}
    - Fecha ingreso UCI: {fecha_ingreso}
    - Fecha alta UCI: {fecha_alta}
    - Motivo ingreso: {motivo_ingreso}
    - Diagnóstico principal: {diagnostico}

    ## REGLAS ESTRICTAS:
    1. NO uses nombres propios de pacientes, familiares ni médicos
    2. El sexo debe deducirse del contexto (ej: "varón de X años" o "mujer de X años")
    3. Las fechas deben aparecer de forma natural en el texto
    4. Usa terminología médica realista y acrónimos habituales (HTA, DM2, EPOC, IAM, IC, FA, TCE, VMNI, PCR)
    5. Introduce el diagnóstico principal de forma natural en la narrativa
    6. Si fecha_alta = "EXITUS", indica que el paciente falleció
    7. Mantén el MISMO estilo, formato y extensión que el ejemplo proporcionado
    8. IMPRIME SOLO la historia clínica, sin explicaciones adicionales

    ## EJEMPLO DE ESTILO (sigue EXACTAMENTE este formato):
    {semilla_texto}

    ## HISTORIA CLÍNICA GENERADA:"""
    
    def construir_mega_prompt(self, semilla_texto: str, variante: Dict) -> str:
        """Construye el mega-prompt completo con todas las variables"""
        return self.MEGA_PROMPT_TEMPLATE.format(
            edad=variante["edad"],
            sexo=variante["sexo"],
            procedencia=variante["procedencia"],
            fecha_ingreso=variante["fecha_ingreso_uci"],
            fecha_alta=variante["fecha_alta_uci"],
            motivo_ingreso=variante["motivo_ingreso"],
            diagnostico=variante["diagnostico"],
            semilla_texto=semilla_texto
        )
    
    def __post_init__(self):
        """Crea carpetas necesarias y muestra resumen"""
        self.CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)
        self.CARPETA_SINTETICOS.mkdir(parents=True, exist_ok=True)
        self.CARPETA_TEST.mkdir(parents=True, exist_ok=True)
        
        print(f"✅ Configuración cargada:")
        print(f"   - Modelo Ollama: {self.MODELO_OLLAMA}")
        print(f"   - Temperatura aleatoria: {self.TEMPERATURA_MIN} - {self.TEMPERATURA_MAX}")
        print(f"   - Total diagnósticos: {len(self.DIAGNOSTICOS_TOTALES)}")
        print(f"   - Total a generar: {self.N_SINTETICOS} historias")


# Instancia global para usar en otros módulos
config = Config()


# ==========================================
# EJECUCIÓN DIRECTA PARA PRUEBAS
# ==========================================
if __name__ == "__main__":
    print("\n" + "="*50)
    print("Verificación de Configuración")
    print("="*50)
    
    # Mostrar estadísticas de diagnósticos por categoría
    print(f"\n📊 DIAGNÓSTICOS POR CATEGORÍA:")
    print(f"   - Cardiovasculares: {len(config.DIAGNOSTICOS_CARDIOVASCULARES)}")
    print(f"   - Oncológicos: {len(config.DIAGNOSTICOS_ONCOLOGICOS)}")
    print(f"   - Neurológicos: {len(config.DIAGNOSTICOS_NEUROLOGICOS)}")
    print(f"   - Respiratorios: {len(config.DIAGNOSTICOS_RESPIRATORIOS)}")
    print(f"   - Digestivos: {len(config.DIAGNOSTICOS_DIGESTIVOS)}")
    print(f"   - Sepsis: {len(config.DIAGNOSTICOS_SEPSIS)}")
    print(f"   - Traumatológicos: {len(config.DIAGNOSTICOS_TRAUMATOLOGICOS)}")
    print(f"   - Metabólicos: {len(config.DIAGNOSTICOS_METABOLICOS)}")
    print(f"   - TOTAL: {len(config.DIAGNOSTICOS_TOTALES)}")
    
    print(f"\n📋 MOTIVOS DE INGRESO: {len(config.MOTIVOS_INGRESO)}")
    print(f"📍 PROCEDENCIAS: {len(config.PROCEDENCIAS)}")
    
    # Mostrar algunos ejemplos
    print(f"\n🔬 EJEMPLOS DE DIAGNÓSTICOS:")
    print(f"   - Cardio: {config.DIAGNOSTICOS_CARDIOVASCULARES[0]}")
    print(f"   - Oncológico: {config.DIAGNOSTICOS_ONCOLOGICOS[0]}")
    print(f"   - Neurológico: {config.DIAGNOSTICOS_NEUROLOGICOS[0]}")
    
    # Verificar temperatura aleatoria
    print(f"\n🌡️ PRUEBA DE TEMPERATURA ALEATORIA (5 muestras):")
    for _ in range(5):
        print(f"   - {config.get_temperatura_aleatoria():.2f}")
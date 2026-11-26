from clinical_evaluator_plausibility import ClinicalEvaluatorPlausibility

def main():
    METADATA_PATH = "salida/dataset_metadatos_final.json"
    MODEL_NAME = "meditron"  # Cambiar según modelo
    SAMPLE_SIZE = 200
    RANDOM_SEED = 42
    
    # Lista de prompts a ejecutar
    PROMPT_VERSIONS = ["v1_estandar", "v2_estricto", "v3_neutro", "v4_fewshot"]
    
    print("🚀 INICIANDO VALIDACIÓN DE PLAUSIBILIDAD CON MÚLTIPLES PROMPTS")
    print(f"📁 Metadatos: {METADATA_PATH}")
    print(f"🤖 Modelo: {MODEL_NAME}")
    print(f"🔢 Muestra: {SAMPLE_SIZE}")
    print(f"📝 Prompts: {len(PROMPT_VERSIONS)}")
    print()
    
    for prompt_version in PROMPT_VERSIONS:
        print("="*70)
        print(f"🔄 Ejecutando con prompt: {prompt_version}")
        print("="*70)
        
        evaluator = ClinicalEvaluatorPlausibility(
            metadata_path=METADATA_PATH,
            model_name=MODEL_NAME,
            prompt_version=prompt_version,
            delay_between_calls=1
        )
        
        evaluator.evaluate_plausibility(sample_size=SAMPLE_SIZE, random_seed=RANDOM_SEED)
        evaluator.save_results()
        evaluator.print_summary()
        print()
    
    print("\n✨ TODAS LAS EJECUCIONES COMPLETADAS")

if __name__ == "__main__":
    main()
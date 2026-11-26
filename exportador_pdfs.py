# exportador_pdfs.py
"""Exporta cada historia clínica sintética como PDF individual (texto libre)"""

from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, List
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT, TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os


class ExportadorPDF:
    """
    Exporta texto clínico a PDF con formato profesional.
    Similar al estilo de los PDFs semilla originales.
    """
    
    def __init__(self, carpeta_destino: Path):
        """
        Inicializa el exportador.
        
        Args:
            carpeta_destino: Carpeta donde se guardarán los PDFs
        """
        self.carpeta = Path(carpeta_destino)
        self.carpeta.mkdir(parents=True, exist_ok=True)
        
        # Intentar registrar fuentes para mejor soporte español
        try:
            # Para Windows
            font_paths = [
                "C:/Windows/Fonts/arial.ttf",
                "C:/Windows/Fonts/calibri.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                "/System/Library/Fonts/Helvetica.ttc"
            ]
            for font_path in font_paths:
                if os.path.exists(font_path):
                    pdfmetrics.registerFont(TTFont('CustomFont', font_path))
                    self.font_name = 'CustomFont'
                    break
            else:
                self.font_name = 'Helvetica'
        except:
            self.font_name = 'Helvetica'
    
    def exportar(self, texto: str, nombre: str, metadatos: Optional[Dict] = None) -> Path:
        """
        Exporta un texto clínico a PDF.
        
        Args:
            texto: Texto del informe clínico
            nombre: Nombre del archivo (sin extensión)
            metadatos: Diccionario con metadatos opcionales (id, semilla, etc.)
        
        Returns:
            Ruta al archivo PDF generado
        """
        pdf_path = self.carpeta / f"{nombre}.pdf"
        
        # Crear documento
        doc = SimpleDocTemplate(
            str(pdf_path),
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm,
            title=nombre,
            author="Synthetic Data Pipeline",
            subject="Historia Clínica Sintética UCI"
        )
        
        # Estilos
        styles = getSampleStyleSheet()
        
        # Estilo para el título
        estilo_titulo = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontSize=14,
            alignment=TA_CENTER,
            spaceAfter=20,
            fontName=self.font_name
        )
        
        # Estilo para el texto clínico
        estilo_clinico = ParagraphStyle(
            'ClinicalText',
            parent=styles['Normal'],
            fontSize=11,
            leading=14,
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            fontName=self.font_name
        )
        
        # Estilo para metadatos
        estilo_meta = ParagraphStyle(
            'Metadata',
            parent=styles['Italic'],
            fontSize=9,
            alignment=TA_LEFT,
            textColor='gray',
            spaceAfter=15,
            fontName=self.font_name
        )
        
        # Estilo para el pie de página
        estilo_footer = ParagraphStyle(
            'Footer',
            parent=styles['Italic'],
            fontSize=8,
            alignment=TA_CENTER,
            textColor='gray',
            spaceBefore=20,
            fontName=self.font_name
        )
        
        # Construir contenido
        story = []
        
        # Título
        story.append(Paragraph("<b>INFORME CLÍNICO - UNIDAD DE CUIDADOS INTENSIVOS</b>", estilo_titulo))
        
        # Metadatos (si existen)
        if metadatos:
            meta_lines = []
            if 'id_sintetico' in metadatos:
                meta_lines.append(f"ID: {metadatos['id_sintetico']}")
            if 'semilla_base' in metadatos:
                meta_lines.append(f"Basado en: {metadatos['semilla_base']}")
            if 'fecha_generacion' in metadatos:
                meta_lines.append(f"Generado: {metadatos['fecha_generacion']}")
            if 'temperatura' in metadatos:
                meta_lines.append(f"Temperatura: {metadatos['temperatura']:.2f}")
            
            if meta_lines:
                meta_text = " | ".join(meta_lines)
                story.append(Paragraph(meta_text, estilo_meta))
        
        story.append(Spacer(1, 0.2*cm))
        
        # Línea separadora
        story.append(Paragraph("<hr size='1'/>", styles['Normal']))
        story.append(Spacer(1, 0.3*cm))
        
        # Contenido del informe (preservando estructura)
        # Dividir por saltos de línea y procesar cada párrafo
        lineas = texto.split('\n')
        
        for linea in lineas:
            linea = linea.strip()
            if not linea:
                story.append(Spacer(1, 0.1*cm))
                continue
            
            # Escapar caracteres especiales para ReportLab
            linea_escapada = self._escapar_html(linea)
            
            # Detectar si es un encabezado (comienza con mayúscula y termina con :)
            if linea_escapada.endswith(':') and linea_escapada[0].isupper():
                estilo_encabezado = ParagraphStyle(
                    'Header',
                    parent=estilo_clinico,
                    fontName=self.font_name,
                    fontSize=11,
                    alignment=TA_LEFT,
                    spaceAfter=6,
                    spaceBefore=12
                )
                story.append(Paragraph(f"<b>{linea_escapada}</b>", estilo_encabezado))
            else:
                story.append(Paragraph(linea_escapada, estilo_clinico))
        
        # Pie de página
        story.append(Spacer(1, 1*cm))
        story.append(Paragraph(
            "<i>Documento generado sintéticamente para investigación. "
            "No contiene datos reales de pacientes.</i>",
            estilo_footer
        ))
        
        # Generar PDF
        doc.build(story)
        
        return pdf_path
    
    def _escapar_html(self, texto: str) -> str:
        """
        Escapa caracteres especiales para ReportLab.
        
        Args:
            texto: Texto a escapar
            
        Returns:
            Texto escapado
        """
        # Reemplazar caracteres especiales
        escape_chars = {
            'á': '&aacute;', 'é': '&eacute;', 'í': '&iacute;',
            'ó': '&oacute;', 'ú': '&uacute;', 'ñ': '&ntilde;',
            'Á': '&Aacute;', 'É': '&Eacute;', 'Í': '&Iacute;',
            'Ó': '&Oacute;', 'Ú': '&Uacute;', 'Ñ': '&Ntilde;',
            'ü': '&uuml;', 'Ü': '&Uuml;',
            '¿': '&iquest;', '¡': '&iexcl;',
            '€': '&euro;', '°': '&deg;'
        }
        
        for char, replacement in escape_chars.items():
            texto = texto.replace(char, replacement)
        
        # Escapar caracteres HTML conflictivos
        texto = texto.replace('&', '&amp;')  # Esto debe ir antes que los demás
        texto = texto.replace('<', '&lt;')
        texto = texto.replace('>', '&gt;')
        
        # Revertir &amp; para los caracteres que ya reemplazamos
        for char, replacement in escape_chars.items():
            if '&' in replacement:
                texto = texto.replace(replacement.replace('&', '&amp;'), replacement)
        
        return texto
    
    def exportar_lote(self, textos: List[str], nombres: List[str], 
                      metadatos_lista: Optional[List[Dict]] = None) -> List[Path]:
        """
        Exporta múltiples textos a PDF.
        
        Args:
            textos: Lista de textos a exportar
            nombres: Lista de nombres de archivo
            metadatos_lista: Lista opcional de metadatos por archivo
        
        Returns:
            Lista de rutas de los PDFs generados
        """
        rutas = []
        total = len(textos)
        
        for i, (texto, nombre) in enumerate(zip(textos, nombres)):
            metadatos = metadatos_lista[i] if metadatos_lista else None
            ruta = self.exportar(texto, nombre, metadatos)
            rutas.append(ruta)
            
            if (i + 1) % 50 == 0 or (i + 1) == total:
                print(f"   📄 Exportados {i+1}/{total} PDFs")
        
        return rutas
    
    def exportar_con_metadatos_completos(self, registro: Dict) -> Path:
        """
        Exporta un registro completo (con texto y metadatos) a PDF.
        
        Args:
            registro: Diccionario con 'texto_clinico', 'id_sintetico', 'semilla_base', etc.
        
        Returns:
            Ruta al PDF generado
        """
        metadatos = {
            'id_sintetico': registro.get('id_sintetico', 'unknown'),
            'semilla_base': registro.get('semilla_base', 'unknown'),
            'fecha_generacion': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'temperatura': registro.get('temperatura', 0.7)
        }
        
        return self.exportar(
            texto=registro['texto_clinico'],
            nombre=registro['id_sintetico'],
            metadatos=metadatos
        )
    
    def exportar_lote_registros(self, registros: List[Dict]) -> List[Path]:
        """
        Exporta un lote de registros completos a PDF.
        
        Args:
            registros: Lista de diccionarios con los datos completos
        
        Returns:
            Lista de rutas de los PDFs generados
        """
        textos = [r['texto_clinico'] for r in registros]
        nombres = [r['id_sintetico'] for r in registros]
        
        metadatos_lista = [
            {
                'id_sintetico': r.get('id_sintetico', 'unknown'),
                'semilla_base': r.get('semilla_base', 'unknown'),
                'fecha_generacion': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'temperatura': r.get('temperatura', 0.7)
            }
            for r in registros
        ]
        
        return self.exportar_lote(textos, nombres, metadatos_lista)
    
    def obtener_resumen(self) -> Dict:
        """
        Obtiene un resumen de los PDFs exportados.
        
        Returns:
            Diccionario con información de la carpeta de salida
        """
        pdfs = list(self.carpeta.glob("*.pdf"))
        
        return {
            "carpeta": str(self.carpeta),
            "total_pdfs": len(pdfs),
            "tamaño_total_mb": sum(p.stat().st_size for p in pdfs) / (1024 * 1024),
            "archivos": [p.name for p in pdfs[:10]]  # Solo primeros 10
        }


# ==========================================
# EJECUCIÓN DIRECTA PARA PRUEBAS
# ==========================================
if __name__ == "__main__":
    from config import config
    
    print("\n" + "="*50)
    print("Prueba del Exportador de PDFs")
    print("="*50)
    
    # Crear exportador
    exportador = ExportadorPDF(config.CARPETA_SINTETICOS)
    
    # Texto de prueba
    texto_prueba = """Paciente de 65 años, varón, procedente de Urgencias.

**Motivo de ingreso:** Insuficiencia respiratoria aguda.

**Antecedentes personales:** 
- HTA de larga evolución
- DM2 diagnosticada hace 5 años
- EPOC estadio III

**Exploración física al ingreso:**
- TA: 145/90 mmHg
- FC: 110 lpm
- SatO2: 85% con aire ambiente
- FR: 28 rpm

**Pruebas complementarias:**
Gasometría arterial: pH 7.32, PaO2 55 mmHg, PaCO2 48 mmHg.

**Evolución:**
Se inicia oxigenoterapia de alto flujo y antibioterapia empírica.

**Diagnóstico principal:** Neumonía bilateral adquirida en la comunidad.

**Alta:** Tras 7 días de evolución favorable, se traslada a planta de hospitalización."""
    
    # Exportar PDF de prueba
    print("\n📝 Generando PDF de prueba...")
    
    metadatos = {
        'id_sintetico': 'TEST_001',
        'semilla_base': 'Hist1',
        'fecha_generacion': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'temperatura': 0.75
    }
    
    ruta = exportador.exportar(texto_prueba, "TEST_001", metadatos)
    
    if ruta.exists():
        print(f"   ✅ PDF generado: {ruta}")
        print(f"   📄 Tamaño: {ruta.stat().st_size / 1024:.1f} KB")
    else:
        print("   ❌ Error generando PDF")
    
    # Mostrar resumen
    resumen = exportador.obtener_resumen()
    print(f"\n📊 Resumen:")
    print(f"   - Carpeta: {resumen['carpeta']}")
    print(f"   - Total PDFs: {resumen['total_pdfs']}")
    if resumen['total_pdfs'] > 0:
        print(f"   - Últimos archivos: {resumen['archivos'][:5]}")
    
    print(f"\n✅ Prueba completada")
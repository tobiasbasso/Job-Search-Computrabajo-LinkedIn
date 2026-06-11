import time
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
# --- SOLUCIÓN DE GUARDADO ---
# Esto asegura que los archivos .txt se creen en la misma carpeta donde está este script
try:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    pass # Por si lo ejecutas en un entorno interactivo que no soporta __file__

# --- CONFIGURACIÓN DE DATOS ---
HORAS_ESPERA = 2
# PORCENTAJE_MINIMO = 15.0 # Equivale a encontrar ~4 palabras de tu lista

# NUEVO: Pega aquí el link (o links) exacto que copiaste de tu navegador.
# Asegúrate de que esté entre comillas. Puedes agregar más separados por comas.
# Entra en computrabajo y filtra las busquedas y una vez  filtrado agrega ese link a la lista.
URLS_BUSQUEDA = [
    "https://ar.computrabajo.com/trabajo-de-soporte-tecnico?pubdate=3",
    "https://ar.computrabajo.com/trabajo-de-soporte-en-cordoba-hibrido", 
    "https://ar.computrabajo.com/trabajo-de-desarrollo-en-remoto?pubdate=3", 
    "https://ar.computrabajo.com/trabajo-de-engineer?pubdate=7", 
    "https://ar.computrabajo.com/trabajo-de-python?pubdate=7", 
    
]
# Palabras para analizar dentro de la descripción
# Lista de palabras clave para evaluar la descripción del trabajo. Puedes agregar o quitar palabras según tus preferencias.
# Podes cargarle tu curriculum a una IA y que extraiga las palabras clave y asi agregarlas a la siguiente lista
PALABRAS_DESCRIPCION = [
    # Metodologías y Conceptos Generales
    "soporte it", "analista de sistemas", "gestion de tickets", "sla", "itil", "troubleshooting", 
    "analista", "soporte tecnico", "help desk", "networking", "telecommunications", "infrastructure",
    "ticketing", "service desk", "monitoring", "incident management", "problem management", 
    "change management", "it asset management", "knowledge base", "remote support", "on-site support", 
    "customer service", "it support specialist", "sistemas", "kpis", "métricas de rendimiento", 
    "dashboards", "informes", "análisis ad-hoc", "insights", "trabajo en equipo", "documentación", 
    "traducción técnica", "gestión de accesos", "inbound support", "remote desktop support",
    
    # Sistemas Operativos y Servidores
    "windows", "windows server", "macos", "linux", "active directory", "azure ad", "linux mint", 
    "ubuntu", "debian", "gpos", "entra ad", "np cloud", "np desktop",
    
    # Redes y Telecomunicaciones
    "vpn", "lan", "wifi", "tcp/ip", "vlans", "routers", "switches", "access points", "cisco ccna", 
    "comptia network+", "dns", "dhcp", "firewalls", "routing", "cisco", "fortinet", "unifi", 
    "azure virtual networks",
    
    # Herramientas y Ofimática
    "microsoft 365", "m365", "exchange online", "outlook", "teams", "onedrive", "chrome", "edge", 
    "firefox", "office 365", "sharepoint", "power bi", "excel", "word", "powerpoint", "etl", 
    "pentaho", "qlikview", "qliksense", "tableau", "data studio", "databricks", "sql", 
    "google sheets", "google workspace", "slack",
    
    # Virtualización, Nube y Contenedores
    "vmware", "virtualbox", "hyper-v", "cloud infrastructure", "vdi", "rdp", "aws", "azure", 
    "google cloud", "kubernetes",
    
    # Herramientas de Soporte Remoto, Gestión y MDM
    "jira", "servicenow", "zendesk", "remote desktop", "teamviewer", "anydesk", "splashtop", 
    "manageengine", "connectwise control", "procesos", "jira service management", "connectwise", 
    "autotask", "ninjaone", "intune", "jamf", "kandji", "backup", "disaster recovery", "datto", "veeam",
    
    # Automatización, Scripting y Desarrollo
    "powershell", "bash", "shell", "rest api", "json", "xml", "csv", "pl/sql", "java", "javascript", 
    "react", "git", "frontend", "rpa", "ia generativa", "llms", "prompt engineering", "python", 
    "ci/cd", "typescript", "infrastructure as code",
    
    # Datos y Análisis (Nueva categoría)
    "business intelligence", "data migration", "data warehouse", "data visualization", 
    "data cleansing", "data quality", "data collection", "data evaluation", "data annotation", 
    "machine learning", "statistics", "pairwise comparisons", "object tagging", "sql server", 
    "ssms", "microstrategy", "looker",
    
    # Seguridad y Certificaciones (Nueva categoría)
    "soc2", "iso 27001", "comptia security+", "comptia a+", "ms365 certifications",
    
    # Formación Académica (Nueva categoría)
    "ingeniería en informática", "ingeniería en sistemas", "computer science", "economics", 
    "finance", "matemáticas", "ciencias naturales", "information technology",
    
    # Idiomas
    "english", "spanish", "español", "inglés", "avanzado"
]
# carga el historial de enlaces para que no se repitan links de anteriores busquedas 
def cargar_historial_ct():
    """Carga los enlaces ya vistos para no repetirlos."""
    if os.path.exists("historial_ct.txt"):
        with open("historial_ct.txt", "r", encoding="utf-8") as f:
            return set(f.read().splitlines())
    return set()
def guardar_historial_ct(nuevos_enlaces):
    """Guarda los enlaces nuevos en el historial."""
    with open("historial_ct.txt", "a", encoding="utf-8") as f:
        for enlace in nuevos_enlaces:
            f.write(enlace + "\n")
# guarda los links de la nueva busqueda para que no se repitan
def buscar_en_computrabajo():
    ahora = datetime.now()
    fecha_hora_str = ahora.strftime("%Y-%m-%d_%H-%M")
    nombre_archivo = f"ct_resultados_links_{fecha_hora_str}.txt"
    enlaces_vistos = cargar_historial_ct()
    nuevos_enlaces = []
    print(f"\n[{ahora.strftime('%X')}] Iniciando lectura de enlaces proporcionados...")
    opciones = Options()
    opciones.add_argument("--window-size=1920,1080")
    # opciones.add_argument("--headless=new") # Descomentar para modo oculto luego
    driver = webdriver.Chrome(options=opciones)
    try:
        with open(nombre_archivo, "w", encoding="utf-8") as archivo_resultados:
            archivo_resultados.write(f"Resultados Computrabajo (Links Directos) - {fecha_hora_str}\n")
            archivo_resultados.write("-" * 60 + "\n\n")
            # 1. Recorremos los links que nos diste
            for i, search_url in enumerate(URLS_BUSQUEDA, 1):
                print(f"Explorando Link #{i}...")
                driver.get(search_url)
                time.sleep(5) # Esperar a que cargue la página
                ## 1. Recorremos los links que nos diste
            for i, search_url in enumerate(URLS_BUSQUEDA, 1):
                print(f"\nExplorando Link de Búsqueda #{i}...")
                driver.get(search_url)
                time.sleep(5) 
                enlaces_pagina = []
                pagina_actual = 1
                MAX_PAGINAS = 5 # Límite de seguridad para no iterar al infinito
                # --- NUEVO: Bucle para navegar por las páginas ---
                while pagina_actual <= MAX_PAGINAS:
                    print(f"  Recopilando ofertas de la página {pagina_actual}...")
                    # Extraer los enlaces de la página actual
                    job_links = driver.find_elements(By.XPATH, "//a[contains(@class, 'js-o-link')]")
                    for link in job_links:
                        url = link.get_attribute("href")
                        if url and url not in enlaces_vistos and url not in enlaces_pagina:
                            enlaces_pagina.append(url)
                    # Intentar buscar el botón "Siguiente"
                    try:
                        # Buscamos un enlace que contenga el texto 'Siguiente' o la clase 'next'
                        btn_siguiente = driver.find_elements(By.XPATH, "//a[contains(translate(., 'SIGUIENTE', 'siguiente'), 'siguiente') or contains(@class, 'next')]")
                        if btn_siguiente:
                            url_siguiente = btn_siguiente[0].get_attribute("href")
                            if url_siguiente:
                                print("    -> Botón 'Siguiente' detectado. Pasando a la siguiente página...")
                                driver.get(url_siguiente)
                                pagina_actual += 1
                                time.sleep(4) # Esperar a que cargue la nueva página
                            else:
                                break # El botón existe pero no tiene link, terminamos.
                        else:
                            print("    -> No hay más páginas (Fin de los resultados).")
                            break # No hay botón siguiente, salimos del bucle while.
                    except Exception as e:
                        print(f"    -> Error al intentar cambiar de página: {e}")
                        break
                print(f"  [Total recopilado] Se encontraron {len(enlaces_pagina)} ofertas nuevas para analizar.")
                # 3. Analizar descripciones (Este código se mantiene IGUAL)
                for url_trabajo in enlaces_pagina:
                    driver.get(url_trabajo)
                    # ... (aquí sigue el resto de tu código que extrae el texto y calcula el porcentaje) 
                # 3. Analizar descripciones
                for url_trabajo in enlaces_pagina:
                    driver.get(url_trabajo)
                    time.sleep(3) # Pausa humana
                    try:
                        texto_pagina = driver.find_element(By.TAG_NAME, "body").text.lower()
                    except:
                        continue # Si hay un error cargando el texto, salta al siguiente
                    palabras_encontradas = sum(1 for kw in PALABRAS_DESCRIPCION if kw in texto_pagina)
                    porcentaje = palabras_encontradas
                    print(f"    Evaluando oferta: {porcentaje:.0f}% ({palabras_encontradas} palabras)")
                    # el porcentaje se calcula con la cantidad de palabras clave encontradas, es asi para que puedas agregar todas las palabras clave que
                    #  quieras sin tener que preocuparte por el porcentaje, simplemente se guarda si encuentra 10 o mas palabras clave en la descripcion del trabajo, 
                    # podes ajustar ese numero a tu preferencia. 
                    if porcentaje >= 8:
                        print(f"      -> ¡Match Guardado! URL: {url_trabajo}")
                        archivo_resultados.write(f"Coincidencia: {porcentaje:.0f}% ({palabras_encontradas} palabras)\n")
                        archivo_resultados.write(f"Enlace: {url_trabajo}\n\n")
                        
                        nuevos_enlaces.append(url_trabajo)
                        enlaces_vistos.add(url_trabajo)
    except Exception as e:
        print(f"Ocurrió un error en la navegación: {e}")
    finally:
        guardar_historial_ct(nuevos_enlaces)
        driver.quit()
        # Si no encontró nada que supere el mínimo, lo avisa y borra el archivo vacío
        if not nuevos_enlaces:
            print(f"No se encontraron ofertas que superen el {15}%.")
            if os.path.exists(nombre_archivo):
                os.remove(nombre_archivo)
        else:
            print(f"Búsqueda finalizada. ¡{len(nuevos_enlaces)} resultados guardados en {nombre_archivo}!")
# --- BUCLE PRINCIPAL ---
# Una vez que termine el ciclo dependiendo de la cantidad de horas que hayas elegido, el bot se volvera a ejecutar y buscara nuevas ofertas.
if __name__ == "__main__":
    print("Iniciando Bot. Presiona Ctrl+C en la consola para detenerlo.")
    while True:
        buscar_en_computrabajo()
        print(f"Durmiendo por {HORAS_ESPERA} horas...\n")
        time.sleep(HORAS_ESPERA * 3600)
import time
import re
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

# --- SOLUCIÓN DE GUARDADO ---
# Esto asegura que los archivos .txt se creen en la misma carpeta donde está este script
try:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    pass

# --- CONFIGURACIÓN DE TUS DATOS ---
# Cargar Email y Contrasena de LinkedIn
LINKEDIN_USUARIO = ""
LINKEDIN_CLAVE = ""
HORAS_ESPERA = 1

# NUEVO: Pega aquí el link (o links) exacto que copiaste de tu navegador de LinkedIn.
# (Asegúrate de copiar el link de la primera página de resultados)
# Para agregar los links y que la busqueda sea mas precisa, ingresa en linkedin y realiza busquedas con los filtros que quieras 
# (ubicacion, tipo de empleo, experiencia, etc) y luego copia el link de la pagina de resultados y pegalo en esta lista. Puedes agregar tantos links como quieras.
URLS_BUSQUEDA = [
    "https://www.linkedin.com/jobs/search/?currentJobId=4401308579&f_AL=true&f_EA=true&f_TPR=r604800&f_WT=2&geoId=91000011&keywords=soporte&origin=JOB_SEARCH_PAGE_JOB_FILTER&refresh=true&sortBy=R",
]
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
    
    # Datos y Análisis
    "business intelligence", "data migration", "data warehouse", "data visualization", 
    "data cleansing", "data quality", "data collection", "data evaluation", "data annotation", 
    "machine learning", "statistics", "pairwise comparisons", "object tagging", "sql server", 
    "ssms", "microstrategy", "looker",
    
    # Seguridad y Certificaciones
    "soc2", "iso 27001", "comptia security+", "comptia a+", "ms365 certifications",
    
    # Formación Académica
    "ingeniería en informática", "ingeniería en sistemas", "computer science", "economics", 
    "finance", "matemáticas", "ciencias naturales", "information technology",
    
    # Idiomas
    "english", "spanish", "español", "inglés", "avanzado"
]

# carga el historial de enlaces para que no se repitan links de anteriores busquedas 
def cargar_historial():
    if os.path.exists("historial_enlaces.txt"):
        with open("historial_enlaces.txt", "r", encoding="utf-8") as f:
            return set(f.read().splitlines())
    return set()
# guarda los links de la nueva busqueda para que no se repitan
def guardar_historial(nuevos_enlaces):
    with open("historial_enlaces.txt", "a", encoding="utf-8") as f:
        for enlace in nuevos_enlaces:
            f.write(enlace + "\n")
# Aca comienza la busqueda de empleos, se inicia el navegador, se loguea en linkedin, se recorren los 
# links de busqueda, se extraen los links de cada oferta, se evalua cada oferta y si cumple con los requisitos se guarda en un archivo .txt
def buscar_empleos():
    ahora = datetime.now()
    fecha_hora_str = ahora.strftime("%Y-%m-%d_%H-%M")
    nombre_archivo = f"empleos_linkedin_links_{fecha_hora_str}.txt"
    
    enlaces_vistos = cargar_historial()
    nuevos_enlaces_historial = []
    
    print(f"\n[{ahora.strftime('%X')}] Iniciando bot de LinkedIn...")
    
    opciones = Options()
    opciones.add_argument("--window-size=1920,1080")
    driver = webdriver.Chrome(options=opciones) 

    try:
        # 1. Iniciar sesión en LinkedIn
        print("  Iniciando sesión en LinkedIn...")
        driver.get("https://www.linkedin.com/login")
        # en caso de que no carguen correctamente los campos de usuario y contraseña, hay que cambiar el ID con los campos que aparecen al seleccionar inspeccionar en
        #  el campo de usuario y contrasena y buscar el ID correspondiente y modificarlo, suele cambiar seguido!
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "«r3»"))).send_keys(LINKEDIN_USUARIO)
        # lo mismo para la contrasena
        driver.find_element(By.ID, "«r4»").send_keys(LINKEDIN_CLAVE, Keys.RETURN)
        time.sleep(5)

        with open(nombre_archivo, "w", encoding="utf-8") as archivo_resultados:
            archivo_resultados.write(f"Resultados de alta coincidencia LinkedIn - {fecha_hora_str}\n")
            archivo_resultados.write("-" * 60 + "\n\n")

            # 2. Recorremos los links proporcionados y sus páginas
            for i, base_url in enumerate(URLS_BUSQUEDA, 1):
                print(f"\nExplorando Link de Búsqueda #{i}...")
                
                enlaces_pagina = []
                pagina_actual = 0
                MAX_PAGINAS = 5 # Límite de seguridad para que no te bloqueen la cuenta como bot
                
                while pagina_actual < MAX_PAGINAS:
                    print(f"  Recopilando ofertas de la página {pagina_actual + 1}...")
                    
                    # Generamos la URL de la página actual (0, 25, 50, 75...)
                    if "&start=" not in base_url:
                        search_url = f"{base_url}&start={pagina_actual * 25}"
                    else:
                        search_url = base_url
                        MAX_PAGINAS = 1 # Si pegaste un link que ya tiene "start", solo lee esa página
                    
                    driver.get(search_url)
                    time.sleep(5) 

                    # Extraer enlaces de la página de resultados
                    job_links = driver.find_elements(By.XPATH, "//a[contains(@href, '/jobs/view/')]")
                    
                    nuevos_en_esta_pagina = 0
                    for link in job_links:
                        url = link.get_attribute("href").split("?")[0] # Limpiamos la URL
                        if url not in enlaces_vistos and url not in enlaces_pagina:
                            enlaces_pagina.append(url)
                            nuevos_en_esta_pagina += 1
                    
                    if nuevos_en_esta_pagina == 0:
                        print("    -> No se encontraron más ofertas nuevas (Fin de resultados).")
                        break # Salimos del while si ya no hay más trabajos
                    
                    pagina_actual += 1

                print(f"  [Total recopilado] Se evaluarán {len(enlaces_pagina)} ofertas nuevas.")

                # 3. Analizar cada trabajo individualmente
                for url_trabajo in enlaces_pagina:
                    driver.get(url_trabajo)
                    time.sleep(7) # Pausa crucial para cargar el perfil y no ser bloqueados, aumentar el numero si te bloquean por actividad sospechosa
                    
                    try:
                        texto_pagina = driver.find_element(By.TAG_NAME, "body").text.lower()
                    except:
                        continue
                    
                    # A) Filtro: Menos de 40 candidatos
                    match_candidatos = re.search(r'(\d+)\s+(candidatos|solicitantes|applicants)', texto_pagina)
                    if match_candidatos:
                        num_candidatos = int(match_candidatos.group(1))
                        if num_candidatos >= 40:
                            print(f"    Descartado por exceso de candidatos ({num_candidatos}) - URL: {url_trabajo}")
                            continue 
                    
                    # B) Filtro: Porcentaje de coincidencia en la descripción
                    palabras_encontradas = sum(1 for kw in PALABRAS_DESCRIPCION if kw in texto_pagina)
                    porcentaje = palabras_encontradas
                    
                    print(f"    Evaluando: {porcentaje:.0f}% ({palabras_encontradas} palabras) - URL: {url_trabajo}")
                    # el porcentaje se calcula con la cantidad de palabras clave encontradas, es asi para que puedas agregar todas las palabras clave que
                    #  quieras sin tener que preocuparte por el porcentaje, simplemente se guarda si encuentra 10 o mas palabras clave en la descripcion del trabajo, 
                    # podes ajustar ese numero a tu preferencia. 
                    if porcentaje >= 10:
                        print(f"      -> ¡Match Guardado!")
                        archivo_resultados.write(f"Coincidencia: {porcentaje:.0f}% ({palabras_encontradas} palabras) | Link #{i}\n")
                        archivo_resultados.write(f"Enlace: {url_trabajo}\n\n")
                        
                        nuevos_enlaces_historial.append(url_trabajo)
                        enlaces_vistos.add(url_trabajo)

    except Exception as e:
        print(f"Error en la ejecución: {e}")
    finally:
        guardar_historial(nuevos_enlaces_historial)
        driver.quit()
        
        if not nuevos_enlaces_historial:
            print(f"No se encontraron ofertas que superen el {10}%.")
            if os.path.exists(nombre_archivo):
                os.remove(nombre_archivo)
        else:
            print(f"Búsqueda finalizada. ¡{len(nuevos_enlaces_historial)} resultados guardados en {nombre_archivo}!")

# --- BUCLE PRINCIPAL ---
# Una vez que termine el ciclo dependiendo de la cantidad de horas que hayas elegido, el bot se volvera a ejecutar y buscara nuevas ofertas.
if __name__ == "__main__":
    print("Iniciando Bot de LinkedIn. Presiona Ctrl+C en la consola para detenerlo.")
    while True:
        buscar_empleos()
        print(f"Esperando {HORAS_ESPERA} horas...\n")
        time.sleep(HORAS_ESPERA * 3600)
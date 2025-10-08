import time, g15_engine, nad, smtplib, os, threading, logging, servicemanager
from configparser import ConfigParser
from email.mime.text import MIMEText

'''
Main.py

Este archivo contiene la lógica principal del servicio.
La función program() es llamada desde el módulo service.py
y es donde se establecerá el bucle del servicio.
'''

# Se establece esta variable en True pues es la que se usara para el bucle principal
running = True

class Error_Control(Exception): # Error personalizado para la comprobación del archivo de configuración
    def __init__(self):
        msj = "Este es un Error Controlado"
        super().__init__(msj)

def stop_program(): # Esta función es para salir del bucle principal, se usa en caso de que algún error
    global running
    running = False

def program(service): # Función principal e inicio del servicio

    servicemanager.LogInfoMsg("Iniciando modulo main.py")
    global running

    try: # Lerctura del archivo de configuración
        cfg = ConfigParser()

        cfg.read(r'C:\Program Files\config_srv_nad.cfg')
        servicemanager.LogInfoMsg('Archivo "config_srv_nad.cfg" encontrado.')

        # MONITOR
        carpeta_monitor = cfg.get("MONITOR", "monitor")

        # CARPETAS
        carpeta_destino = cfg.get("CARPETAS", "carpeta_destino")

        # SMTP
        correo_emisor = cfg.get("SMTP", "user")
        contraseña_emisor = cfg.get("SMTP", "password")
        servidor_smtp = cfg.get("SMTP", "server")
        puerto_smtp = cfg.get("SMTP", "port")
        destinatario = cfg.get("SMTP", "addressee")

        # Server logs
        log_root = cfg.get("LOGS", "carpeta")
        log_name = cfg.get("LOGS", "nombre_log")

        if not (carpeta_monitor and carpeta_destino and correo_emisor and contraseña_emisor and servidor_smtp and puerto_smtp and destinatario and log_root and log_name):
            raise Error_Control
    except Exception as e:
        servicemanager.LogErrorMsg(f"Error en modulo main.py > Lectura del archivo de configuración: {str(e)}")
        stop_program()

    try: # Niveles de debug

        root_log_final = os.path.join(log_root, log_name) + '.log' # Esta linea se usa para crear la ruta del archivo log.
        servicemanager.LogInfoMsg(f'Creación de log en {root_log_final}')

        ERR = 24
        logging.basicConfig(filename=root_log_final, level=ERR, format='%(asctime)s - %(levelname)s - %(message)s')
        logging.addLevelName(ERR, "ERROR")
        servicemanager.LogInfoMsg(f'Nivel de log "ERR" establecido en {ERR}')
        #logging.log(ERR, "Ejemplo de log nivel ERROR") Este se utiliza para los errores

        INF = 25
        logging.basicConfig(filename=root_log_final, level=INF, format='%(asctime)s - %(levelname)s - %(message)s')
        logging.addLevelName(INF, "INFO")
        servicemanager.LogInfoMsg(f'Nivel de log "INF" establecido en {INF}')
        #logging.log(INF, "Ejemplo de log nivel INFO") Este se utiliza para los procesos

        DBG = 26
        logging.basicConfig(filename=root_log_final, level=DBG, format='%(asctime)s - %(levelname)s - %(message)s')
        logging.addLevelName(DBG, "DEBUG")
        servicemanager.LogInfoMsg(f'Nivel de log "DBG" establecido en {DBG}')
        #logging.log(DGB, "Ejemplo de log nivel DEBUG") Este se utiliza para analisis de codigo
    except Exception as e:
        servicemanager.LogErrorMsg(f"Error en modulo main.py > Error en creación de log: {str(e)}")
        stop_program()

    try:
        def enviar_correo(asunto, cuerpo): # Esta función es para el envio de alertas por correo electrónico
            mensaje = f'Estimado usuario.\n\nLa factura "{asunto}" no pudo ser procesada ante el SAT.\n\n\nFavor de validar siguiente error:\n\n' + cuerpo
            time.sleep(1)
            def enviar_correo_interno(): # Esta es la función interna de envio de correo para que pueda ejecutarse como hilo demonio
                try:
                    msg = MIMEText(mensaje)
                    msg["Subject"] = "Error en la factura " + asunto
                    msg["From"] = correo_emisor
                    msg["To"] = destinatario
                    with smtplib.SMTP(servidor_smtp, puerto_smtp) as server:
                        server.starttls()
                        server.login(correo_emisor, contraseña_emisor)
                        server.sendmail(correo_emisor, destinatario, msg.as_string())
                except Exception as e:
                    logging.log(ERR, f"Error {e}")

            try:
                correo_thread = threading.Thread(target=enviar_correo_interno, daemon=True)
                logging.log(INF, f"Daemon_correo_thread creado correctamente")
                correo_thread.start()
                logging.log(INF, f"Daemon_correo_thread iniciado correctamente")
            except Exception as e:
                logging.log(ERR, f"Ocurrio el siguiente error al crear e iniciar el demonio {e}")

        def fac_correc(root_fac, fac): # Esta función es para corregir las facturas llamando al modulo nad
            try:
                nad.nadro_correc(root_fac, carpeta_destino)
                logging.log(INF, f"La factura {fac} fue corregida. Intento (1/3)")
                return True
            except:
                time.sleep(1)
                try:
                    nad.nadro_correc(root_fac, carpeta_destino)
                    logging.log(INF, f"La factura {fac} fue corregida. Intento (2/3)")
                    return True
                except:
                    time.sleep(2)
                    try:
                        nad.nadro_correc(root_fac, carpeta_destino)
                        logging.log(INF, f"La factura {fac} fue corregida. Intento (3/3)")
                        return True
                    except:
                        return False

        # Aqui se piden los directorios y se crean los conjuntos con los que se monitoreara la "carpeta_monitor"
        try:
            archivos_lst_temp = os.listdir(carpeta_monitor)
            servicemanager.LogInfoMsg(f"Directorio obtenido de carpeta_monitor: {archivos_lst_temp}")
            archivos_lst = set(archivos_lst_temp)
            servicemanager.LogInfoMsg(f"Conjunto creado con el directorio anterior: {archivos_lst}")
            archivos_procesados = set()
            servicemanager.LogInfoMsg(f"Creación de conjunto vacio")
            logging.log(INF, f'Iniciando monitoreo de la carpeta "{carpeta_monitor}"')
        except Exception as e:
            servicemanager.LogErrorMsg(f"Error en modulo main.py > Error en variable archivos_lst: {str(e)}")
            logging.log(ERR, f"Ocurrio el siguiente error: {e})")
            stop_program()

        # Aqui inicia el bucle sel servicio
        try:
            servicemanager.LogInfoMsg(f"Iniciando bucle")
            while running:
                servicemanager.LogInfoMsg(f"bucle inicio")

                # Aqui se actualizan directorios para saber si hay archivos nuevo o no en "carpeta_monitor"
                try:
                    archivos_actuales = set(os.listdir(carpeta_monitor))
                    archivos_nuevos = archivos_actuales - archivos_lst
                except Exception as e:
                    servicemanager.LogErrorMsg(f"Error en modulo main.py > Error en variable archivos_actuales: {str(e)}")
                    logging.log(ERR, f"Error: {archivos_actuales}, {archivos_nuevos}, {e})")
                    stop_program()

                # Aqui se verifica si hay o no archivos nuevos
                if archivos_nuevos:
                    for archivo in archivos_nuevos:

                        # En esta sección se filtran los archivos nuevos para solamente leer los que sean de texto
                        if archivo not in archivos_procesados and archivo.lower().endswith('.txt'):
                            logging.log(INF, f"Archivo nuevo encontrado: {archivo}")
                            archivo_path = os.path.join(carpeta_monitor, archivo)
                            log_path = archivo_path.replace('.txt', '.log') # Aqui se crea la ruta de los archivos logs, pues se llaman exctamente igual solo que con extención ".log"
                            time.sleep(3)

                            # Esta verificación es para prevenir errores en caso de que no exista archivo log, en cuyo caso el mail se enviara con mensaje vacio, y en el log del servicio se registrara como que no se encontro el archivo log de la factura
                            if os.path.exists(log_path):
                                logging.log(INF, f"Se encontro el log del archivo {archivo}")
                                try:
                                    with open(log_path, 'r', encoding=g15_engine.codec(log_path)) as contenido:
                                        log_cont = contenido.read()
                                        logging.log(INF, f"Se leyo el archivo {os.path.basename(log_path)} correctamente.")
                                except:
                                    logging.log(ERR, f"Ocurrio un error al leer el archivo {os.path.basename(log_path)}")
                                    log_cont = ' '
                            else:
                                logging.log(INF, f"No se pudo encontrar el log del archivo {archivo}")
                                log_cont = ' '
                            err = 'CFDI40111: El TipoDeComprobante no es I,E o N'

                            # Aqui se compara el contenido leido del log con el error buscado, para saber si la factura se debe corregir, o solo se debe mandar la alerta de correo electrónico
                            if err in log_cont:

                                # En este caso la factura se manda a la función correspondiente
                                stat_fac = fac_correc(archivo_path, archivo)
                                if not stat_fac:
                                    logging.log(ERR, f"La factura {archivo} no pudo ser corregida. Intentos (3/3)")
                            else: 
                                time.sleep(1)
                                try:

                                    # En este caso solo se mandara la alerta correspondiente
                                    enviar_correo(archivo[:-4], log_cont)
                                    logging.log(INF, f"Factura {archivo} Correo enviado correctamente. ")
                                except:
                                    logging.log(ERR, f"No se mando el correo de la factura {archivo}")
                            archivos_procesados.add(archivo)

                # Se actualiza el directorio para saber que la factura actual ya fue procesada.
                archivos_lst = archivos_actuales
                time.sleep(1)
        except Exception as e:
            servicemanager.LogErrorMsg(f"Error en modulo main.py > Error en bucle interno: {str(e)}")
            logging.log(ERR, f"Ocurrio el siguiente error: {e})")
            stop_program()
    except Exception as e:
        servicemanager.LogErrorMsg(f"Error en modulo main.py > Error en bucle externo: {str(e)}")
        logging.log(ERR, f"Ocurrio el siguiente error: {e})")
        stop_program()
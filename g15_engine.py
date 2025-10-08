from decimal import Decimal, ROUND_HALF_DOWN, ROUND_DOWN
from tkinter import filedialog
from email.mime.text import MIMEText
import logging
import chardet
import tkinter as tk
import smtplib

'''
Función codec

La función codec toma como argumento la ruta de un archivo de texto ".txt" y devuelve la codificación de caracteres,
esta función puede ser util para cuando se esta trabajando con archivos de texto pero no todos estan en la misma codificación,
pues si no es codificación utf-8 python puede dar error al intentar leer el archivo de texto.

Ejemplos de uso:

a = g15_engine.codec(r"C:/Usuario/Escritorio/prueba.txt")
print (a)

Terminal> UTF-8
'''
def codec(root):
    with open(root, 'rb') as file:
        txt_data = file.read()
        codec = chardet.detect(txt_data)
        return codec['encoding']

'''
Función cargar_archivo

La función cargar_archivo no toma argumentos pues esta solo tiene como objetivo abrir una ventana para la carga de un archivo de texto
leerlo y devolver el contenido del archivo cargado en forma de lista, esto puede ser util para leer archivos de texto de forma mas simple.

Ejemplos de uso:

a = g15_engine.cargar_archivo()
print(a)

Terminal> ['Este es el texto de prueba de un archivo ".txt"\n', 'prueba1\n', 'prueba2\n', 'prueba3']
'''
def cargar_archivo():
    root = filedialog.askopenfilename()
    with open(root, 'r', encoding=str(codec(root))) as file:
        contenido = file.readlines()
    return contenido

def cargar_archivos():
    root2 = filedialog.askopenfilenames(title="Seleccionar archivos", filetypes=(("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")))

    if root2:
        for archivo in root2:
            with open(archivo, 'r') as file:
                contenido2 = file.read()
    return contenido2

'''
Funcion generar_log

La función generar_log toma dos argumentos los cuales son el nombre que quieres que tenga tu archivo log, y lo que quieres que diga el archivo log que generes
esta funcion esta pensada para generar un log cada que sea necesario, mas no para escribir sobre el mismo log generado varios registros.

Ejemplos de uso:

g15_engine.log_gen("programa", "Proceso terminado con exito")

Archivo generado> programa.log
Contenido> 2024-03-14 08:26:12,450 - DEBUG - Proceso terminado con exito
'''
def log_gen(nombre_log_temp, msg_log):
    nombre_log = nombre_log_temp + ".log"
    logger = logging.getLogger(nombre_log)
    logger.setLevel(logging.DEBUG)
    file_handler = logging.FileHandler(nombre_log)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.debug(msg_log)

'''
Función eliminar_repetidos

La función eliminar_repetidos toma como argumento una lista para revisarla y eliminar cualquier elemento de la lista que este repetido,
luego devuelve una lista nueva sin elementos repetidos.

Ejemplos de uso:

a = [1,2,3,4,5,6,7,8,9,3,7,4,1,5,6,3,2,2]
b = g15_engine.eliminar_repetidos(a)
print(b)

Terminal> [1, 2, 3, 4, 5, 6, 7, 8, 9]
'''
def eliminar_repetidos(lista):
    lista_sin_repetidos = []
    for elemento in lista:
        if elemento not in lista_sin_repetidos:
            lista_sin_repetidos.append(elemento)
    return lista_sin_repetidos

'''
Función enviar_correo

La función enviar_correo toma 5 argumentos los cuales son user, password, destinatario, subject, contenido.

Es una forma sencilla de enviar e-mails desde un programa de python sin tener que escribir la estructura del mismo dentro de tu codigo, simplemente
llamas a la función, llenas los argumentos user y pasword con el usuario y contraseña del correo electronico desde el cual se mandaran los e-mails
luego llenas el argumento destinatario que es la cuenta de e-mail al cual le quieres enviar un correo, subject seria el titulo del correo y finalmente
el argumento contenido es el que tendra el mensaje de lo que quieres enviar.

NOTA: Esta función solamente sirve con correos outlook, para la cuenta de correo Emisor.
'''
def enviar_correo(user, password, destinatario, subject, contenido):
    servidor_smtp = "smtp-mail.outlook.com"
    puerto_smtp = 587
    msg = MIMEText(contenido)
    msg["Subject"] = subject
    msg["From"] = user
    msg["To"] = destinatario
    with smtplib.SMTP(servidor_smtp, puerto_smtp) as server:
        server.starttls()
        server.login(user, password)
        server.sendmail(user, destinatario, msg.as_string())

'''
Función roundHD

La función roundHD toma como argumento cualquier número, sin importar si tiene o no decimales e incluso
si es positivo o negativo, tambien puede tomar como argumento el número de decimales a los cuales se desea 
redondear, luego devuelve ese mismo número pero redondeado a los decimales deseados.

Nota: en caso de que no se escriba ninguna cantidad de decimales a redondear este redondeara a 1 decimal por defecto.

Ejemplos de uso:

num = g15_engine.roundHD(1.7776, 3)     |num = g15_engine.roundHD(-1.75001)
print(num)                              |print(num)
Terminal> 1.778                         |Terminal> -1.7
'''
def roundHD(num, decimals=1):
    num_temp = Decimal(num).quantize(Decimal(f'0.{decimals * "0" + "0"}'), rounding=ROUND_DOWN)
    return Decimal(num_temp).quantize(Decimal(f'0.{decimals * "0"}'), rounding=ROUND_HALF_DOWN)
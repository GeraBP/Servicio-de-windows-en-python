import g15_engine, os
from num2words import num2words

'''
Fac_alternativa_V2.1

Esta versión del programa lo que hace es leer la factura, guardar las cifras de cada producto en listas y luego comparar en la sumatoria con la suma de los elementos de lista
para cambiar la sumatoria en caso de haber alguna cifra distinta.

Lista de cambios de versión 2.1

- Ahora se calcula la cuarta cifra de la sumatoria tomando la suma de listas del total y el total_dto.
'''

def nadro_correc(root, root_d):
    with open(root, 'r', encoding=str(g15_engine.codec(root))) as file:
        txt = file.readlines()
    def comparar(lectura, calculo, num_linea, parte, num):
        # Función para la comparación de valores.
        if lectura != calculo:
            error_txt("Error en la linea " + str(num_linea).ljust(4) + " Se realizo el siguiente cambio:   ".ljust(10) + str(lectura).ljust(10) + " >   " + str(calculo))
            correc(parte, num, num_linea - 1, calculo)
    def error_txt(texto):
    # Función para el almacenaje de lineas a imprimir en el archivo de error.
        imp_error.append(texto)
    def correc(parte, num, num_linea, nuevo_valor):
        # Función para la corrección de las cifras incorrectas.
        parte.pop(num)
        parte.insert(num, str(nuevo_valor) + ('\n' if num == len(parte) else ''))
        parte = '|'.join(parte)
        txt.pop(num_linea)
        txt.insert(num_linea, parte)
    def archivo_errortxt():
        # Función para la creación del archivo de texto de los errores de la factura analizada.
        with open("FA" + str(H1F_parte[3]) + " Error.txt", "w", encoding="utf-8") as archivo:
            for i in imp_error:
                archivo.write(i + "\n")
    def archivo_corregido():
        # Funcion para la creación del archivo corregido.
        #nom_arch = "FA" + str(H1F_parte[3]) + " Corregido.txt"
        nom_arch = os.path.basename(root)
        root_d2 = root_d + '\\' + nom_arch[:-4] + " Corregido.txt"
        with open(root_d2, "w", encoding="utf-8") as archivo:
            archivo.write("".join([str(item) for item in txt]))

    imp_error = []
    total_lst = []
    total_dto_lst = []
    total_menos_dto_lst = []
    total_art_iva_lst = []
    total_art_no_iva_lst = []
    total_cant_iva_lst = []

    for num_linea, linea in enumerate(txt, 1):
        if '[D1F_Detalle]' in linea:
            D1F_parte = linea.split('|')

            art_total = g15_engine.roundHD(D1F_parte[8], 2)
            art_dto = g15_engine.roundHD(D1F_parte[9], 2)

            total_lst.append(art_total)
            total_dto_lst.append(art_dto)

        if '[D2F_ImpTrasladosTraslado]' in linea:
            D2F_parte = linea.split('|')

            art_total_menos_dto = g15_engine.roundHD(D2F_parte[1], 2)
            art_iva_porcentaje = g15_engine.roundHD(D2F_parte[4], 2)
            art_iva_cant = g15_engine.roundHD(D2F_parte[5], 2)

            if str(art_iva_porcentaje) == "0.16":
                total_art_iva_lst.append(art_total_menos_dto)
            else:
                total_art_no_iva_lst.append(art_total_menos_dto)

            total_menos_dto_lst.append(art_total_menos_dto)
            total_cant_iva_lst.append(art_iva_cant)

        if '[I1F_Impuestos]' in linea:
            I1F_parte = linea.split('|')

            total_cant_iva = g15_engine.roundHD(I1F_parte[2], 2)

            comparar(total_cant_iva, sum(total_cant_iva_lst), num_linea, I1F_parte, 2)

        if '[I3F_Trasladado]|002|Tasa|0.00' in linea:
            I3F00_parte = linea.split('|')

            total_art_no_iva = g15_engine.roundHD(I3F00_parte[5], 2)

            comparar(total_art_no_iva, sum(total_art_no_iva_lst), num_linea, I3F00_parte, 5)

        if '[I3F_Trasladado]|002|Tasa|0.16' in linea:
            I3F16_parte = linea.split('|')

            total_cant_iva_2 = g15_engine.roundHD(I3F16_parte[4], 2)
            total_art_iva = g15_engine.roundHD(I3F16_parte[5], 2)

            comparar(total_cant_iva_2, sum(total_cant_iva_lst), num_linea, I3F16_parte, 4)
            comparar(total_art_iva, sum(total_art_iva_lst), num_linea, I3F16_parte, 5)

        if '[SC_Sumario]' in linea:
            SC_parte = linea.split('|')

            total = g15_engine.roundHD(SC_parte[1], 2)
            total_dto = g15_engine.roundHD(SC_parte[2], 2)
            total_cant_iva_3 = g15_engine.roundHD(SC_parte[7], 2)
            total_menos_dto_mas_iva = g15_engine.roundHD(SC_parte[9], 2)
            total_menos_dto = g15_engine.roundHD(SC_parte[10], 2)

            total_menos_dto_mas_iva_temp = (sum(total_lst) - sum(total_dto_lst)) + sum(total_cant_iva_lst)
            
            comparar(total, sum(total_lst), num_linea, SC_parte, 1)
            comparar(total_dto, sum(total_dto_lst), num_linea, SC_parte, 2)
            comparar(total_cant_iva_3, sum(total_cant_iva_lst), num_linea, SC_parte, 7)
            comparar(total_menos_dto_mas_iva, total_menos_dto_mas_iva_temp, num_linea, SC_parte, 9)
            comparar(total_menos_dto, sum(total_menos_dto_lst), num_linea, SC_parte, 10)

    for num_linea, linea in enumerate(txt, 1):
        if '[H1F_Comprobante]' in linea:
            H1F_parte = linea.split('|')

            total_2 = g15_engine.roundHD(H1F_parte[7], 2)
            total_dto_2 = g15_engine.roundHD(H1F_parte[8], 2)
            total_menos_dto_mas_iva_2 = g15_engine.roundHD(H1F_parte[11], 2)

            total_menos_dto_mas_iva_temp = (sum(total_lst) - sum(total_dto_lst)) + sum(total_cant_iva_lst)

            comparar(total_2, sum(total_lst), num_linea, H1F_parte, 7)
            comparar(total_dto_2, sum(total_dto_lst), num_linea, H1F_parte, 8)
            comparar(total_menos_dto_mas_iva_2, total_menos_dto_mas_iva_temp, num_linea, H1F_parte, 11)

        elif '[H1C_Comprobante]' in linea:
            H1C_parte = linea.split('|')
            # Variables de la segunda linea de la factura
            total_menos_descuento_mas_iva_texto = str(H1C_parte[30])
            
            # Calculos para la comparacíon de texto escrito.
            num_temp = total_menos_dto_mas_iva_temp
            num_texto = int(num_temp)
            texto_2 = num2words(num_texto, lang='es', to='cardinal')
            decimal_texto = (num_temp - num_texto) * 100
            decimal_texto_2 = str(int(decimal_texto)) + "/100 M.N."
            texto_completo = texto_2.capitalize() + " con " + decimal_texto_2

            # Comparación entre Lecturas y Calculos
            comparar(total_menos_descuento_mas_iva_texto, texto_completo, num_linea, H1C_parte, 30)
    archivo_corregido()
"""Extraccion, procesamiento y exportacion de precios de pescados.
"""

import logging
import pandas as pd
import numpy as np
import requests
import json
import datetime
from datetime import datetime,date, timedelta
from time import sleep,time
from bs4 import BeautifulSoup
import httpx
import os
from .helpers import DIR_SISAP, DIR_DATA
# Logs
logger = logging.getLogger('SISAP')


class MayoristaScraper:
    """Inicializacion de clase.

    Parameters
    ----------
    fecha_desde : datetime.date
        Fecha inicial de intervalo de tiempo.
    fecha_hasta : datetime.date
        Fecha final de intervalo de tiempo.

    Attributes
    ----------
    url : str
        URL de la pagina principal.
    headers : dict
        Cabeceras HTTP de consulta.
    html : str or None, default None
        Codigo HTML de la pagina.
    data : pd.DataFrame
        DataFrame de datos de productos.
    """

    def __init__(self, mercado, fecha_desde, fecha_hasta):
        self.mercado     = mercado
        self.fecha_hoy   = date.today().strftime("%d/%m/%Y")
        self.fecha_desde = fecha_desde.strftime("%d/%m/%Y")
        self.fecha_hasta = fecha_hasta.strftime("%d/%m/%Y")
        self.fecha_month = fecha_hasta.month if len(str(fecha_hasta.month))==2 else  '0'+str(fecha_hasta.month)
        self.fecha_year  = fecha_hasta.year
        self.semanas     = fecha_hasta.isocalendar().week
        self.url         = 'http://sistemas.midagri.gob.pe/sisap/portal2/mayorista/resumenes/filtrar'
        self.headers     = {"Accept-Language": "es,es-ES;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
                            "Connection": "keep-alive",
                            "X-Requested-With": "XMLHttpRequest",
                            "Content-Type": "application/x-www-form-urlencoded",
                            "Host": "sistemas.midagri.gob.pe",
                            "Origin": "http://sistemas.midagri.gob.pe",
                            "Referer": "http://sistemas.midagri.gob.pe/sisap/portal2/mayorista/",
                            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36"
                             } 
        self.html        = None
        self.first_sunday = False
        self.data        = pd.DataFrame()
        self.counter     = 0

    def ejecutar(self):
        """Ejecuta el proceso completo.
        """
        start=time()
        self.extraer_datos()
        self.procesar_datos()
        self.exportar_csv()
        end=time()
        logger.info('Tiempo (seg) de ejecucion: {}'.format(round(end-start,2)))
    def extraer_datos(self):
        """Extrae datos de productos.
        """
        logger.info(f'Extrayendo precios de mayoristas...{self.mercado}')
        
        if self.mercado == 'verduras_precios':
            carga_util = f'&mercado=15011501&&variables[]=precio_prom&&fecha={self.fecha_hoy}&desde={self.fecha_desde}&hasta={self.fecha_hasta}&&anios[]={self.fecha_year}&&meses[]={self.fecha_month}&&semanas[]={self.semanas}&&productos[]=1001&productos[]=0202&productos[]=0203&productos[]=0204&productos[]=0206&productos[]=0207&productos[]=0401&productos[]=0301&productos[]=1005&productos[]=0209&productos[]=0101&productos[]=0212&productos[]=0403&productos[]=0215&productos[]=0216&productos[]=0217&productos[]=1010&productos[]=0501&productos[]=0302&productos[]=0502&productos[]=0608&productos[]=0303&productos[]=1011&productos[]=0218&productos[]=1104&productos[]=0220&productos[]=0611&productos[]=0106&productos[]=0404&productos[]=0615&productos[]=0617&productos[]=0618&productos[]=0107&productos[]=0622&productos[]=0102&productos[]=0904&productos[]=0408&productos[]=0638&productos[]=0506&productos[]=0305&productos[]=0626&productos[]=0104&productos[]=1014&productos[]=0627&productos[]=0224&productos[]=0405&productos[]=0232&productos[]=0306&productos[]=0228&productos[]=0229&productos[]=0105&productos[]=0230&productos[]=0231&&periodicidad=intervalo&&&&&&&&&&&__ajax_carga_final=consulta&ajax=true'
            
        if self.mercado == 'verduras_abastecimiento':
            carga_util = f'&mercado=15011501&&variables[]=volumen&&procedencias[]=010000&procedencias[]=020000&procedencias[]=030000&procedencias[]=040000&procedencias[]=050000&procedencias[]=060000&procedencias[]=070000&procedencias[]=080000&procedencias[]=090000&procedencias[]=100000&procedencias[]=110000&procedencias[]=120000&procedencias[]=130000&procedencias[]=140000&procedencias[]=150000&procedencias[]=160000&procedencias[]=170000&procedencias[]=180000&procedencias[]=190000&procedencias[]=200000&procedencias[]=210000&procedencias[]=220000&procedencias[]=230000&procedencias[]=240000&procedencias[]=250000&procedencias[]=510000&fecha={self.fecha_hoy}&desde={self.fecha_desde}&hasta={self.fecha_hasta}&&anios[]={self.fecha_year}&&meses[]={self.fecha_month}&&semanas[]={self.semanas}&&productos[]=1001&productos[]=0202&productos[]=0203&productos[]=0204&productos[]=0206&productos[]=0207&productos[]=0401&productos[]=0301&productos[]=1005&productos[]=0209&productos[]=0101&productos[]=0212&productos[]=0403&productos[]=0215&productos[]=0216&productos[]=0217&productos[]=1010&productos[]=0501&productos[]=0302&productos[]=0502&productos[]=0608&productos[]=0303&productos[]=1011&productos[]=0218&productos[]=1104&productos[]=0220&productos[]=0611&productos[]=0106&productos[]=0404&productos[]=0615&productos[]=0617&productos[]=0618&productos[]=0107&productos[]=0622&productos[]=0102&productos[]=0904&productos[]=0408&productos[]=0638&productos[]=0506&productos[]=0305&productos[]=0626&productos[]=0104&productos[]=1014&productos[]=0627&productos[]=0224&productos[]=0405&productos[]=0232&productos[]=0306&productos[]=0228&productos[]=0229&productos[]=0105&productos[]=0230&productos[]=0231&&periodicidad=intervalo&&&&&&&&&&&__ajax_carga_final=consulta&ajax=true'
            
        if self.mercado == 'frutas_precios':
            carga_util = f'&mercado=15011502&&variables[]=precio_prom&&fecha={self.fecha_hoy}&desde={self.fecha_desde}&hasta={self.fecha_hasta}&&anios[]={self.fecha_year}&&meses[]={self.fecha_month}&&semanas[]={self.semanas}&&productos[]=0603&productos[]=0604&productos[]=0607&productos[]=0608&productos[]=0609&productos[]=0611&productos[]=0614&productos[]=0615&productos[]=0617&productos[]=0618&productos[]=0620&productos[]=0619&productos[]=0622&productos[]=0638&productos[]=0626&productos[]=0627&productos[]=0630&productos[]=0628&productos[]=0629&productos[]=0633&productos[]=0636&productos[]=0637&&periodicidad=intervalo&&&&&&&&&&&__ajax_carga_final=consulta&ajax=true'
            
        if self.mercado == 'frutas_abastecimiento':
            carga_util = f'&mercado=15011502&&variables[]=volumen&&procedencias[]=010000&procedencias[]=020000&procedencias[]=030000&procedencias[]=040000&procedencias[]=050000&procedencias[]=060000&procedencias[]=070000&procedencias[]=080000&procedencias[]=090000&procedencias[]=100000&procedencias[]=110000&procedencias[]=120000&procedencias[]=130000&procedencias[]=140000&procedencias[]=150000&procedencias[]=160000&procedencias[]=170000&procedencias[]=180000&procedencias[]=190000&procedencias[]=200000&procedencias[]=210000&procedencias[]=220000&procedencias[]=230000&procedencias[]=240000&procedencias[]=250000&procedencias[]=510000&fecha={self.fecha_hoy}&desde={self.fecha_desde}&hasta={self.fecha_hasta}&&anios[]={self.fecha_year}&&meses[]={self.fecha_month}&&semanas[]={self.semanas}&&productos[]=0603&productos[]=0604&productos[]=0607&productos[]=0608&productos[]=0609&productos[]=0611&productos[]=0614&productos[]=0615&productos[]=0617&productos[]=0618&productos[]=0620&productos[]=0619&productos[]=0622&productos[]=0638&productos[]=0626&productos[]=0627&productos[]=0630&productos[]=0628&productos[]=0629&productos[]=0633&productos[]=0636&productos[]=0637&&periodicidad=intervalo&&&&&&&&&&&__ajax_carga_final=consulta&ajax=true'
            
        if self.mercado == 'santa_anita_precios':
            
            day_rev=datetime.strptime(self.fecha_desde,'%d/%m/%Y')
            if day_rev.strftime("%A")=='Sunday':
                self.first_sunday = True
                self.fecha_desde=day_rev-timedelta(days=1)
                self.fecha_desde=self.fecha_desde.strftime('%d/%m/%Y')
            
            #----------------
            carga_util = f'&mercado=15013704&&variables[]=precio_prom&&fecha={self.fecha_hoy}&desde={self.fecha_desde}&hasta={self.fecha_hasta}&&anios[]={self.fecha_year}&&meses[]={self.fecha_month}&&semanas[]={self.semanas}&&productos[]=1001&productos[]=0207&productos[]=0401&productos[]=1005&productos[]=1010&productos[]=0501&productos[]=0502&productos[]=1011&productos[]=1105&productos[]=1104&productos[]=0404&productos[]=0904&productos[]=0408&productos[]=0506&productos[]=1014&productos[]=0405&productos[]=0306&&periodicidad=intervalo&&&&&&&&&&&__ajax_carga_final=consulta&ajax=true'
            
        if self.mercado == 'santa_anita_abastecimiento':
            carga_util = f'&mercado=15013704&&variables[]=volumen&&procedencias[]=010000&procedencias[]=020000&procedencias[]=030000&procedencias[]=040000&procedencias[]=050000&procedencias[]=060000&procedencias[]=070000&procedencias[]=080000&procedencias[]=090000&procedencias[]=100000&procedencias[]=110000&procedencias[]=120000&procedencias[]=130000&procedencias[]=140000&procedencias[]=150000&procedencias[]=160000&procedencias[]=170000&procedencias[]=180000&procedencias[]=190000&procedencias[]=200000&procedencias[]=210000&procedencias[]=220000&procedencias[]=230000&procedencias[]=240000&procedencias[]=250000&procedencias[]=510000&fecha={self.fecha_hoy}&desde={self.fecha_desde}&hasta={self.fecha_hasta}&&anios[]={self.fecha_year}&&meses[]={self.fecha_month}&&semanas[]={self.semanas}&&productos[]=1001&productos[]=0207&productos[]=0401&productos[]=1005&productos[]=1010&productos[]=0501&productos[]=0502&productos[]=1011&productos[]=1105&productos[]=1104&productos[]=0404&productos[]=0904&productos[]=0408&productos[]=0506&productos[]=1014&productos[]=0405&productos[]=0306&&periodicidad=intervalo&&&&&&&&&&&__ajax_carga_final=consulta&ajax=true'
            
        if self.mercado == 'pollos_precios':
            carga_util = f'&mercado=15010106&&variables[]=precio_prom&&fecha={self.fecha_hoy}&desde={self.fecha_desde}&hasta={self.fecha_hasta}&&anios[]={self.fecha_year}&&meses[]={self.fecha_month}&&semanas[]={self.semanas}&productos[]=1301&&periodicidad=intervalo&&&&&&&&&&&__ajax_carga_final=consulta&ajax=true'
        
        
        while self.counter<3:
            try:
                resp = httpx.post(self.url, data=carga_util, headers=self.headers,timeout=30.0)
                if resp.status_code==200:
                    print('Success status_code: ',resp.status_code)
                    break
                if self.counter==2:
                    print('Error status_code: ',resp.status_code)
                self.counter+=1
                print('Intento de conexion número: ',self.counter+1)
                sleep(1)
            except Exception as e:
                logger.debug('Error en petición del mercado: {}'.format(self.mercado))
                print('Ocurrio un error de tipo: ',e)
                self.counter+=1
                print('Intento de conexion número: ',self.counter+1)
                sleep(1)
            
         
            
        df = pd.read_html(resp.text)#obtiene la tabla del html extraido
        #df[0] es el primer elemento generado de la lista generada en la linea anterior, esta lista solo tiene un solo elemento que es la tabla convertida en un dataframe
        dfx=df[0].transpose() #usando la transpuesta del data dataframe, tenemos como columnas las fechas de cada registro y en las filas se tienen los nombres de cada producto
        
        
        new_header = dfx.iloc[0] # guarda la primera fila
        dfx = dfx[1:] #guarda las siguientes filas despues de la primera
        dfx.columns = new_header # renombra las columnas con la primera fila
        
        
        #---------<<<<<< solo para mercado santa anita precios, caso particular cuando no se genera data en SISAP en cierto dia >>>>>
        
        if self.mercado=='santa_anita_precios':
            ini=datetime.strptime(self.fecha_desde,'%d/%m/%Y')
            fin=datetime.strptime(self.fecha_hasta,'%d/%m/%Y')
            k=[(ini + timedelta(days=dia)).strftime("%d/%m/%Y") for dia in range((fin-ini).days+1)] #lso dias reales que siempre se debrian mostrar
            
            k.sort(reverse=True)
            #k=[t.strftime("%d/%m/%Y") for t in k]
            
            if len(k)!=len(dfx.columns[2:]):
                for i in k:
                    if i not in dfx.columns[2:].tolist():
                        dfx.insert(dfx.shape[1],i,['nd' for i in range(dfx.shape[0])])
   
            col_sort=dfx.columns[2:].tolist().copy()
           
            col_sort=[datetime.strptime(s,'%d/%m/%Y') for s in col_sort] ##ordenar los objetos date, para tener el orden correcto, en espcial los fines de cada mes
            col_sort.sort(reverse=True)
            
            col_sort=[t.strftime("%d/%m/%Y") for t in col_sort]
            
            col=[dfx.columns[0]]+[dfx.columns[1]]+col_sort ##all good
            
            if dfx[col].shape[1]!=dfx.shape[1]:
                d=abs(dfx[col].shape[1]-dfx.shape[1])
                dfx=dfx[col].iloc[:,d:]
            else:
                dfx=dfx[col]
                
        #---------------->> 
        self.data = dfx
        
        #logger.debug(f'Extraido precios de mayoristas -> {self.mercado}')
        logger.debug(f'Productos totales: {self.data.shape[0]}')

    def clearStr(self,word):
        '''
        word: str
        limpiar las tildes e intercambiar n por ñ para la palabra enviada
        '''
        word=str(word)
        unicod={
                '\u00e1':'a',  # á
                '\u00e9':'e',  #= é
                '\u00ed':'i',  #= í
                '\u00f3':'o',  #= ó
                '\u00fa':'u',  #= ú
                '\u00f1':'n'   #= 'ñ'
                   }
        #print('wordd:', word)
        for j in range(len(word)):
            if word[j] in list(unicod.keys()):
                word=word.replace(word[j],unicod[word[j]])
        
        return word
        
    def procesar_datos(self):
        """Procesa los datos extraidos.
        """
        #logger.info(f'Procesando precios de mayoristas...{self.mercado}')
        
        try:             
            if self.data.columns[2] != 'Fecha': #si la 3ra columna del dataframe extraido, tiene un nombre diferente de 'fecha', se procede a realizar los siguientes tratamiento de este dataframe
                self.data.columns.values[0] = "Producto" #se cambia el nombre de la primera columna a Producti
                self.data.columns.values[1] = "Descripcion" #se cambia el nombre de la segunda columna a "Descripción"
                self.data.drop('Descripcion', axis='columns', inplace=True) #se eliminia la columna con nombre "Descripcion" 
                self.data.replace('...','n.d.', inplace=True) # se reemplaza el registro "..." por 'n.d'
                self.data.fillna('n.d.', inplace=True) # se reemplaza los valores nulos (NAN) del datframe con 'n.d'
                 #primera columna contiene el nombre de los productos, el resto de columnas a se invierten de posicion de tal forma que se tiene las fechas ascendentes
                self.data = self.data[["Producto"]+[col for col in reversed(self.data.columns[1:])]]
                #print(self.data.columns.tolist())
                if self.mercado == 'santa_anita_precios':
                    aux = self.data.columns
                    
                    if datetime.strptime(aux[1],'%d/%m/%Y').today().weekday() == 7: #falta verificar, el metodo weekday() nuncda da 7, en teoria esta condicion estaria de más
                        pass
                    else:
                        #print('aux: ',aux)
                        for day in aux[2:]:
                            fecha = datetime.strptime(day,'%d/%m/%Y')
                            weekno = fecha.strftime("%A")#.today().weekday()# se obtiene el dia de la fecha
                            if weekno == 'Sunday':
                                idx=aux.tolist().index(day) #ubicamos el indice del dia que estamos en la lista aux, si hoy es domingo, el indice anterior de domingo correspondera al dia sabado
                                self.data[aux[idx]]=self.data[aux[idx-1]] # reemplazamos los datos del dia domingo con los datos del dia sabado
                                
                            else:
                                pass
                        #-------------------------------checck-----------------------
                        
                        if self.first_sunday:
                            self.data=self.data.drop(self.fecha_desde,axis=1)

            else:
                
                #dataframe que tiene la tercera columna con nombre 'fecha'
                self.data.columns.values[0] = "Producto" # se renombra la primera columna del dataframe, debido a que esta contiene el nombre de los productos
                self.data.columns.values[1] = "Volumen" #se renombra el nombre de la segunda columna, debido a que esta columna el volumen con por cada producto
                self.data.columns.values[2] = "Provincia" # la 3ra columna del dataframe suele contener nombres de provincias, etiquetas de 'Total' y otro tipo de etiquetas
                self.data.drop('Volumen', axis='columns', inplace=True) #se elimina la columnas que contiene el volumen
                self.data.replace('...',0, inplace=True) #reemplazamos  el registro '...' por 0
                self.data.fillna(0, inplace=True) #se reemplazalos valores nulos del dataframe con 0
                

                
                lista_departamentos = []
                lista_provincias    = []

                with open(os.path.join(DIR_SISAP, 'Departamentos.json'), 'r', encoding='utf-8') as f:
                    departamentos = json.load(f)
                #for k in list(departamentos.keys()):
                #    departamentos[self.clearStr(k)]=departamentos.pop(k)
                
                # se procede a filtrar los datos de la tercera columna, renombrada como 'Provincia'
                #self.data['Provincia']=[self.clearStr(w) for w in self.data['Provincia'].tolist()]
                
                for elemento in list(self.data['Provincia']):
                    estado = True
                    #print(elemento)
                    if elemento == "Total":
                        lista_departamentos.append('Total')
                        lista_provincias.append('Total')
                        estado = False
                    else:
                        if elemento == "Procedencia Desconocida" or elemento == "Sin Especificacion" or elemento=="Camara Frigorifico":
                            lista_departamentos.append('Procedencia Desconocida')
                            lista_provincias.append('Procedencia Desconocida')
                            estado = False
                        else:
                            for departamento in departamentos:
                                try:
                                    #aux = self.clearStr(departamentos[departamento][elemento])
                                    aux = departamentos[departamento][elemento]
                                    lista_departamentos.append(departamento) # separamos los departamentos de las provincias y la guardamos en  lista_departamentos
                                    lista_provincias.append(aux) #tenemos la lista de provincias separados de sus departamentos
                                    estado = False
                                    break;
                                except Exception as err:
                                    pass
                    if estado==True:
                        print('Error!!!'+elemento)
                
                
                #lista_departamentos.append('hola')
                
                self.data.insert(1, "Departamento", lista_departamentos, True) # la columna "Departamento" se inserta en la seguna posicion del dataframe con una lista vacia
                
                self.data["Provincia"] = lista_provincias #se crea la columna con nombre 'Provincia', la lista de valores correspondientes a "Provincia " esta vacia
                
                #se intercambian columnas con sus respectivos nombres, asi como se ordena en forma ascendente las fechas 
                self.data = self.data[["Producto"]+["Departamento"]+["Provincia"]+[col for col in reversed(self.data.columns[3:].tolist())]]
                #self.data = self.data[["Producto"]+["Departamento"]+["Provincia"]+[col for col in self.data.columns[3:]]]
                
                # si el ultimo dia recuperado en abastecimiento coincide con la fecha de hoy, entonces sus valores 0 seran n.d.
                aux = date.today().strftime('%d/%m/%Y')
                if aux in list(self.data.columns):
                    self.data[aux].replace(0, 'n.d.', inplace=True)
                else:
                    #no se genero data del dia
                    pass
        except Exception as err:
            logger.info(f'Error al procesar datos: {err}')
            logger.debug(f'Error al procesar datos: {err}')
        
    def exportar_csv(self):
        """Exporta data a un archivo CSV.
        """
        #logger.info(f'Exportando datos: {self.mercado}')
        if not self.data.empty:
            if self.mercado == 'santa_anita_precios':
                num = 1
            elif self.mercado == 'santa_anita_abastecimiento':
                num = 2
            elif self.mercado == 'verduras_precios':
                num = 3
            elif self.mercado == 'verduras_abastecimiento':
                num = 4
            elif self.mercado == 'frutas_precios':
                num = 5
            elif self.mercado == 'frutas_abastecimiento':
                num = 6
            elif self.mercado == 'pollos_precios':
                num = 7
            nombre = os.path.join(DIR_DATA, f'{num}_{self.mercado}_{datetime.now().strftime("%Y%m%d")}_0945.csv')
            print(f'{num}_{self.mercado} ---> {nombre}')
            self.data.to_csv(nombre, index=False, sep=";", encoding='utf-8-sig')
            logger.debug(f'Archivo CSV exportado: {nombre}')
            logger.info(f'Archivo CSV exportado: {nombre}')
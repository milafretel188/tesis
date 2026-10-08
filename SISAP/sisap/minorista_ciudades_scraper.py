"""Extraccion, procesamiento y exportacion de precios de pescados.
"""

import logging
from time import time
import pandas as pd
import numpy as np
import requests
import datetime
import json
from datetime import date, timedelta,datetime
from time import sleep
from .helpers import PRODUCTOS, CIUDADES, DIR_SISAP, DIR_DATA
import os
from bs4 import BeautifulSoup
from tqdm.auto import tqdm
import httpx
# Logs
logger = logging.getLogger('SISAP')


class MinoristaCiudadesScraper:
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
        URL de la pagina a consultar.
    headers : dict
        Cabeceras HTTP de consulta.
    data : pd.DataFrame
        DataFrame de datos de productos.
    """

    def __init__(self, fecha_desde, fecha_hasta):
        self.fecha_hoy   = date.today().strftime("%d/%m/%Y")
        self.fecha_desde = fecha_desde.strftime("%d/%m/%Y")
        self.fecha_hasta = fecha_hasta.strftime("%d/%m/%Y")
        self.fecha_month = fecha_hasta.month if len(str(fecha_hasta.month))==2 else  '0'+str(fecha_hasta.month)
        self.fecha_year  = fecha_hasta.year
        self.semanas     = fecha_hasta.isocalendar().week
        self.url         = None
        self.headers     = {"X-Requested-With": "XMLHttpRequest",
                            "Content-Type": "application/x-www-form-urlencoded",
                            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
                             } 
        self.datavec     = []
        self.data        = pd.DataFrame()
        self.counter     = 0

    def ejecutar(self):
        """Ejecuta el proceso completo.
        """
        start=time()
        self.extraer_datos()
        #self.procesar_datos()
        self.exportar_csv()
        end=time()
        logger.info('Tiempo (seg) de ejecucion Minoristas Ciudades: {}'.format(round(end-start,2)))
    def firstNonNan(self,listfloats):
        for item in listfloats:
            if isinstance(item, str):
                return item
            
    def checkDates(self,d1,d2):
        
        for p in d2.columns.tolist():
            if p not in d1.columns.tolist():
                d1.insert(d1.shape[1],p,['n.d.' for _ in range(d1.shape[0])])
        
        new_col=[datetime.strptime(d_,'%d/%m/%Y') for d_ in d1.columns[4:].tolist()]
        new_col.sort()
        new_col=["Producto", "Unidad medida","Ciudad","Ubigeo"]+[d_.strftime('%d/%m/%Y') for d_ in new_col]
        d1=d1[new_col]
        return d1
    
    def OnePL(self,df_k):
        
        '''
        -> Para Lima, para el producto leche solo devuelve el precio con la unidad de medida Lata
        -> En caso se encuentre tarro como unica unidad de medida este se cambia por Lata
        '''
        
        df_=df_k.copy()
        # El SISAP cambio el nombre del producto; se aceptan ambos
        nombres_leche = ['Leche evaporada (azul) 400 g', 'Leche reconstituida (azul) 395 gr']

        try:
            lima_l=df_[(df_['Producto'].isin(nombres_leche)) & (df_['Ciudad']=='Lima')]
            if lima_l.shape[0]==0:
                return df_
            nombre=lima_l['Producto'].iloc[0]

            if lima_l.shape[0]>1:
                f=lima_l.iloc[0,4:].tolist()
                s=lima_l.iloc[1,4:].tolist()
                leche_h=[]
                for ele in range(len(s)):
                    try:
                        f[ele]=float(f[ele])
                    except:
                        f[ele]=str(f[ele])

                    try:
                        s[ele]=float(s[ele])
                    except:
                        s[ele]=str(s[ele])

                    if isinstance(f[ele],float):
                        leche_h.append(f[ele])
                    elif isinstance(s[ele],float):
                        leche_h.append(s[ele])
                    else:
                        leche_h.append('n.d.')

                df_.loc[lima_l.index.tolist()[0]]=[nombre, "Lata/{}".format('1.00'),"Lima",lima_l['Ubigeo'].unique().tolist()[0]]+leche_h
                df_=df_.drop(labels=[lima_l.index.tolist()[1]], axis=0)
            else:
                # Una sola fila: solo se uniformiza la unidad a Lata
                df_.loc[lima_l.index.tolist()[0]]=[nombre, "Lata/{}".format('1.00'),"Lima",lima_l['Ubigeo'].unique().tolist()[0]]+lima_l.iloc[0,4:].tolist()

        except Exception as e:
            logger.debug(f'Error tipo {e} en OnePL (leche en Lima); cambio de unidad no exitoso')
        
        #aux_date    = pd.to_datetime(df.columns.difference(["Producto", "Unidad medida","Ciudad","Ubigeo"]), format='%d/%m/%Y').sort_values() 
        #column_order = ["Producto", "Unidad medida","Ciudad","Ubigeo"] + list(aux_date)
        #df_.columns=column_order
        
        return df_ 
        
    def extraer_datos(self):
        """Extrae datos de productos.
        """
        
        logger.info('Extrayendo precios de minoristas por ciudad...')
        
        with open(os.path.join(DIR_SISAP, 'ciudades.json'), 'r', encoding='utf-8') as f:
            ciudades = json.load(f)
        
        for region in tqdm(CIUDADES):
            self.url = f'http://sistemas.midagri.gob.pe/sisap/portal2/ciudades/resumenes/filtrar?&region={region}&&variables[]=min_precio_prom&&fecha={self.fecha_hoy}&desde={self.fecha_desde}&&hasta={self.fecha_hasta}&&anios[]={self.fecha_year}&&meses[]={self.fecha_month}&&&{PRODUCTOS}&&periodicidad=intervalo&&&&&&&&&&__ajax_carga_final=consulta&ajax=true'
            self.counter=0
            resp=None #evita reutilizar la respuesta de la ciudad anterior si fallan todos los intentos
            while self.counter<3:
                try:
                    resp = httpx.get(self.url, headers=self.headers,timeout=30)#requests.get(self.url, headers=self.headers)
                    if resp.status_code==200:
                        break
                    if self.counter==3:
                        print('conexion rechazada, servidor lag...')
                    self.counter+=1
                    sleep(1)
                    print('Intento N° {}'.format(self.counter))
                except Exception as e:
                    self.counter+=1
                    logger.debug('Error en petición para {}...'.format(ciudades[region]))
                    print(f'error de tipo {e}  en la ciudad {ciudades[region]}',)
                    print('Intento N° {}'.format(self.counter))

            if resp is None:
                logger.warning(f'...{ciudades[region]}: sin respuesta tras {self.counter} intentos, se omite la ciudad')
                continue

            try:
                df = pd.read_html(resp.text)
                dfx=df[0].transpose()
                new_header = dfx.iloc[0] # guarda la primera fila
                dfx = dfx[1:] #guarda las siguientes filas despues de la primera
                dfx.columns = new_header # renombra las columnas con la primera fila
                df = dfx
                
                
                cols = list(df.columns)
                cols = ['Lugar','Producto','Unidad medida 1','Unidad medida']+cols[4:]
                df.columns =  cols
                df.drop(df.columns[[0,2]], axis=1, inplace=True) #se elimina la primera y tercera columna del dataframe :['Lugar','Unidad 1']
                df.replace("n.d.", np.nan, inplace=True) #reemplazamos los valores 'n.d' por valores NAN
                
                columnas = list(df.columns)
                columns = columnas[2:] #seleccionamos las columnas correspondientes a las fechas
                dfx = df.dropna(axis=0, subset=columns, how='all') # Se borra las filas que tengan todos sus valores NAN
                
                ###################### Dando formato a la data #####################################################################
                
                pd_f=dfx['Producto'].unique().tolist()
                ig={name:idx for idx,name in enumerate(pd_f)} #asignamos indices para cada producto
                
                def uni(arr):
                    r=[]
                    for i in arr:
                        if i not in r and isinstance(i,str):
                            r.append(i)
                    return r
                
                conver=[]
                for j in pd_f:
                    d=dfx[dfx['Producto']==j]

                    u = d.loc[d['Unidad medida']=='Unidad de medida']
                    h = u.values[0].tolist()
                    df_t = d.T
                    df_t.columns = [i for i in range(df_t.columns.shape[0])]
                    unique = uni(h[2:])
                    data = pd.DataFrame()
                    
                    f_num=[df_t.loc[df_t[0]==v] for v in unique] ## dataframes por cada Unidad de medida
                    indexs=[d_f.index.tolist() for d_f in f_num]
                    for di in range(len(indexs)):
                        for dj in indexs:
                            if indexs[di]!=dj:
                                f_num[di]=pd.concat([f_num[di],pd.DataFrame(data=[[f_num[di][0].unique()[0],f_num[di][1].unique()[0], 'n.d.'] for _ in range(len(dj))],index=dj)])
                                    
                    
                    for di in range(len(f_num)):
                        temp_=f_num[di].T
                        col=temp_.columns.tolist()
                        col.sort()
                        f_num[di]=temp_[col]


                        unidad = f_num[di].iloc[0,:].unique().tolist()
                        equi   = f_num[di].iloc[1,:].unique().tolist()
                        value  = f_num[di].iloc[2,:].tolist()


                        row={'Producto':j,'Unidad medida':unidad[0]+'/{}'.format(str(equi[0]))}
                        for i in range(len(value)):
                            row[col[i]]=value[i]

                        data=pd.concat([data,pd.DataFrame(data=row,index=[ig[j]])])
                    
                    conver.append(data)
                    
                complete=pd.DataFrame()
                for d_frame in conver:
                    complete=pd.concat([complete,d_frame])
                        
                complete.index=[i for i in range(complete.shape[0])]
                dfx=complete
                
               ########################################################################################################################################
                
                dfx.insert(2, "Ciudad", ciudades[region], True) # inserta en la tercera posicion la columna "Ciudad" con las ciudades correspondientes
                dfx.insert(3, "Ubigeo", region, True) #inserta en la cuarta posicion la columna "Ubigeo" con sus valores correspondientes al Ubigeo
                dfx.fillna('n.d.', inplace=True) # reemplaza los valores NAN con "n.d"
                
                self.datavec.append(dfx) # se guarda el dataframe en una lista, atributo de la clase
                
                del dfx
                #print(f'{ciudades[region]}..listo')
            except Exception as err:
                logger.debug(f'...{ciudades[region]}: Error al encontrar, tabla: no hay datos disponibles - {err}')
                
        df = pd.DataFrame(columns = ["Producto", "Unidad medida","Ciudad","Ubigeo"])
        
        ##############################################################-->check columns
       
        for f in range(len(self.datavec)):
            for f1 in self.datavec:
                if self.datavec[f].columns.tolist()!=f1.columns.tolist():
                    self.datavec[f] = self.checkDates(self.datavec[f],f1)
        
        ############################################################-->columns
                    
        for dataframe in self.datavec:
           
            combined_df = pd.concat([df, dataframe], ignore_index=True)
            df = combined_df
            del combined_df
        
        # se da un formato a las columnas que no estan en las 4 primeras posiciones, ya que estas columnas hacen referencia a las fechas, una vez formateadas, se ordenan de forma ascendente
        aux_date    = pd.to_datetime(df.columns.difference(["Producto", "Unidad medida","Ciudad","Ubigeo"]), format='%d/%m/%Y').sort_values() 
        column_order = ["Producto", "Unidad medida","Ciudad","Ubigeo"] + list(aux_date.strftime('%d/%m/%Y'))
        df = df[column_order] #actualiza el dataframe con las columnas ordenadas 
        df.replace('n.d.', np.nan, inplace = True) # se reemplazan los valores "n.d" con valores NAN
        df.dropna(how='all', axis=1, inplace=True) #si todos los valores de una columna son de tipo NAN, entonces se elimina dicha columna 
        df.fillna('n.d.', inplace=True) #se reemplaza todos los valores NAN con 'n.d'
        
        ############### 
        
        self.data = self.OnePL(df)
        #self.data = df
        ###############
        
        logger.debug(f'... Extraido precios de mayoristas de ciudades')
        logger.debug(f'Productos totales: {self.data.shape[0]}')
        
    def exportar_csv(self):
        """Exporta data a un archivo CSV.
        """
       
        if not self.data.empty:
            
            nombre = os.path.join(DIR_DATA, f'9_minorista_ciudades_{datetime.now().strftime("%Y%m%d")}_0945.csv')
            print(f'9_minorista_ciudades_{datetime.now().strftime("%Y%m%d")}_0945.csv---> Listo')
            self.data.to_csv(nombre, index=False, sep=";", encoding="utf-8-sig")
            logger.debug(f'Archivo CSV exportado: {nombre}')
            logger.info(f'Archivo CSV exportado: {nombre}')
            
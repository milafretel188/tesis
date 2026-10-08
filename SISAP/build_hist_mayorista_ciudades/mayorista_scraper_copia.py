"""Extraccion, procesamiento y exportacion de precios de pescados.
"""

import logging
import pandas as pd
import numpy as np
import requests
import datetime
import json
from time import sleep
from datetime import date, timedelta
from time import sleep
from tqdm import tqdm
from bs4 import BeautifulSoup
import httpx
# Logs
logger = logging.getLogger('SISAP')

PRODUCTOS = 'productos[]=0611&productos[]=0202&productos[]=0615&productos[]=0506&productos[]=0306&productos[]=0105&productos[]=0628&productos[]=0204&productos[]=1010&productos[]=0228&productos[]=0637&productos[]=0231&productos[]=0203&productos[]=1005&productos[]=0212&productos[]=1011&productos[]=0614&productos[]=0502&productos[]=0629&productos[]=0405&productos[]=0401&productos[]=1201&productos[]=0229&productos[]=1105&productos[]=0301&productos[]=0608&productos[]=1101&productos[]=0501&productos[]=0626&productos[]=0403&productos[]=0504&productos[]=0302&productos[]=0102&productos[]=0622&productos[]=0603&productos[]=0631&productos[]=0620&productos[]=0619&productos[]=0607&productos[]=0230&productos[]=0104&productos[]=0633&productos[]=1305&productos[]=0101&productos[]=0627&productos[]=1001&productos[]=0303&productos[]=0617&productos[]=1104'

CIUDADES = ['100000','110000','120000','130000','140000','150000','160000','170000','180000','190000','200000','210000','220000','230000',
'240000','250000','010000','020000','030000','030201','040000','050000','060000','060401','060801','070000','080000','090000']


class MaySC:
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
    html : str or None, default None
        Codigo HTML de la pagina.
    data : pd.DataFrame
        DataFrame de datos de productos.
    """

    def __init__(self, fecha_desde, fecha_hasta,var=False):
        self.fecha_hoy   = date.today().strftime("%d/%m/%Y")
        self.fecha_desde = fecha_desde.strftime("%d/%m/%Y")
        self.fecha_hasta = fecha_hasta.strftime("%d/%m/%Y")
        self.fecha_month = fecha_hasta.month if len(str(fecha_hasta.month))==2 else  '0'+str(fecha_hasta.month) #si la fecha del mes no tiene dos digitos, se le aumenta un 0 delante 
        self.fecha_year  = fecha_hasta.year
        self.semanas     = fecha_hasta.isocalendar().week # el metodo isocalendar nos provee un formato de AÑO, semana del año y que dia de la semana es, lunes es 1: (year,week,weekday)
        self.url         = None
        self.headers     = {"X-Requested-With": "XMLHttpRequest",
                            "Content-Type": "application/x-www-form-urlencoded",
                            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
                             } 
        self.datavec     = []
        self.data        = pd.DataFrame()
        self.var         = var
        self.counter     = 0

    def ejecutar(self):
        """Ejecuta el proceso completo.
        """
        self.extraer_datos()
        #self.procesar_datos()
        self.exportar_csv()
        
        return self.data
        
    def uni(self,arr):
        r=[]
        for i in arr:
            if i not in r and isinstance(i,str):
                r.append(i)
        return r 
    def unique_unid_equ(self,k,k1):
        zip_u_e=list(zip(k,k1))[2:]
        r=[]
        for i in zip_u_e:
            if i not in r and isinstance(i[0],str) and  isinstance(i[1],str):
                r.append(i)
        return r
    def extraer_datos(self):
        """Extrae datos de productos.
        """
        
        logger.info('Extrayendo precios de mayoristas por ciudad...')
        
        with open('../sisap/ciudades.json', 'r') as f:
            ciudades = json.load(f)
        
        for region in tqdm(CIUDADES): #CIUDADES viene de helpers.py
            self.url = f'http://sistemas.midagri.gob.pe/sisap/portal2/ciudades/resumenes/filtrar?&region={region}&&variables[]=may_precio_prom&&fecha={self.fecha_hoy}&desde={self.fecha_desde}&&hasta={self.fecha_hasta}&&anios[]={self.fecha_year}&&meses[]={self.fecha_month}&&&{PRODUCTOS}&&periodicidad=intervalo&&&&&&&&&&__ajax_carga_final=consulta&ajax=true'
            
            while self.counter<3:
                try:
                    resp = httpx.get(self.url, headers=self.headers,timeout=7)#requests.get(self.url, headers=self.headers)
                    if resp.status_code==200:
                        break
                    if self.counter==3:
                        print('conexion rechazada, servidor lag...')
                    self.counter+=1
                    sleep(1)
                    print('Intento N° {}'.format(self.counter))
                except Exception as e:
                    self.counter+=1
                    print('error de tipo: ',e)
                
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
                df.drop(df.columns[[0,2]], axis=1, inplace=True) #se elimina la primera y tercera  columna del dataframe: ['Lugar','Unidad medida 1']
                df.replace("n.d.", np.nan, inplace=True) #reemplazamos los registros 'n.d' por NAN 
                columnas = list(df.columns)
                columns = columnas[2:]
                dfx = df.dropna(axis=0, subset=columns, how='all')
                
                
                ######### Formatea la data ##########################################################
                pd_f=dfx['Producto'].unique().tolist()
                ig={name:idx for idx,name in enumerate(pd_f)}
                
                conver=[]
                
                for j in pd_f:
                    d=dfx[dfx['Producto']==j]
                    #print(d)
                    u = d.loc[d['Unidad medida']=='Unidad de medida']
                    e = d.loc[d['Unidad medida']=='Equiv. (kg./lt)']
                    h1 = e.values[0].tolist()
                    h = u.values[0].tolist()
                    
                    df_t = d.T
                    df_t.columns = [i for i in range(df_t.columns.shape[0])]
                    
                    data = pd.DataFrame()
                    
                    f_num=[df_t.loc[(df_t[0]==v) & (df_t[1]==u)] for v,u in self.unique_unid_equ(h,h1)]
                    indexs=[d_f.index.tolist() for d_f in f_num]
                    
                    
                    
                    for eqi in range(len(indexs)):
                        for eqj in indexs: 
                            if indexs[eqi]!=eqj:
                                f_num[eqi]=pd.concat([f_num[eqi],pd.DataFrame(data=[[f_num[eqi][0].unique()[0],f_num[eqi][1].unique()[0], 'n.d.'] for _ in range(len(eqj))],index=eqj)])
                    
                    #print(f_num)
                    for di in range(len(f_num)):
                        
                        temp_=f_num[di].T
                        col=temp_.columns.tolist()
                        col.sort()
                        f_num[di]=temp_[col]

                        
                        unidad = f_num[di].iloc[0,:].unique().tolist()
                        equi   = f_num[di].iloc[1,:].unique().tolist()
                        value  = f_num[di].iloc[2,:].tolist()
                        
                        
                        new_equi=float(equi[0])/float(equi[0])
                        row={'Producto':j,'Unidad medida':unidad[0]+'/{}'.format(new_equi),'Equivalencia':float(equi[0])}
    
                        for i in range(len(value)):
                            
                            row[col[i]]=round(float(value[i])/float(equi[0]),2) if value[i]!='n.d.' else value[i]
                        
                        data=pd.concat([data,pd.DataFrame(data=row,index=[ig[j]])])
                    
                    conver.append(data)
                    
                complete=pd.DataFrame()
                for d_frame in conver:
                    complete=pd.concat([complete,d_frame])
                        
                complete.index=[i for i in range(complete.shape[0])]
                dfx=complete
                
                
                #####################################################################################
                
                
                
                dfx.insert(2, "Ciudad", ciudades[region], True) #se aagrega al dataframe la columna "Ciudad" en la tercera posicion, los valores de esta son los nombres de las ciudades
                dfx.insert(3, "Ubigeo", region, True) # se inserta al dataframe la columna "Ubigeo" en la cuarta posicion, los valores de este contiene el Ubiego correspondiente a cada ciudad
                self.datavec.append(dfx) #agregamos el dataframe a otra a la lista datavec
                del dfx #se eliminia el dataframe 
                #print(f'{ciudades[region]}..listo')
                logger.info(f'... Extraido precios de mayoristas de ciudad: {ciudades[region]}')
                
            except Exception as err:
                logger.debug(f'...{ciudades[region]}: Error al encontrar, tabla: no hay datos disponibles - {err}')
                #print(f'...{ciudades[region]}: Error al encontrar, tabla: no hay datos disponibles - {err}')
                
        
        df = pd.DataFrame(columns = ["Producto", "Unidad medida","Equivalencia","Ciudad","Ubigeo"]) 
    
        for dataframe in self.datavec:     
            combined_df = pd.concat([df, dataframe], ignore_index=True)
            df = combined_df
            del combined_df 
        
        #logger.info('Resivando df................. columnas')
        aux_date    = pd.to_datetime(df.columns.difference(["Producto", "Unidad medida","Equivalencia","Ciudad","Ubigeo"]), format='%d/%m/%Y').sort_values() # reordena los nombres de las columnas, fechas ascedentes
        column_order = ["Producto", "Unidad medida","Equivalencia","Ciudad","Ubigeo"] + list(aux_date.strftime('%d/%m/%Y'))
        df = df[column_order] #se actualiza la posicion de los nombres y sus respectivos valores de todas las columnas
        df.replace('n.d.', np.nan, inplace = True)
        df.dropna(how='all', axis=1, inplace=True) #si todos los valores son nulos, eliminar columna
        df.fillna('n.d.', inplace=True) #reemplazar los valores NAN con n.d
        
        self.data = df
        #print(self.data.head())
        #########################
        #insertar procesado de datos
        ######################
        logger.debug(f'... Extraido precios de mayoristas de ciudades')
        logger.debug(f'Productos totales: {self.data.shape[0]}')
        
    def exportar_csv(self):
        """Exporta data a un archivo CSV.
        """
        logger.info(f'Exportando datos mayorista ciudades')
        if not self.data.empty:
            nombre = f'10_mayorista_ciudades_{datetime.datetime.now().strftime("%Y%m%d")}_0945.csv'
            #name = f'data/10_mayorista_ciudades_0945.csv}' #nombre sin fechas para copiar en onedrive
            
            #print(f'10_mayorista_ciudades_{datetime.datetime.now().strftime("%Y%m%d")}_0945.csv---> Listo')
            if self.var==True:
                self.data.to_csv(nombre, index=False, sep=";", encoding="utf-8-sig")
            logger.debug(f'Archivo CSV exportado: {nombre}')
            logger.info(f'Archivo CSV exportado: {nombre}')
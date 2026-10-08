"""Extraccion, procesamiento y exportacion de precios de pescados.
"""

import logging
import pandas as pd
import numpy as np
import requests
import httpx
import asyncio
import datetime
import json
from datetime import date, timedelta,datetime
from time import sleep
#from sisap.helpers import PRODUCTOS, CIUDADES
from bs4 import BeautifulSoup
from tqdm import tqdm

# Logs
logger = logging.getLogger('SISAP')

PRODUCTOS = 'productos[]=0611&productos[]=0202&productos[]=0615&productos[]=0506&productos[]=0306&productos[]=0105&productos[]=0628&productos[]=0204&productos[]=1010&productos[]=0228&productos[]=0637&productos[]=0231&productos[]=0203&productos[]=1005&productos[]=0212&productos[]=1011&productos[]=0614&productos[]=0502&productos[]=0629&productos[]=0405&productos[]=0401&productos[]=1201&productos[]=0229&productos[]=1105&productos[]=0301&productos[]=0608&productos[]=1101&productos[]=0501&productos[]=0626&productos[]=0403&productos[]=0504&productos[]=0302&productos[]=0102&productos[]=0622&productos[]=0603&productos[]=0631&productos[]=0620&productos[]=0619&productos[]=0607&productos[]=0230&productos[]=0104&productos[]=0633&productos[]=1305&productos[]=0101&productos[]=0627&productos[]=1001&productos[]=0303&productos[]=0617&productos[]=1104'

CIUDADES = ['100000','110000','120000','130000','140000','150000','160000','170000','180000','190000','200000','210000','220000','230000',
'240000','250000','010000','020000','030000','030201','040000','050000','060000','060401','060801','070000','080000','090000']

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
        self.result = pd.DataFrame()
        self.counter = 0
        
    def ejecutar(self):
        """Ejecuta el proceso completo.
        """
        self.extraer_datos()
        #self.procesar_datos()
        self.exportar_csv()
        return self.result
        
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
            
    def extraer_datos(self):
        """Extrae datos de productos.
        """
        
        logger.info('Extrayendo precios de minoristas por ciudad...')
        
        with open('../sisap/ciudades.json', 'r') as f:
            ciudades = json.load(f)
        
        for region in tqdm(CIUDADES):
            self.url = f'http://sistemas.midagri.gob.pe/sisap/portal2/ciudades/resumenes/filtrar?&region={region}&&variables[]=min_precio_prom&&fecha={self.fecha_hoy}&desde={self.fecha_desde}&&hasta={self.fecha_hasta}&&anios[]={self.fecha_year}&&meses[]={self.fecha_month}&&&{PRODUCTOS}&&periodicidad=intervalo&&&&&&&&&&__ajax_carga_final=consulta&ajax=true'
            
            while self.counter<5:
                try:
                    resp = requests.get(self.url,headers=self.headers)
                except Exception as e:
                    logger.debug('Error en petición para {}...'.format(ciudades[region]))
                    print('Ocurrió un error de tipo: ',e)
                    
                if resp.status_code==200:
                    print('Success status_code: ',resp.status_code)
                    break
                if self.counter==5:
                    print('Error status_code: ',resp.status_code)
                self.counter+=1
                print('Intento de conexion número: ',self.counter+1)
                sleep(1)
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
                
                #print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
                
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
                
                #print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
                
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
        
        '''
         #self.show(self.datavec)
        
        '''
        ############################################################-->columns
                    
        for dataframe in self.datavec:
            #print(df.columns.tolist())
            combined_df = pd.concat([df, dataframe], ignore_index=True)
            df = combined_df
            del combined_df
        #df.to_csv('dataframe_check.csv')
        # se da un formato a las columnas que no estan en las 4 primeras posiciones, ya que estas columnas hacen referencia a las fechas, una vez formateadas, se ordenan de forma ascendente
        aux_date    = pd.to_datetime(df.columns.difference(["Producto", "Unidad medida","Ciudad","Ubigeo"]), format='%d/%m/%Y').sort_values() 
        column_order = ["Producto", "Unidad medida","Ciudad","Ubigeo"] + list(aux_date.strftime('%d/%m/%Y'))
        df = df[column_order] #actualiza el dataframe con las columnas ordenadas 
        df.replace('n.d.', np.nan, inplace = True) # se reemplazan los valores "n.d" con valores NAN
        df.dropna(how='all', axis=1, inplace=True) #si todos los valores de una columna son de tipo NAN, entonces se elimina dicha columna 
        df.fillna('n.d.', inplace=True) #se reemplaza todos los valores NAN con 'n.d'
        self.data = df 
        
        logger.debug(f'... Extraido precios de mayoristas de ciudades')
        logger.debug(f'Productos totales: {self.data.shape[0]}')
        
    def exportar_csv(self):
        """Exporta data a un archivo CSV.
        """
        logger.info(f'Exportando datos minorista ciudades')
        if not self.data.empty:
            #nombre = 'data/9_minorista_ciudades_{}_0945.csv'.format(datetime.strptime(self.fecha_desde,'%d/%m/%Y').strftime("%Y%m%d"))
            nombre = f'data/9_minorista_ciudades_{datetime.now().strftime("%Y%m%d")}_0945.csv'
            #print(f'9_minorista_ciudades_{datetime.now().strftime("%Y%m%d")}_0945.csv---> Listo')
            #print('9_minorista_ciudades_{}_0945.csv---> Listo'.format(datetime.strptime(self.fecha_desde,'%d/%m/%Y').strftime("%Y%m%d")))
            self.result=self.data
            #self.data.to_csv(nombre, index=False, sep=";", encoding="utf-8-sig")
            logger.info(f'Archivo CSV exportado: {nombre}')
            logger.info(f'Archivo CSV exportado: {nombre}')
            
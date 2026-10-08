"""Extraccion, procesamiento y exportacion de precios de pescados desde Google Drive.
"""

import logging
import pandas as pd
import requests
import re
from io import BytesIO
import os
from .helpers import DIR_DATA
from datetime import datetime
from time import time

# Logs
logger = logging.getLogger('SISAP')


class PescadosScraper:
    """Inicializacion de clase para extraccion desde Google Drive.

    Parameters
    ----------
    fecha_desde : datetime.date
        Fecha inicial de intervalo de tiempo.
    fecha_hasta : datetime.date
        Fecha final de intervalo de tiempo.

    Attributes
    ----------
    file_id : str
        ID del archivo en Google Drive.
    base_url : str
        URL base de descarga de Google Drive.
    fecha_desde : datetime.date
        Fecha inicial del rango.
    fecha_hasta : datetime.date
        Fecha final del rango.
    columnas : list
        Lista de columnas a extraer del Excel.
    data : pd.DataFrame
        DataFrame de datos de productos.
    data_consolidado : pd.DataFrame
        DataFrame consolidado con clasificacion IMPORTADO/NACIONAL.
    """

    def __init__(self, fecha_desde, fecha_hasta):
        self.fecha_desde = fecha_desde
        self.fecha_hasta = fecha_hasta
        self.file_id = "1M8-jfB6yrtK5b6UL7HIubNqy5kcLa8U7"
        self.base_url = "https://drive.usercontent.google.com/download"
        self.columnas = [
            "Fecha",
            "Mercado",
            "Lugar_procedencia",
            "Especie",
            "Volumen_kg",
            "Precio_min",
            "Precio_max",
            "Precio_prom",
        ]
        self.data = pd.DataFrame()
        self.data_consolidado = pd.DataFrame()

    def ejecutar(self):
        """Ejecuta el proceso completo.
        """
        start = time()
        self.extraer_datos()
        self.procesar_datos()
        self.consolidar_datos()
        self.exportar_csv()
        end = time()
        logger.info('Tiempo (seg) de ejecucion: {}'.format(round(end - start, 2)))

    def extract_hidden_inputs(self, html: str) -> dict:
        """Extrae inputs hidden del formulario de warning de Google Drive.
        
        Parameters
        ----------
        html : str
            HTML del formulario de warning.
            
        Returns
        -------
        dict
            Diccionario con los pares name-value de inputs hidden.
        """
        pairs = re.findall(
            r'<input[^>]+type="hidden"[^>]+name="([^"]+)"[^>]+value="([^"]*)"',
            html
        )
        return {k: v for k, v in pairs}

    def descargar_desde_gdrive(self) -> BytesIO:
        """Descarga archivo desde Google Drive manejando el warning de archivos grandes.
        
        Returns
        -------
        BytesIO
            Buffer con el contenido del archivo.
        """
        sess = requests.Session()
        sess.headers.update({"User-Agent": "Mozilla/5.0"})
        
        # Intento inicial
        params = {"id": self.file_id, "export": "download", "authuser": "0"}
        r = sess.get(self.base_url, params=params)
        r.raise_for_status()
        
        ct = (r.headers.get("content-type") or "").lower()
        
        # Si es warning HTML, extraer tokens y reintentar
        if "text/html" in ct:
            hidden = self.extract_hidden_inputs(r.text)
            if not hidden:
                raise RuntimeError("No se pudieron extraer tokens del formulario de Google Drive.")
            
            hidden.setdefault("id", self.file_id)
            hidden.setdefault("export", "download")
            hidden.setdefault("authuser", "0")
            
            r = sess.get(self.base_url, params=hidden, stream=True)
            r.raise_for_status()
        
        # Leer contenido en memoria
        buffer = BytesIO()
        for chunk in r.iter_content(1024 * 1024):
            if chunk:
                buffer.write(chunk)
        buffer.seek(0)
        
        return buffer

    def extraer_datos(self):
        """Extrae datos desde Google Drive.
        """
        logger.info('Descargando archivo desde Google Drive...')
        
        try:
            file_buffer = self.descargar_desde_gdrive()
            print("Status: Descarga exitosa")
            
            # Leer Excel
            df = pd.read_excel(
                file_buffer,
                sheet_name="Mayoristas",
                usecols=self.columnas,
                engine="openpyxl",
            )
            
            # Renombrar columnas
            df = df.rename(columns={
                "Fecha": "Fecha",
                "Mercado": "Mercado",
                "Lugar_procedencia": "PROCEDENCIA",
                "Especie": "ESPECIE",
                "Volumen_kg": "KG",
                "Precio_min": "PMIN",
                "Precio_max": "PMAX",
                "Precio_prom": "PPROM",
            })
            
            # Convertir fecha
            df["Fecha"] = pd.to_datetime(df["Fecha"], errors="coerce", dayfirst=True)
            
            # Filtrar por rango de fechas
            fecha_desde_ts = pd.Timestamp(self.fecha_desde)
            fecha_hasta_ts = pd.Timestamp(self.fecha_hasta)
            self.data = df[(df["Fecha"] >= fecha_desde_ts) & (df["Fecha"] <= fecha_hasta_ts)].copy()
            
            logger.info(f'Productos totales extraidos: {self.data.shape[0]}')
            
        except Exception as e:
            logger.error(f'Error al descargar o procesar el archivo: {str(e)}')
            raise RuntimeError("Error al descargar el archivo desde Google Drive") from e

    def procesar_datos(self):
        """Procesa los datos extraidos.
        """
        if not self.data.empty:
            # Reorganizar columnas
            self.data = self.data[[
                "Fecha",
                "Mercado",
                "PROCEDENCIA",
                "ESPECIE",
                "KG",
                "PMIN",
                "PMAX",
                "PPROM",
            ]]
            
            # Convertir a mayusculas
            cols_mayus = ["Mercado", "PROCEDENCIA", "ESPECIE"]
            for col in cols_mayus:
                self.data[col] = self.data[col].astype(str).str.upper()
            # Redondear columnas numericas
            cols_num = ["KG", "PMIN", "PMAX", "PPROM"]
            for col in cols_num:
                self.data[col] = pd.to_numeric(self.data[col], errors="coerce").round(2)
            # Reemplazar procedencias con palabras clave por "IMPORTADO"
            patron_importado = r'ECUADOR|ARICA|CHILE|IMPORTADO'
            self.data.loc[
                self.data['PROCEDENCIA'].str.contains(patron_importado, case=False, na=False, regex=True),
                'PROCEDENCIA'
            ] = 'IMPORTADO'
            
            # Redondear columnas numericas
            cols_num = ["KG", "PMIN", "PMAX", "PPROM"]
            for col in cols_num:
                self.data[col] = pd.to_numeric(self.data[col], errors="coerce").round(2)
            
            # Eliminar duplicados
            self.data.drop_duplicates(inplace=True)
            
            logger.info('Datos procesados correctamente')

    def clasificar_procedencia(self, proc_str):
        """Retorna 'IMPORTADO' si el string contiene la palabra 'IMPORTADO',
        de lo contrario retorna 'NACIONAL'
        
        Parameters
        ----------
        proc_str : str
            String de procedencia a clasificar.
            
        Returns
        -------
        str
            'IMPORTADO' o 'NACIONAL'
        """
        if pd.isna(proc_str):
            return 'NACIONAL'
        proc_upper = str(proc_str).upper()
        if 'IMPORTADO' in proc_upper:
            return 'IMPORTADO'
        return 'NACIONAL'

    def consolidar_datos(self):
        """Consolida registros duplicados clasificando por IMPORTADO/NACIONAL.
        """
        if not self.data.empty:
            self.data_consolidado = self.data.copy()
            
            # Crear columna auxiliar para clasificacion
            self.data_consolidado['TIPO'] = self.data_consolidado['PROCEDENCIA'].apply(
                self.clasificar_procedencia
            )
            
            # Ordenar
            self.data_consolidado.sort_values(
                by=['Fecha', 'Mercado', 'ESPECIE', 'TIPO'],
                inplace=True
            )
            self.data_consolidado.reset_index(drop=True, inplace=True)
            
            # Aplicar logica de consolidacion
            arr = []
            drop = []
            
            for i in range(len(self.data_consolidado) - 1):
                # Comparar: Fecha (0), Mercado (1), ESPECIE (3) y TIPO (8)
                if (self.data_consolidado.iloc[i, 0] == self.data_consolidado.iloc[i+1, 0] and
                    self.data_consolidado.iloc[i, 1] == self.data_consolidado.iloc[i+1, 1] and
                    self.data_consolidado.iloc[i, 3] == self.data_consolidado.iloc[i+1, 3] and
                    self.data_consolidado.iloc[i, 8] == self.data_consolidado.iloc[i+1, 8]):
                    
                    if len(arr) == 0:
                        arr.append(i)
                    arr.append(i+1)
                    drop.append(i+1)
                else:
                    if arr:
                        # Consolidar registros
                        tipo = self.data_consolidado.iloc[arr[0], 8]
                        if tipo == 'IMPORTADO':
                            self.data_consolidado.iloc[arr[0], 2] = "VARIOS IMPORTADO"
                        else:
                            self.data_consolidado.iloc[arr[0], 2] = "VARIOS NACIONAL"
                        
                        self.data_consolidado.iloc[arr[0], 4] = round(
                            self.data_consolidado.iloc[arr, 4].sum(), 1
                        )  # KG
                        self.data_consolidado.iloc[arr[0], 5] = round(
                            self.data_consolidado.iloc[arr, 5].mean(), 1
                        )  # PMIN
                        self.data_consolidado.iloc[arr[0], 6] = round(
                            self.data_consolidado.iloc[arr, 6].mean(), 1
                        )  # PMAX
                        self.data_consolidado.iloc[arr[0], 7] = round(
                            self.data_consolidado.iloc[arr, 7].mean(), 1
                        )  # PPROM
                        arr.clear()
            
            # Procesar el ultimo grupo si existe
            if arr:
                tipo = self.data_consolidado.iloc[arr[0], 8]
                if tipo == 'IMPORTADO':
                    self.data_consolidado.iloc[arr[0], 2] = "VARIOS IMPORTADO"
                else:
                    self.data_consolidado.iloc[arr[0], 2] = "VARIOS NACIONAL"
                
                self.data_consolidado.iloc[arr[0], 4] = round(
                    self.data_consolidado.iloc[arr, 4].sum(), 1
                )
                self.data_consolidado.iloc[arr[0], 5] = round(
                    self.data_consolidado.iloc[arr, 5].mean(), 1
                )
                self.data_consolidado.iloc[arr[0], 6] = round(
                    self.data_consolidado.iloc[arr, 6].mean(), 1
                )
                self.data_consolidado.iloc[arr[0], 7] = round(
                    self.data_consolidado.iloc[arr, 7].mean(), 1
                )
            
            # Eliminar filas duplicadas consolidadas
            self.data_consolidado.drop(index=drop, inplace=True)
            self.data_consolidado.reset_index(drop=True, inplace=True)
            
            # Eliminar columna auxiliar TIPO
            self.data_consolidado.drop(columns=['TIPO'], inplace=True)
            
            logger.info('Datos consolidados correctamente')

    def exportar_csv(self):
        """Exporta data a un archivo CSV.
        """
        stamp = datetime.now().strftime("%Y%m%d")
        
        if not self.data_consolidado.empty:
            nombre = os.path.join(DIR_DATA, f'8_pescados_{stamp}_0945.csv')
            self.data_consolidado.to_csv(
                nombre,
                sep=";",
                index=False,
                encoding="utf-8-sig"
            )
            print(f'8_pescados consolidado ---> {nombre}')
            logger.info(f'Archivo CSV exportado: {nombre}')
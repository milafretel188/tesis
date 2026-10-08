"""Script que ejecuta el proceso completo de extraccion y exportacion de productos de SISAP.
"""
from datetime import date, timedelta
from sisap.mayorista_scraper import MayoristaScraper
from sisap.mayorista_ciudades_scraper import MayoristaCiudadesScraper
from sisap.pesquero_scraper import PescadosScraper
from sisap.minorista_ciudades_scraper import MinoristaCiudadesScraper
from sisap.logger import obtener_logger
# Logs
logger = obtener_logger('SISAP')

# Parametros
fecha_desde = date.today() - timedelta(days=10)
fecha_hasta = date.today()

fecha_santa_anita_desde = date.today() - timedelta(days=10) 
fecha_santa_anita_hasta = date.today() - timedelta(days=1)

fecha_min_may_ciudades_desde = date.today() - timedelta(days=28)   #date.today() - timedelta(days=154) 
fecha_min_may_ciudades_hasta = date.today() - timedelta(days=0)  #date.today() - timedelta(days=125)


def main():
    
    
    mayorista_mercados={
        'santa_anita_precios':[fecha_santa_anita_desde,fecha_santa_anita_hasta],
        'santa_anita_abastecimiento':[fecha_santa_anita_desde,fecha_santa_anita_hasta],
        'verduras_precios':[fecha_desde, fecha_hasta],
        'verduras_abastecimiento':[fecha_desde, fecha_hasta],
        'frutas_precios':[fecha_desde, fecha_hasta],
        'frutas_abastecimiento':[fecha_desde, fecha_hasta],
        'pollos_precios':[fecha_desde, fecha_hasta]
    }
    
    mercados_otros=[
    MayoristaCiudadesScraper(fecha_min_may_ciudades_desde,fecha_min_may_ciudades_hasta),
    MinoristaCiudadesScraper(fecha_min_may_ciudades_desde,fecha_min_may_ciudades_hasta),
    PescadosScraper(fecha_desde, fecha_hasta)
    ]
    
    name=['Mayorista Ciudades','Minorista Ciudades','Pescado']
    llaves=list(mayorista_mercados.keys())
    
    for i in llaves:
        try:
            mercado=MayoristaScraper(i,mayorista_mercados[i][0],mayorista_mercados[i][1])
            mercado.ejecutar()
        except Exception as e:
             logger.debug('Error en el mercado {}'.format(i))
            
    for j in range(len(mercados_otros)):
        try:
            mercados_otros[j].ejecutar()
        except Exception as e:
             logger.debug('Error en el mercado {}'.format(name[j]))
            
    
            
if __name__ == '__main__':
    main()

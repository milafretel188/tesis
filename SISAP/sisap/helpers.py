import os

PRODUCTOS = 'productos[]=0611&productos[]=0202&productos[]=0615&productos[]=0506&productos[]=0306&productos[]=0105&productos[]=0628&productos[]=0204&productos[]=1010&productos[]=0228&productos[]=0637&productos[]=0231&productos[]=0203&productos[]=1005&productos[]=0212&productos[]=1011&productos[]=0614&productos[]=0502&productos[]=0629&productos[]=0405&productos[]=0401&productos[]=1201&productos[]=0229&productos[]=1105&productos[]=0301&productos[]=0608&productos[]=1101&productos[]=0501&productos[]=0626&productos[]=0403&productos[]=0504&productos[]=0302&productos[]=0102&productos[]=0622&productos[]=0603&productos[]=0631&productos[]=0620&productos[]=0619&productos[]=0607&productos[]=0230&productos[]=0104&productos[]=0633&productos[]=1305&productos[]=0101&productos[]=0627&productos[]=1001&productos[]=0303&productos[]=0617&productos[]=1104'

CIUDADES = ['100000','110000','120000','130000','140000','150000','160000','170000','180000','190000','200000','210000','220000','230000',
'240000','250000','010000','020000','030000','030201','040000','050000','060000','060401','060801','070000','080000','090000']

# Rutas absolutas del modulo: no dependen de la carpeta desde donde se ejecuta
DIR_SISAP = os.path.dirname(os.path.abspath(__file__))   # SISAP/sisap
DIR_RAIZ = os.path.dirname(DIR_SISAP)                    # SISAP
DIR_DATA = os.path.join(DIR_RAIZ, 'data')
DIR_LOGS = os.path.join(DIR_RAIZ, 'logs')

"""Genera un catálogo SINTÉTICO de alimentos y preparaciones peruanas con el formato de carga de la plataforma
(docs/proyecto/FORMATOS_DATOS.md), para probar y mostrar la plataforma mientras no estén disponibles las Tablas
peruanas de composición de alimentos (INS, 2017) ni el catálogo revisado por el nutricionista.

- Los nutrientes por 100 g son valores APROXIMADOS de referencia general, no los de las Tablas del INS.
- Las recetas y cantidades son ilustrativas y no fueron revisadas por un nutricionista (revisada = no).
- Las equivalencias usan los nombres reales de los productos del SISAP, de modo que el costo se calcula con
  los precios reales extraídos por la plataforma.

Para reemplazarlo, se cargan los archivos reales con los mismos comandos (ver README.md de esta carpeta).

    python generar_catalogo.py      # escribe los cuatro CSV en esta carpeta
"""
import csv
from pathlib import Path

CARPETA = Path(__file__).resolve().parent

# código, nombre, grupo, kcal, proteínas, grasas, carbohidratos, fibra, fracción comestible, fruta/verdura,
# productos del SISAP (minorista de Lima y mayorista), kg por unidad de venta
ALIMENTOS = [
    ("S01", "Arroz blanco pilado", "cereales", 358, 7.0, 0.6, 78.9, 1.0, 1, False, ["Arroz superior", "Arroz Superior"], 1),
    ("S02", "Fideos de trigo", "cereales", 360, 12.0, 1.5, 74.0, 3.0, 1, False, ["Fideos Molitalia Spaghetti / Tallarin", "Fideos Anita A Granel"], 1),
    ("S03", "Quinua", "cereales", 368, 14.1, 6.1, 64.2, 7.0, 1, False, ["Quinua blanca", "Quinua Blanca"], 1),
    ("S04", "Papa amarilla", "tubérculos", 97, 2.0, 0.1, 22.0, 1.8, 0.80, False, ["Papa amarilla", "Papa Amarilla"], 1),
    ("S05", "Papa blanca", "tubérculos", 80, 2.0, 0.1, 18.0, 1.8, 0.85, False, ["Papa canchan", "Papa Canchan"], 1),
    ("S06", "Camote amarillo", "tubérculos", 86, 1.6, 0.1, 20.1, 3.0, 0.80, False, ["Camote amarillo", "Camote Amarillo"], 1),
    ("S07", "Yuca", "tubérculos", 160, 1.4, 0.3, 38.1, 1.8, 0.75, False, ["Yuca amarilla", "Yuca Amarilla"], 1),
    ("S08", "Choclo", "cereales", 96, 3.4, 1.5, 21.0, 2.4, 0.45, False, ["Choclo (tipo cusco)", "Choclo ( Tipo Cusco)"], 1),
    ("S09", "Lenteja", "menestras", 352, 24.6, 1.1, 60.0, 10.7, 1, False, ["Lenteja"], 1),
    ("S10", "Frijol canario", "menestras", 341, 21.4, 1.4, 61.3, 15.2, 1, False, ["Frijol canario", "Frijol Canario"], 1),
    ("S11", "Garbanzo", "menestras", 364, 19.3, 6.0, 60.7, 17.4, 1, False, ["Garbanzo"], 1),
    ("S12", "Arveja verde", "verduras", 81, 5.4, 0.4, 14.5, 5.1, 0.45, True, ["Arveja verde americana", "Arveja Verde Americana"], 1),
    ("S13", "Haba verde", "verduras", 88, 7.9, 0.7, 17.6, 7.0, 0.40, True, ["Haba verde serrana", "Haba Verde Serrana"], 1),
    ("S14", "Vainita", "verduras", 31, 1.8, 0.2, 7.0, 2.7, 0.90, True, ["Vainita americana", "Vainita Americana"], 1),
    ("S15", "Zanahoria", "verduras", 41, 0.9, 0.2, 9.6, 2.8, 0.85, True, ["Zanahoria"], 1),
    ("S16", "Tomate", "verduras", 18, 0.9, 0.2, 3.9, 1.2, 0.95, True, ["Tomate"], 1),
    ("S17", "Cebolla roja", "verduras", 40, 1.1, 0.1, 9.3, 1.7, 0.90, True, ["Cebolla cabeza roja", "Cebolla Cabeza Roja"], 1),
    ("S18", "Zapallo macre", "verduras", 26, 1.0, 0.1, 6.5, 0.5, 0.75, True, ["Zapallo macre", "Zapallo Macre"], 1),
    ("S19", "Brócoli", "verduras", 34, 2.8, 0.4, 6.6, 2.6, 0.60, True, ["Brocoli"], 1),
    ("S20", "Espinaca", "verduras", 23, 2.9, 0.4, 3.6, 2.2, 0.70, True, ["Espinaca"], 1),
    ("S21", "Lechuga", "verduras", 15, 1.4, 0.2, 2.9, 1.3, 0.75, True, ["Lechuga Criolla Seda"], 1),
    ("S22", "Beterraga", "verduras", 43, 1.6, 0.2, 9.6, 2.8, 0.80, True, ["Beterraga"], 1),
    ("S23", "Pimiento", "verduras", 26, 1.0, 0.3, 6.0, 2.1, 0.85, True, ["Pimiento Morron"], 1),
    ("S24", "Zapallo italiano", "verduras", 17, 1.2, 0.3, 3.1, 1.0, 0.95, True, ["Zapallo Italiano"], 1),
    ("S25", "Ají amarillo", "verduras", 40, 1.9, 0.4, 8.8, 3.0, 0.85, False, ["Aji escabeche", "Aji Escabeche"], 1),
    ("S26", "Ajo", "condimentos", 149, 6.4, 0.5, 33.1, 2.1, 0.85, False, ["Ajo criollo o napuri", "Ajo Criollo O Napuri"], 1),
    ("S27", "Culantro", "condimentos", 23, 2.1, 0.5, 3.7, 2.8, 0.80, False, ["Culantro"], 1),
    ("S28", "Limón", "frutas", 29, 1.1, 0.3, 9.3, 2.8, 0.45, False, ["Limon sutil bolsa", "Limon Sutil Bolsa"], 1),
    ("S29", "Palta", "frutas", 160, 2.0, 14.7, 8.5, 6.7, 0.70, True, ["Palta fuerte", "Palta Fuerte"], 1),
    ("S30", "Plátano de seda", "frutas", 89, 1.1, 0.3, 22.8, 2.6, 0.65, True, ["Platano seda congo", "Platano Seda Congo"], 1),
    ("S31", "Manzana", "frutas", 52, 0.3, 0.2, 13.8, 2.4, 0.90, True, ["Manzana delicia", "Manzana Delicia"], 1),
    ("S32", "Mandarina", "frutas", 53, 0.8, 0.3, 13.3, 1.8, 0.75, True, ["Mandarina satsuma", "Mandarina Satsuma"], 1),
    ("S33", "Papaya", "frutas", 43, 0.5, 0.3, 10.8, 1.7, 0.70, True, ["Papaya"], 1),
    ("S34", "Piña", "frutas", 50, 0.5, 0.1, 13.1, 1.4, 0.55, True, ["Piña golden", "Piña Golden"], 1),
    ("S35", "Granadilla", "frutas", 97, 2.2, 0.7, 23.4, 10.4, 0.50, True, ["Granadilla (selva)", "Granadilla ( Selva)"], 1),
    ("S36", "Pollo, carne sin piel", "carnes", 150, 21.0, 7.0, 0.0, 0.0, 0.70, False, ["Carne de pollo (eviscerado)"], 1),
    ("S37", "Res, bistec", "carnes", 160, 21.0, 8.0, 0.0, 0.0, 1, False, ["Carne de vacuno (bistec)"], 1),
    ("S38", "Bonito", "pescados", 138, 23.0, 5.0, 0.0, 0.0, 0.60, False, ["Pescado bonito fresco"], 1),
    ("S39", "Jurel", "pescados", 120, 20.0, 4.5, 0.0, 0.0, 0.55, False, ["Pescado jurel fresco"], 1),
    ("S40", "Huevo de gallina", "huevos", 143, 12.6, 9.5, 0.7, 0.0, 0.88, False, ["Huevos rosados", "Huevos Rosados"], 1),
    ("S41", "Leche evaporada", "lácteos", 134, 6.8, 7.6, 10.0, 0.0, 1, False, ["Leche reconstituida (azul) 395 gr"], 0.395),
    ("S42", "Aceite vegetal", "grasas", 884, 0.0, 100.0, 0.0, 0.0, 1, False, ["Aceite clásico botella 900 ml"], 0.92),
    ("S43", "Azúcar rubia", "azúcares", 380, 0.0, 0.0, 98.0, 0.0, 1, False, ["Azucar rubia nacional (granel)"], 1),
]

# nombre, tipo, minutos, [(código, gramos comestibles)], pasos
PREPARACIONES = [
    # Desayunos
    ("Quinua con manzana", "desayuno", 25, [("S03", 40), ("S31", 120), ("S41", 60), ("S43", 6)],
     ["Lave la quinua y cocínela en agua durante 15 minutos", "Agregue la manzana picada y cocine 5 minutos más",
      "Añada la leche y el azúcar, y sirva tibia"]),
    ("Camote con huevo y palta", "desayuno", 20, [("S06", 140), ("S40", 55), ("S29", 40), ("S16", 60)],
     ["Sancoche el camote con cáscara hasta que esté suave", "Cocine el huevo 9 minutos",
      "Sirva con la palta y el tomate en rodajas"]),
    ("Tortilla de espinaca con papa", "desayuno", 20, [("S40", 110), ("S20", 70), ("S04", 110), ("S42", 5), ("S17", 25)],
     ["Sancoche la papa y córtela en cubos", "Saltee la cebolla y la espinaca con el aceite",
      "Agregue los huevos batidos y la papa, y cocine por ambos lados"]),
    ("Batido de plátano y papaya", "desayuno", 5, [("S30", 120), ("S33", 150), ("S41", 70), ("S03", 15)],
     ["Pele y trocee las frutas", "Licúe las frutas con la leche y la quinua cocida", "Sirva de inmediato"]),
    ("Choclo con huevo y mandarina", "desayuno", 25, [("S08", 140), ("S40", 55), ("S32", 130)],
     ["Sancoche el choclo 20 minutos", "Cocine el huevo 9 minutos", "Sirva con la mandarina pelada"]),
    ("Mazamorra de quinua con piña", "desayuno", 25, [("S03", 35), ("S34", 120), ("S41", 50), ("S43", 8)],
     ["Cocine la quinua en agua", "Agregue la piña picada y la leche", "Endulce y cocine hasta que espese"]),
    ("Yuca con huevo revuelto y tomate", "desayuno", 25, [("S07", 110), ("S40", 55), ("S16", 90), ("S17", 25), ("S42", 3)],
     ["Sancoche la yuca", "Revuelva el huevo con la cebolla y el tomate picados", "Sirva la yuca con el revuelto"]),
    ("Ensalada de frutas con quinua", "desayuno", 10, [("S33", 120), ("S30", 80), ("S31", 80), ("S35", 50), ("S03", 20)],
     ["Pique la papaya, el plátano y la manzana", "Agregue la pulpa de la granadilla", "Espolvoree la quinua cocida"]),
    ("Quinua con plátano y huevo", "desayuno", 25, [("S03", 50), ("S30", 120), ("S41", 60), ("S40", 55)],
     ["Cocine la quinua con la leche", "Agregue el plátano en rodajas", "Sirva con el huevo sancochado"]),
    ("Tortilla de papa con palta", "desayuno", 25, [("S40", 110), ("S04", 180), ("S29", 60), ("S42", 6), ("S16", 60)],
     ["Sancoche la papa y córtela en láminas", "Cocine la tortilla con los huevos batidos", "Sirva con palta y tomate"]),
    ("Camote con pollo y palta", "desayuno", 25, [("S06", 180), ("S36", 80), ("S29", 50), ("S16", 60)],
     ["Sancoche el camote", "Desmenuce el pollo cocido", "Sirva con palta y tomate"]),
    # Almuerzos
    ("Tacu tacu con bistec", "almuerzo", 40, [("S10", 60), ("S01", 80), ("S37", 100), ("S42", 10), ("S17", 50), ("S16", 60), ("S28", 5)],
     ["Mezcle los frejoles cocidos con el arroz y un aderezo de cebolla", "Dore la mezcla en la sartén",
      "Sirva con el bistec a la plancha y salsa criolla"]),
    ("Arroz chaufa de pollo", "almuerzo", 30, [("S01", 90), ("S36", 100), ("S40", 55), ("S23", 40), ("S17", 30), ("S12", 30), ("S42", 10)],
     ["Cocine el arroz y déjelo enfriar", "Saltee el pollo, el pimiento y la arveja", "Agregue el arroz y el huevo revuelto"]),
    ("Tallarín saltado de res", "almuerzo", 30, [("S02", 100), ("S37", 90), ("S16", 90), ("S17", 60), ("S23", 40), ("S42", 10)],
     ["Cocine los fideos", "Saltee la carne con la cebolla, el tomate y el pimiento", "Mezcle con los fideos"]),
    ("Lentejas con arroz y ensalada", "almuerzo", 40, [("S09", 60), ("S01", 70), ("S17", 30), ("S16", 80), ("S21", 50), ("S15", 30), ("S42", 7), ("S26", 3)],
     ["Remoje las lentejas y cocínelas hasta que estén suaves", "Prepare un aderezo de cebolla y ajo, y agréguelo a las lentejas",
      "Cocine el arroz", "Sirva con la ensalada de lechuga, tomate y zanahoria"]),
    ("Arroz con pollo", "almuerzo", 50, [("S01", 70), ("S36", 110), ("S12", 40), ("S15", 40), ("S27", 10), ("S23", 20), ("S17", 20), ("S42", 7)],
     ["Dore el pollo con un poco de aceite", "Licúe el culantro y agréguelo al aderezo de cebolla",
      "Añada el arroz, las verduras y el agua, y cocine tapado"]),
    ("Pescado sudado con yuca", "almuerzo", 35, [("S39", 150), ("S07", 120), ("S16", 100), ("S17", 60), ("S25", 10), ("S27", 5), ("S42", 5)],
     ["Sancoche la yuca", "Prepare una base de cebolla, tomate y ají", "Cocine el pescado tapado sobre la base 10 minutos"]),
    ("Tallarines rojos con pollo", "almuerzo", 40, [("S02", 80), ("S36", 90), ("S16", 150), ("S15", 30), ("S17", 30), ("S42", 7), ("S26", 3)],
     ["Cocine los fideos", "Prepare la salsa con tomate licuado, cebolla, ajo y zanahoria", "Cocine el pollo en la salsa y mezcle"]),
    ("Frejoles con arroz y salsa criolla", "almuerzo", 60, [("S10", 60), ("S01", 60), ("S17", 50), ("S16", 60), ("S28", 10), ("S42", 7)],
     ["Remoje los frejoles y cocínelos", "Cocine el arroz", "Prepare la salsa criolla con cebolla, tomate y limón"]),
    ("Seco de res con frejoles", "almuerzo", 60, [("S37", 100), ("S10", 40), ("S01", 50), ("S27", 10), ("S12", 30), ("S15", 30), ("S17", 30), ("S42", 7)],
     ["Dore la carne", "Agregue el culantro licuado y las verduras, y cocine a fuego lento",
      "Sirva con los frejoles cocidos y el arroz"]),
    ("Saltado de vainitas con pollo", "almuerzo", 30, [("S14", 120), ("S36", 90), ("S16", 60), ("S17", 50), ("S01", 70), ("S42", 7)],
     ["Corte el pollo en tiras y saltéelo", "Agregue las vainitas, la cebolla y el tomate", "Sirva con arroz"]),
    ("Lomo saltado con papa sancochada", "almuerzo", 30, [("S37", 100), ("S16", 100), ("S17", 80), ("S04", 140), ("S01", 50), ("S42", 7)],
     ["Saltee la carne a fuego alto", "Agregue la cebolla y el tomate en gajos", "Sirva con la papa sancochada y el arroz"]),
    ("Estofado de pollo con papa", "almuerzo", 45, [("S36", 110), ("S04", 140), ("S15", 50), ("S12", 40), ("S16", 60), ("S17", 30), ("S01", 50), ("S42", 6)],
     ["Dore el pollo", "Agregue el tomate licuado, la zanahoria y la arveja", "Añada la papa y cocine hasta que esté suave"]),
    ("Ensalada de quinua con pollo", "almuerzo", 30, [("S03", 50), ("S36", 80), ("S16", 90), ("S21", 60), ("S29", 40), ("S08", 40), ("S28", 10), ("S42", 5)],
     ["Cocine la quinua y déjela enfriar", "Cocine el pollo y desmenúcelo", "Mezcle con las verduras y aliñe con limón"]),
    ("Bonito a la plancha con camote", "almuerzo", 30, [("S38", 140), ("S06", 150), ("S21", 60), ("S16", 80), ("S22", 60), ("S42", 6), ("S28", 10)],
     ["Sancoche el camote y la beterraga", "Cocine el pescado a la plancha", "Sirva con la ensalada aliñada con limón"]),
    ("Garbanzos guisados con arroz", "almuerzo", 60, [("S11", 55), ("S01", 60), ("S18", 80), ("S15", 40), ("S17", 30), ("S16", 50), ("S42", 7)],
     ["Remoje y cocine los garbanzos", "Prepare el aderezo con cebolla y tomate", "Agregue el zapallo y la zanahoria, y sirva con arroz"]),
    # Cenas
    ("Sopa de quinua con verduras", "cena", 35, [("S03", 40), ("S05", 80), ("S15", 50), ("S18", 60), ("S14", 40), ("S13", 30), ("S17", 20), ("S36", 50), ("S42", 3)],
     ["Prepare un caldo con el pollo", "Agregue la quinua y las verduras picadas", "Cocine 20 minutos"]),
    ("Tortilla de verduras con ensalada", "cena", 20, [("S40", 110), ("S24", 80), ("S17", 30), ("S16", 60), ("S21", 60), ("S05", 100), ("S42", 6)],
     ["Saltee el zapallo italiano y la cebolla", "Agregue los huevos batidos y cocine", "Sirva con papa y ensalada"]),
    ("Pollo a la plancha con puré de zapallo", "cena", 30, [("S36", 100), ("S18", 150), ("S05", 100), ("S19", 80), ("S42", 5)],
     ["Cocine el zapallo y la papa, y haga un puré", "Cocine el pollo a la plancha", "Sirva con el brócoli al vapor"]),
    ("Causa de pollo", "cena", 40, [("S04", 150), ("S36", 70), ("S29", 40), ("S28", 10), ("S25", 10), ("S42", 5), ("S16", 50)],
     ["Sancoche la papa y prénsela con limón y ají", "Rellene con el pollo desmenuzado y la palta", "Decore con tomate"]),
    ("Menestrón ligero", "cena", 50, [("S10", 30), ("S18", 60), ("S14", 40), ("S15", 40), ("S08", 50), ("S05", 70), ("S20", 40), ("S02", 20), ("S37", 40)],
     ["Cocine la carne y los frejoles", "Agregue las verduras y los fideos", "Cocine hasta que todo esté suave"]),
    ("Chaufa de quinua", "cena", 25, [("S03", 50), ("S40", 55), ("S36", 40), ("S23", 40), ("S17", 30), ("S15", 40), ("S42", 6)],
     ["Cocine la quinua", "Saltee el pollo y las verduras", "Agregue la quinua y el huevo revuelto"]),
    ("Jurel al vapor con verduras y yuca", "cena", 30, [("S39", 120), ("S19", 80), ("S15", 50), ("S14", 50), ("S07", 80), ("S42", 5)],
     ["Cocine el pescado al vapor", "Saltee las verduras", "Sirva con la yuca sancochada"]),
    ("Crema de zapallo con huevo", "cena", 30, [("S18", 200), ("S05", 80), ("S41", 40), ("S17", 30), ("S40", 55), ("S21", 60), ("S16", 60), ("S42", 4)],
     ["Cocine el zapallo con la papa y la cebolla", "Licúe con la leche", "Sirva con el huevo duro y la ensalada"]),
    ("Solterito de habas y choclo", "cena", 25, [("S13", 80), ("S08", 60), ("S16", 80), ("S17", 40), ("S40", 55), ("S29", 30), ("S42", 5), ("S28", 10)],
     ["Sancoche las habas y el choclo", "Pique el tomate y la cebolla", "Mezcle todo con el huevo y la palta, y aliñe con limón"]),
    ("Ají de pollo con papa", "cena", 45, [("S36", 100), ("S04", 180), ("S25", 30), ("S41", 50), ("S17", 30), ("S01", 40), ("S42", 8)],
     ["Prepare un aderezo de cebolla y ají amarillo licuado", "Agregue el pollo deshilachado y la leche",
      "Sirva sobre papa sancochada con un poco de arroz"]),
    ("Bistec con papa y ensalada", "cena", 25, [("S37", 120), ("S05", 200), ("S21", 60), ("S16", 80), ("S42", 8), ("S28", 5)],
     ["Sancoche la papa", "Cocine el bistec a la plancha", "Sirva con la ensalada aliñada con limón"]),
    # Refrigerios
    ("Camote con palta", "refrigerio", 20, [("S06", 120), ("S29", 60)], ["Sancoche el camote", "Sirva con la palta en láminas"]),
    ("Batido de plátano", "refrigerio", 5, [("S30", 150), ("S41", 80)], ["Licúe el plátano con la leche"]),
    ("Choclo con huevo", "refrigerio", 20, [("S08", 120), ("S40", 55)], ["Sancoche el choclo y el huevo", "Sirva tibio"]),
    ("Plátano de seda", "refrigerio", 2, [("S30", 150)], ["Pele y sirva"]),
    ("Mandarinas", "refrigerio", 2, [("S32", 200)], ["Pele y sirva"]),
    ("Manzana", "refrigerio", 2, [("S31", 180)], ["Lave y sirva"]),
    ("Papaya picada", "refrigerio", 5, [("S33", 200)], ["Pele, retire las pepas y pique"]),
    ("Granadilla", "refrigerio", 2, [("S35", 120)], ["Abra y sirva la pulpa"]),
    ("Choclo con habas", "refrigerio", 20, [("S08", 100), ("S13", 50)], ["Sancoche el choclo y las habas", "Sirva tibio"]),
    ("Palta con tomate", "refrigerio", 5, [("S29", 50), ("S16", 100), ("S28", 5)], ["Corte en cubos y aliñe con limón"]),
    ("Piña con huevo duro", "refrigerio", 12, [("S34", 150), ("S40", 55)], ["Cocine el huevo 9 minutos", "Sirva con la piña picada"]),
]


def escribir(nombre, encabezado, filas):
    with open(CARPETA / nombre, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(encabezado)
        w.writerows(filas)


def main():
    codigos = {a[0] for a in ALIMENTOS}
    escribir("alimentos.csv", ["codigo", "nombre", "grupo", "energia_kcal", "proteinas_g", "grasas_g", "carbohidratos_g",
                               "fibra_g", "fraccion_comestible", "fruta_o_verdura"],
             [[c, n, g, k, p, gr, ch, fi, fr, "sí" if fv else "no"] for c, n, g, k, p, gr, ch, fi, fr, fv, _, _ in ALIMENTOS])
    escribir("equivalencias.csv", ["producto_sisap", "alimento_codigo", "kg_por_unidad", "revisado", "nota"],
             [[prod, c, kg, "no", "Equivalencia sintética"] for c, *_, productos, kg in ALIMENTOS for prod in productos])
    escribir("preparaciones.csv", ["nombre", "tipo_comida", "porciones", "pasos", "revisada", "tiempo_min"],
             [[n, t, 1, " | ".join(pasos), "no", m] for n, t, m, _, pasos in PREPARACIONES])
    filas = []
    for n, _, _, ingredientes, _ in PREPARACIONES:
        for c, g in ingredientes:
            assert c in codigos, (n, c)
            filas.append([n, c, g])
    escribir("ingredientes.csv", ["preparacion", "alimento_codigo", "cantidad_g"], filas)
    print(f"{len(ALIMENTOS)} alimentos, {len(PREPARACIONES)} preparaciones en {CARPETA}")


if __name__ == "__main__":
    main()

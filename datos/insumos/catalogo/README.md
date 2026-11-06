# Catálogo de la plataforma

Catálogo con el que funciona la plataforma desplegada (noviembre de 2026). Reemplaza al catálogo sintético
de `../sintetico/`, que se conserva solo para las pruebas automatizadas.

- `alimentos.csv`: 49 alimentos con los valores de las **Tablas peruanas de composición de alimentos**
  (Instituto Nacional de Salud, 2017, 10.ª ed.), con su código INS, por 100 g de parte comestible. Los
  carbohidratos son los disponibles (totales menos fibra dietaria), coherentes con la energía de las Tablas.
  La palta no cuenta como fruta o verdura para las 5 porciones diarias, por ser una fuente de grasa.
- `equivalencias.csv`: vínculo con los productos del SISAP. El portal publica cada precio en soles por kg,
  por litro o por unidad; los envasados vendidos por unidad (leche en lata, aceite en botella, leche en
  bolsa) se convierten con `kg_por_unidad`.
- `preparaciones.csv` e `ingredientes.csv`: 58 preparaciones peruanas (11 desayunos, 19 almuerzos,
  12 cenas y 16 refrigerios), con porciones para adultos con exceso de peso: poco aceite (3 a 7 g por
  porción), arroz moderado, papa sancochada en lugar de frita, menestras con limón para el hierro y frutas
  enteras en lugar de jugos.

Los genera `generar_catalogo.py`. Se cargan desde `app/backend`:

```bash
.venv/Scripts/python -m app.cli importar-alimentos ../../datos/insumos/catalogo/alimentos.csv
.venv/Scripts/python -m app.cli importar-equivalencias ../../datos/insumos/catalogo/equivalencias.csv
.venv/Scripts/python -m app.cli importar-preparaciones ../../datos/insumos/catalogo/preparaciones.csv ../../datos/insumos/catalogo/ingredientes.csv
```

Verificación con 100 perfiles de prueba y los precios del SISAP (Anexo 3, sección 5.3): 78 con plan,
X1.1 = X1.2 = 100 %, costo medio S/ 9,98 diarios, mediana de 2,8 s por plan.

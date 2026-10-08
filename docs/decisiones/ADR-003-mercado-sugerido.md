# ADR-003. Precios del plan y mercado sugerido (RF10, HU10)

- **Estado:** aprobada (sprint 0, 8 de octubre de 2026); parámetros μ y U por validar en el sprint 3
- **Historias afectadas:** HU08, HU09, HU10, HU17

## Contexto

Para Lima Metropolitana, el SISAP publica:

- el **precio mayorista** promedio diario en cuatro mercados: Santa Anita (abarrotes, menestras, huevos,
  aceites), Gran Mercado Mayorista de Lima (verduras y tubérculos), Mercado Mayorista N.° 2 de Frutas y
  aves vivas;
- un **precio minorista** promedio para toda la ciudad (72 productos el 8/10/2026), sin desagregar por
  mercado ni por distrito.

No hay precios minoristas por mercado, así que la idea original de comparar mercados de barrio cercanos
no tiene datos que la sostengan.

### Evidencia (extracción del 8/10/2026, mediana de los últimos 10 días)

Se emparejaron por nombre 56 productos que aparecen en el precio minorista de Lima y en algún mercado
mayorista:

| Mercado mayorista | Productos | Minorista / mayorista (mediana) |
|---|---|---|
| Gran Mercado Mayorista (verduras) | 22 | 2,15 |
| Mercado N.° 2 de Frutas | 25 | 2,19 |
| Santa Anita (abarrotes) | 9 | 1,43 |
| **Total** | **56** | **2,13** |

Las proporciones son coherentes producto a producto (de 1,2 a 3,8), lo que indica que el precio mayorista
de Lima está en soles por kilogramo (por litro en aceites), aunque el portal no lo dice.

## Decisión

1. **Costo de las preparaciones y presupuesto (HU08, HU09):** se usa el **precio minorista promedio de
   Lima**, que es lo que paga un consumidor en un mercado de su zona. Así el plan respeta el presupuesto
   sin suponer que el usuario irá a un mayorista. Si un insumo no tiene precio minorista, se estima como
   precio mayorista × la mediana de la razón minorista/mayorista de su mercado en los últimos 28 días.
2. **Mercado sugerido (HU10):** los mercados candidatos son el **mercado de la zona** (precio minorista,
   distancia 0) y los **tres mercados mayoristas de alimentos** (Santa Anita, Gran Mercado Mayorista y
   Mercado N.° 2). Para cada candidato *k* se calcula, con la fórmula del Anexo 3:

   S_k = Σ_i Q_i · p_ik + μ · dist(u, k)

   donde p_ik es el precio mayorista si el mercado *k* vende el insumo *i* y el precio minorista si no
   (ese insumo se compra en la zona), y dist(u, k) es la distancia del centroide del distrito del usuario
   al mercado. Se sugiere el mayorista *k** solo si el ahorro frente a la zona, S_zona − S_k*, supera un
   umbral U; si no, se sugiere comprar todo en la zona.
3. **Presentación:** la lista se agrupa por lugar de compra («en el Gran Mercado Mayorista», «en tu
   mercado») con el costo estimado de cada grupo y el ahorro estimado.

## Limitaciones y parámetros

- El precio mayorista corresponde a ventas por volumen; quien compra cantidades de un hogar paga algo más.
  Por eso el ahorro mostrado es un máximo estimado y el umbral U evita sugerir viajes por ahorros pequeños.
- μ (costo de traslado por km, ida y vuelta) y U se fijan en el sprint 3 con valores de referencia de
  transporte público de Lima, y se documentan en el Anexo 3.
- Se necesita una tabla con el centroide de los distritos de Lima Metropolitana y la ubicación de los
  tres mercados (sprint 3).

## Consecuencias en la tesis

- RF10, HU10 y el caso de prueba CP06 del Anexo 3 se redactan con estos candidatos.
- El conjunto K_u de la sección 4.3 del Anexo 3 se define como {zona} ∪ {mayoristas}.

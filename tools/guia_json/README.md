# De la guía a las lecturas de Arkham Horror LCG

## Qué archivo usar

En `combinados/` está la versión para revisar antes de integrarla. Conserva todos los objetos de narración existentes, sus textos editados, las rutas de audio, los segmentos, las cartas y los metadatos. Cada lectura nueva lleva `audio: ""`. El reproductor ya contempla este caso. No se ha modificado el catálogo activo.

En `solo_pdf/` se puede comprobar la extracción independiente. Ningún texto se toma del catálogo. La estructura es la que consume la aplicación, con identificadores deterministas, sin imágenes ni audios asignados y con las listas de actos y planes vacías. La identificación de la campaña, su título de presentación y algunas etiquetas proceden de su perfil. Se presupone campaña oficial, era 1 y beta. Los identificadores de esta variante no deben usarse para reemplazar los del catálogo con grabaciones.

En `revision/` hay un registro por lectura, con página, columna, límites verticales, identificador y, cuando existe, correspondencia con el catálogo y diferencias de palabras o signos. Por ejemplo, `8R383` indica la página 8 del PDF, columna derecha, línea base a 383 puntos desde arriba. `L` indica la izquierda. Los informes pueden revelar detalles de la historia.

## Resultado en las tres ediciones revisadas

| Campaña | Lecturas previas de guía | Localizadas | Mismas palabras | Nuevas | Total de guía | Entradas de cartas preservadas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dunwich | 52 | 52 | 50 | 0 | 52 | 103 |
| Carcosa | 70 | 70 | 70 | 2 | 72 | 99 |
| La Era olvidada | 43 | 43 | 42 | 71 | 114 | 0 |
| Total | 165 | 165 | 162 | 73 | 238 | 202 |

La comparación ignora diferencias de mayúsculas, espacios y puntuación en la columna «Mismas palabras». Se cuenta cada locución por separado. El prólogo de Carcosa tiene dos segmentos dentro de un solo ítem. Por eso las copias combinadas suman 439 ítems y las 238 lecturas de guía más las 202 entradas de cartas suman 440. Las cartas se cuentan por ítem, incluso cuando incluyen varios segmentos.

Las tres diferencias léxicas son «acechándolo» frente a «achechándolo» y «a» frente a «la» en Dunwich (páginas 5 y 19), y «pude» frente a «puse» en La Era olvidada (página 7). La primera variante es la del catálogo. La combinación conserva la redacción grabada. La prueba mide recuperación del catálogo después de ajustar los perfiles a estas ediciones. No mide la precisión en otra campaña ni acredita por sí sola la cobertura de textos sin referencia.

- **La Era olvidada.** El catálogo terminaba en el escenario IV. Se suman dos desenlaces condicionados por la Furia de Yig en el escenario II (página 8), los interludios III a V, las partes V-A y V-B, los escenarios VI a VIII, el epílogo y el escenario secreto IX. Se asignaron títulos descriptivos a pasajes breves sin encabezado. La guía sigue siendo necesaria para elegir las ramas. Hay que revisar especialmente esos títulos, las dos opciones de derrota y los textos nuevos antes de grabar.
- **Carcosa.** La resolución 5 del último escenario y el epílogo aparecen en las páginas 31 y 32. El epílogo tiene una condición de lectura privada que se indica en su etiqueta. Se mantiene vacío su audio.
- **Dunwich.** Se recuperaron los dos escenarios iniciales alternativos, los destinos de los personajes y los dos epílogos. No se encontraron lecturas nuevas siguiendo el criterio de selección del catálogo.

## Patrón y decisiones

1. Las tres guías tienen capa de texto y dos columnas. Se usa PyMuPDF para ordenar las líneas por página, columna y coordenada vertical. La extracción plana puede anteponer las resoluciones de la derecha a la introducción de la izquierda.
2. Los títulos en Teutonic delimitan escenas. «NO LEAS ESTO» abre las resoluciones. «Preparación» y otros apartados técnicos interrumpen la lectura. Se aprovechan la cursiva de Arno Pro, las negritas de las etiquetas y las fuentes de fechas y anotaciones. Se reconstruyen párrafos y cortes silábicos.
3. Se excluyen reglas, recompensas, decisiones de navegación, títulos de cartas y acotaciones de diario que el catálogo omite. Se separan las alternativas narrativas incluso cuando comparten el principio. En el caso de textos sin título, los de menos de 240 caracteres necesitan una etiqueta en el perfil para entrar. La exploración permite revisar también los descartados.
4. La cadena de datos es `intro.items` o `scenarios[].components[].items`. Las entradas simples tienen `id`, `label`, `text` y `audio`. Las compuestas pueden incluir `segments`, `content`, `src` y `noAutoPlay`. Se comparan las palabras dentro de cada capítulo con SequenceMatcher, umbral 0,96. Si la coincidencia es insuficiente o ambigua, se detiene la combinación para revisar. Las grabaciones nunca se asignan por posición.
5. Los interludios de Dunwich son escenarios separados en el catálogo. Carcosa y La Era olvidada los agrupan. En las copias agrupadas, el primer componente mantiene `interludio` y los siguientes usan `interludio_2`, `interludio_3` y así sucesivamente. Esto evita que la búsqueda por tipo de `resolveNavItems` devuelva siempre el primer bloque. Los IDs de los ítems se mantienen.
6. Las guías no incluyen los textos completos de las cartas de acto y plan. Para cubrirlas hace falta otra fuente. Tampoco permiten deducir las convenciones antiguas de nombres de MP3, el banner, las voces ni la edición para locución.

El directorio español contiene seis campañas, tres independientes y la configuración ambiental. Los independientes usan normalmente `components` directamente. Hay variantes con códices y contenidos aún sin publicar. Solo existen parejas PDF y JSON para estas tres campañas. El generador no intenta cubrir códices, otras maquetaciones ni PDF escaneados sin capa de texto.

## Ejecutar desde la raíz de ahlcg_audio

Requiere Python 3.11 o posterior y PyMuPDF. La comprobación de rutas usa Node.js. Para reproducir las dos variantes, con el directorio de herramientas en `tools/guia_json`, se puede usar PowerShell.

```powershell
python -m pip install -r tools/guia_json/requirements.txt
$salida = Join-Path $HOME 'Downloads/Arkham-JSON-prueba'
python tools/guia_json/generar.py --salida $salida
node tools/guia_json/verificar.mjs $salida
```

Para trabajar con la copia descargada, cambia `tools/guia_json` por la ruta de la carpeta `guia_json`. El generador permite indicar `--proyecto` si se ejecuta desde otra ubicación. Escribe archivos por nombre en la carpeta elegida, por lo que conviene separar las revisiones manuales de nuevas ejecuciones.

- Con `--solo-pdf` se omite la lectura del catálogo.
- Con `--pdf guias/archivo.pdf` se procesa una sola guía.
- Con `--explorar` se generan las líneas con sus fuentes y los pasajes candidatos en `exploracion/`. Una huella desconocida activa este modo automáticamente.
- Para adaptar otra guía similar, revisa los candidatos y crea una entrada en `perfiles.json` con `sha256`, `id`, `code`, `title` y `expected` (cantidad revisada de lecturas). Usa `force` para incorporar líneas con cambios de fuente, `continue` para unir columnas, `stop` para cortar antes de una regla, `tail` para conservar solo el último tramo de una línea, `labels` para etiquetas especiales y `exclude` para descartar un bloque. Las coordenadas se aplican únicamente a la edición identificada. Si cambian la tipografía, el orden o los encabezados, habrá que adaptar las reglas.
- `verificar.mjs` prueba las tres campañas juntas tras una ejecución completa. Utiliza el código local de navegación de `src/main.js`, comprueba la identidad de cada grupo, los IDs únicos y la existencia de cada ruta no vacía bajo `public/`. No reproduce ni sintetiza audio.

En la ejecución de referencia pasaron las 93 rutas de la extracción independiente y las 94 de la combinación, con 374 referencias a audio local existentes y 73 lecturas sin audio. Una segunda extracción sin catálogo reprodujo los tres JSON independientes byte por byte.

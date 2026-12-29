# La Era olvidada · Interludio III

**Piloto de narración con Eleven v4**  
Nueve lecturas independientes. La primera prueba recomendada es la entrada 9, «Fe recuperada», que permite valorar las dos voces con una sola solicitud. El resto de las lecturas solo requieren al narrador.

## Criterio de lectura para ElevenLabs

En todas las campañas, retira las comillas que enmarcan palabras o frases en `segments[].text` antes de generar la voz. Conserva las palabras, los apóstrofos internos de los nombres (como N’kai) y el resto de la puntuación. Así se evitan las pausas que introduce la voz al leer comillas. Mantén las comillas originales en `sourceText` y en el JSON de la aplicación.

## Reparto de «Fe recuperada»

**1. Narrador**

Durante el crepúsculo de vuestra segunda noche en la jungla, tú y tus compañeros estáis sentados frente a una tenue hoguera para manteneros calientes y tratar de seguir relajados pese a la tarea que os espera. Ichtaca se acerca a la hoguera y se sienta enfrente de vosotros. Tiene los ojos fijos en el suelo, y los hombros hundidos como por un molesto peso.

**2. Ichtaca**

Creo que debo pediros disculpas.

**3. Narrador**

Admite mientras mira el titilante fuego.

**4. Ichtaca**

Habéis demostrado ser tan sabios como formidables, y lo único que he hecho yo es daros órdenes y poneros en peligro cada dos por tres.

**5. Narrador**

Se produce una larga y tranquila pausa tras sus palabras.

*Pausa propuesta al terminar esta frase.*

**6. Ichtaca**

Puede que al final sí que haya esperanza para la humanidad.

**7. Narrador**

Dice entre dientes mientras su mirada se posa en las vuestras. ¿Lo dice por vosotros? ¿O también por ella?

Tras unos momentos, Ichtaca se pone en pie y añade:

**8. Ichtaca**

Confío en vosotros para la primera guardia. Estad atentos por si veis serpientes. Seguramente nos estén buscando.

**9. Narrador**

El campamento queda en silencio durante el resto de la noche, excepto por el reconfortante crepitar de la hoguera y el coro de insectos cuyo canto llena el aire nocturno.

## Archivos

- `guion_interludio_3.json` contiene las nueve entradas extraídas de la copia combinada de la campaña. Cada una conserva el identificador, la etiqueta y el texto de origen. Solo se locuta el contenido de los segmentos. Las rayas de diálogo se sustituyen por cambios de voz y se ajustan mayúsculas y puntuación. El narrador también interpreta al investigador.
- `voces.json` registra las cuatro voces facilitadas. Alejandro y Harlan quedan disponibles y no se envían en esta prueba.
- `config.json` selecciona `eleven_v4`, estabilidad 0,50 y similitud 0,75. La detección es automática al omitir `language_code`. La salida solicitada es MP3 a 44,1 kHz y 128 kb/s. Se conserva la grafía de Ichtaca. La única indicación añadida es `[pause]` después del quinto segmento de la última escena. Puedes desactivarla con `usePauseTag` en false.
- `plan.json` muestra las solicitudes sin credenciales. Las entradas 1 a 8 usan [Create speech](https://elevenlabs.io/docs/api-reference/text-to-speech/convert) con `voice_settings.similarity_boost`. La 9 usa [Create dialogue](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert) con `settings.similarity`. El diálogo completo se produce en una sola petición. Si cambia un turno, se regenera la escena completa. El modelo decide la duración de la pausa. Consulta la [guía de Eleven v4](https://elevenlabs.io/docs/es/overview/capabilities/text-to-speech/eleven-v4).
- `piloto.py` valida y prepara el plan directamente a partir del guion y la configuración. Los cambios manuales en `plan.json` se pierden al exportar. El piloto solo admite las nueve entradas y el reparto revisado del Interludio III.
- `test_piloto.py` comprueba el funcionamiento sin conexión con respuestas simuladas.

## Simulación local

Desde esta carpeta, con Python 3.11 o posterior. No hay que instalar dependencias ni tener clave para estos comandos.

```powershell
python piloto.py
python piloto.py --entrada 9
python piloto.py --exportar-plan
python test_piloto.py -v
```

El plan contiene 17 segmentos y 3307 caracteres de entrada, incluida la etiqueta de pausa. La escena 9 utiliza 1129 caracteres. Estos recuentos no calculan el coste ni verifican la cuota de la cuenta.

## Cuando se autorice la generación

La clave deberá estar disponible como `ELEVENLABS_API_KEY` en el entorno del proceso. Usa una clave con permisos para las operaciones de voz y diálogo y acceso a las voces elegidas. No la guardes en el repositorio ni en el guion. No hay clave incluida. Todavía no se ha verificado el acceso de la cuenta.

La ejecución de pago requiere a la vez `--generar`, `--autorizar-creditos` y una selección explícita mediante `--entrada 9` o `--todas`. Cada petición aceptada puede consumir créditos. El programa guarda los resultados en `salida/audios/cap1/campaign/era/`, separados de los originales. No modifica la aplicación. La integración con el catálogo se realizará después de revisar los MP3.

La presencia de un MP3 o un archivo `.pendiente.json` impide reenviar esa entrada. Si una petición falla, comprueba el historial de ElevenLabs antes de retirar la marca de pendiente. Puede que se haya procesado aunque no se haya recibido el audio. Para repetir deliberadamente una escena terminada, archiva antes su MP3 y su `.solicitud.json`.

## Las otras ocho lecturas

### 1. Interludio III: La atracción de la jungla

Vuelves a dirigirte hacia el sur una vez más, dejando atrás la seguridad de la civilización. No hay tiempo que perder. El camino hacia el Nexo está en terreno conocido, no demasiado lejos de la ruta de la expedición anterior. Usando el diario encuadernado en cuero como guía, sigues los pasos de la expedición. Pronto estás metido de lleno en la jungla, rodeado de peligros por todas partes, algunos naturales y otros extraños...

### 2. Sin combustible

Por desgracia, a una docena de kilómetros o así del límite norte de la selva, tu coche se quedó sin gasolina. Puesto que el tiempo apremia, decides ir andando el resto del camino en lugar de volver para repostar. Viajar a pie te retrasa varias horas, pero pronto llegas a la jungla una vez más.

### 3. Camino descubierto

Gracias a tu mapa, que tiene indicaciones de la expedición anterior, logras recorrer un camino por la jungla sin perderte y llegas a tu destino por tu cuenta.

### 4. Escasos de raciones

Atravesar la jungla para encontrar el camino hacia el Nexo ha llevado más de lo que esperabas, y la prisa no te ha permitido cazar o buscar comida. El hambre te nubla la mente y hace un doloroso agujero en tu estómago.

### 5. El veneno se extiende

El veneno sigue recorriendo tu cuerpo, causando estragos en tus órganos internos. Una terrible fiebre arde en tu interior y crece en intensidad con cada día que pasa. Vomitas casi todo lo que comes. Notas el cuerpo como si te hubieran dejado completamente sin energía.

### 6. Las ruinas del templo

Mientras avanzas fatigosamente por la exuberante jungla y pasas junto a unas familiares ruinas de un templo cubiertas de vegetación, tu aguda vista ve un diseño en el muro de piedra de la estructura. Al examinarlo más de cerca, descubres que las enredaderas y la tierra han ocultado unos elaborados jeroglíficos grabados.

### 7. Diseños en la piedra

Sacas tu cantimplora y echas agua sobre las paredes de piedra, quitando así la tierra y haciendo que las rígidas enredaderas sean más fáciles de retirar. Ahora puedes ver claramente el diseño de los símbolos, y aunque su significado sigue siendo un misterio, la repetición de seis símbolos en particular parece indicar una instrucción concreta...

### 8. Secretos en la piedra

Por más que lo intentas, no logras quitar la tierra y las enredaderas sólo con tus manos. No tienes más elección que olvidarte de este misterio.

[Catálogo de voces y sugerencias de reparto](CATALOGO_VOCES.md)

# Catálogo de voces de Arkham Horror LCG

Reparto en español peninsular para ElevenLabs. Los perfiles describen la interpretación buscada. Las edades son orientativas y los posibles papeles son sugerencias para el reparto de futuras campañas.

## Voces de la campaña La era olvidada

Las escenas enlazadas pueden incluir a varios personajes. Para las voces que aún no tienen una escena grabada, se indica el bloque previsto de actos y planes.

| Voz | Cómo suena | Papel y referencia | Otros papeles posibles |
| --- | --- | --- | --- |
| **Narrador** | Voz principal del relato. Mantiene la misma voz cuando habla el propio investigador. | [Fe recuperada](../../public/audios/cap1/campaign/era/interludio_3_9.mp3), al principio | Diarios del investigador, recuerdos en primera persona, crónicas de expedición. |
| **Ichtaca** | Seria, firme y contenida. Transmite decisión con pocas palabras. | Ichtaca, [introducción 5 del escenario 7](../../public/audios/cap1/campaign/era/cap7_intro_5.mp3) | Guía local, guardiana, capitana, cazadora. |
| **Alejandro Vela** | Tono de profesor. Explica sus ideas con precisión y convicción. | Alejandro, [Mente recuperada](../../public/audios/cap1/campaign/era/interludio_4_1.mp3), hacia el segundo 33 | Arqueólogo, conservador de museo, lingüista, jefe de expedición. |
| **Harlan Earnstone** | Adulto, formal y sobrio. Encaja en conversaciones institucionales. | Harlan, [Fin de la expedición 5](../../public/audios/cap1/campaign/era/interludio_2_5.mp3) | Decano, médico de familia, abogado, funcionario. |
| **Enfermera** | Profesional y cercana. Puede transmitir urgencia sin perder la calma. | Enfermera del Hospital Santa María, [escenario 6 sin resolución](../../public/audios/cap1/campaign/era/cap6_no_reso.mp3) | Médica de guardia, telefonista, maestra, recepcionista. |
| **Bruno — Autoridad serena** | 35–45 años. Grave, resonante y algo ronca. Da órdenes sin levantar la voz. | Guerrero eztli en el bloque 1 y agentes de policía en el 4 | Sargento, guardaespaldas, jefe de seguridad, guardián de un templo. |
| **Víctor — Cercano y socarrón** | 40–50 años. Timbre medio grave, cálido, con un punto áspero y humor seco. | Drew Walker, vigilante del museo, bloque 3 | Cantinero, taxista, comerciante, policía de barrio. |
| **Ramón — Áspero y desgastado** | 55–65 años. Ronco, con aire en la voz. Deja entrever cansancio y vulnerabilidad. | Hombre detenido, bloque 4 | Marinero veterano, testigo asustado, minero jubilado, superviviente de una expedición. |
| **Ernesto — Cortés y calculador** | 45–50 años. Registro medio grave, dicción nítida y ritmo pausado. Puede ocultar una amenaza bajo un trato impecable. | Henry Deveau, bloque 4, actos 2d y 3d | Banquero, diplomático, empresario, anfitrión de la alta sociedad, líder de una secta. |
| **Victoria — Elegante y sofisticada** | 35–45 años. Registro medio, aterciopelado, con dicción precisa y un toque de ironía. | María DeSilva, bloque 5, pistas 7 y 13 | Mecenas, coleccionista, aristócrata, empresaria. |
| **Valeria — Magnética y enigmática** | 28–35 años. Registro medio grave, suave y envolvente. Sugiere peligro con un ritmo pausado, sin forzar las eses. | Padma Amrita, bloque 7, pistas 6, 7, 11 y 12 | Sacerdotisa, ocultista, espía, líder de una secta. |

## Cómo elegir entre voces parecidas

- Para un director de museo, **Alejandro** si explica un hallazgo, **Harlan** si representa a la institución y **Ernesto** si intenta ocultar algo.
- Para un policía, **Bruno** si toma el mando y **Víctor** si se gana la confianza del investigador con una broma.
- Para una guía de expedición, **Ichtaca** si conduce al grupo ante un peligro y **Enfermera** si se ocupa de los heridos.
- Para una anfitriona misteriosa, **Victoria** si se divierte poniendo a prueba los modales del invitado y **Valeria** si intenta atraerlo a un ritual.

## Identificadores de ElevenLabs

Las claves corresponden a [voces.json](voces.json). Una voz puede tener varias claves si interpreta a distintos personajes.

| Voz | Claves de personaje | `voice_id` |
| --- | --- | --- |
| Narrador | `narrador` | `JcJRGEaCZ99eSUFpgiZ3` |
| Ichtaca | `ichtaca` | `A8NLNx95JuEW5chhNAvl` |
| Alejandro Vela | `alejandro` | `tuhFIkIjJCpcMn6Pqf8h` |
| Harlan Earnstone | `harlan` | `veArvYUC1vBgu3jxFwza` |
| Enfermera | `enfermera` | `TVIZ2eah0n5TCJpXkJHN` |
| Bruno | `guerrero_eztli`, `agentes` | `0xoAF4BsD4Tn6dnURDK5` |
| Víctor | `drew` | `AGiX0OI87LMgjLap9apP` |
| Ramón | `detenido` | `0o4orQE1hxq79pLqyrAa` |
| Ernesto | `henry` | `2pVzR8LWTFP2m2TGuwTK` |
| Victoria | `maria` | `5infwXhRSTwPaFCzOHli` |
| Valeria | `padma` | `87KyRnmHVIeSvZIJW7Zj` |

## Al ampliar el reparto

1. Comprobar si una voz existente encaja en el papel. Evitar que dos personajes reconocibles compartan voz en la misma escena.
2. Registrar la clave del personaje en `voces.json`. Si se reutiliza una voz, añadir la clave y el papel a su ficha. Reservar una fila nueva para cada identificador nuevo.
3. Enlazar una escena aprobada cuando esté disponible. Anotar los rasgos propios de la escena por separado. Por ejemplo, la embriaguez del detenido pertenece al personaje y no a todos los papeles de Ramón.

**Referencia antigua pendiente de identificar.** Horowitz figura como «Genérico Mujer» en las notas originales. Falta su `voice_id` para incorporarla al catálogo.

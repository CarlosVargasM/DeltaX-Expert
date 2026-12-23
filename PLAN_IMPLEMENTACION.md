# DeltaX-Expert — Plan de implementación

22 de diciembre de 2026. Aplicación independiente Windows para Teams, Zoom y Google Meet, con o sin Translator. Escucha, comprensión, investigación y generación de respuestas y documentos. Arquitectura candidata: C#/.NET, WASAPI, OpenAI Realtime, RAG, búsqueda web, GitHub Actions. Validar compatibilidad antes de adoptar. Android, web y clonación de voz excluidos.

Estado inicial: plan definido; evidencias completas de Translator pendientes de recuperar. No se declara ninguna prueba aprobada sin evidencia.

## Etapa 1. Preparación

| N.º | Tarea | Acción |
|---|---|---|
| 1 | Eliminar contenido heredado de MarketAccess | Ejecutado |
| 2 | Separar código histórico | Cubierto por paso 1: historial Git conservado |
| 3 | Recuperar matriz de pruebas Translator | Revisar |
| 4 | Identificar componentes aprobados | Revisar |
| 5 | Identificar dependencias y librerías | Implementación inicial; validación pendiente |
| 6 | Definir arquitectura independiente | Implementación inicial; validación pendiente |
| 7 | Configurar estructura repositorio | Implementación inicial; validación pendiente |
| 8 | Adaptar GitHub Actions | Implementación inicial; validación pendiente |

## Etapa 2. Audio y escucha

| N.º | Tarea | Acción |
|---|---|---|
| 9 | Captura audio Windows | Reutilizar |
| 10 | Captura micrófono | Reutilizar |
| 11 | Captura Teams | Revisar |
| 12 | Captura Zoom | Revisar |
| 13 | Captura Google Meet | Revisar |
| 14 | Cancelación eco | Reutilizar |
| 15 | Separación audio propio y participantes | Adaptar |
| 16 | Transcripción continua | Adaptar |
| 17 | Identificación interlocutores cuando sea posible | Implementar |
| 18 | Inicio pausa y fin escucha | Implementar |
| 19 | Excluir audio ajeno | Implementar |

## Etapa 3. Inteligencia artificial

| N.º | Tarea | Acción |
|---|---|---|
| 20 | Conexión OpenAI | Reutilizar |
| 21 | Gestión segura credenciales | Reutilizar |
| 22 | Comprensión continua | Implementar |
| 23 | Identificación preguntas | Implementar |
| 24 | Identificación temas | Implementar |
| 25 | Detección solicitudes información | Implementar |
| 26 | Respuestas automáticas sugeridas | Implementar |
| 27 | Respuestas bajo solicitud | Implementar |
| 28 | Evaluación pertinencia | Implementar |
| 29 | Identificar información insuficiente | Implementar |
| 30 | Respuestas español e inglés | Adaptar |

## Etapa 4. Contexto

| N.º | Tarea | Acción |
|---|---|---|
| 31 | Perfiles reuniones, presentaciones, negociación, comercial, exámenes y entrevistas | Implementación inicial; validación pendiente |
| 32 | Cargar contexto previo | Implementación inicial; validación pendiente |
| 33 | Importar PDF | Implementación inicial; validación pendiente |
| 34 | Importar Word | Implementación inicial; validación pendiente |
| 35 | Importar Excel | Implementación inicial; validación pendiente |
| 36 | Importar PowerPoint | Implementación inicial; validación pendiente |
| 37 | Importar texto y CSV | Implementación inicial; validación pendiente |
| 38 | Conectar Drive | Implementación inicial; validación pendiente |
| 39 | Conectar Gmail | Implementación inicial; validación pendiente |
| 40 | Conectar GitHub | Implementación inicial; validación pendiente |
| 41 | Indexar documentación | Implementación inicial; validación pendiente |
| 42 | Búsqueda semántica | Parcial; validación pendiente |
| 43 | Recuperar conversaciones anteriores | Implementación inicial; validación pendiente |
| 44 | Actualizar contexto durante reunión | Implementar |
| 45 | Identificar fuentes y referencias | Implementación inicial; validación pendiente |

## Etapa 5. Investigación

| N.º | Tarea | Acción |
|---|---|---|
| 46 | Búsqueda Internet | Implementación inicial; validación pendiente |
| 47 | Consultar fuentes oficiales | Implementación inicial; validación pendiente |
| 48 | Priorizar fuentes confiables | Implementación inicial; validación pendiente |
| 49 | Verificación cruzada | Parcial; validación pendiente |
| 50 | Identificar información desactualizada | Implementación inicial; validación pendiente |
| 51 | Contrastar contexto y fuentes externas | Parcial; validación pendiente |
| 52 | Respuestas con referencias | Parcial; validación pendiente |

## Etapa 6. Resultados

| N.º | Tarea | Acción |
|---|---|---|
| 53 | Cuadros | Implementación inicial; validación pendiente |
| 54 | Cuadros comparativos | Implementación inicial; validación pendiente |
| 55 | Gráficos | Implementación inicial; validación pendiente |
| 56 | Indicadores | Implementación inicial; validación pendiente |
| 57 | Cálculos | Implementación inicial; validación pendiente |
| 58 | Word | Implementación inicial; validación pendiente |
| 59 | Excel | Implementación inicial; validación pendiente |
| 60 | PowerPoint | Implementación inicial; validación pendiente |
| 61 | PDF | Implementación inicial; validación pendiente |
| 62 | Copiar y exportar | Parcial; validación pendiente |
| 63 | Compartir previa autorización | Parcial; validación pendiente |

## Etapa 7. Interfaz Windows

| N.º | Tarea | Acción |
|---|---|---|
| 64 | Identidad visual DeltaX | Reutilizar |
| 65 | Pantalla principal | Implementar |
| 66 | Ventana flotante | Implementar |
| 67 | Panel transcripción | Implementar |
| 68 | Panel respuestas | Implementar |
| 69 | Canal privado escrito | Implementar |
| 70 | Canal privado voz | Implementar |
| 71 | Panel cuadros y gráficos | Implementar |
| 72 | Panel fuentes | Implementar |
| 73 | Indicadores procesamiento | Adaptar |
| 74 | Configuración reuniones y contexto | Implementar |
| 75 | Protección exposición involuntaria al compartir pantalla | Implementar |

## Etapa 8. Gestión reuniones

| N.º | Tarea | Acción |
|---|---|---|
| 76 | Identificar acuerdos | Implementar |
| 77 | Identificar compromisos | Implementar |
| 78 | Identificar responsables y plazos | Implementar |
| 79 | Resumen ejecutivo | Implementar |
| 80 | Historial reuniones | Implementar |
| 81 | Recuperar antecedentes para futuras reuniones | Implementar |

## Etapa 9. Seguridad y rendimiento

| N.º | Tarea | Acción |
|---|---|---|
| 82 | Protección credenciales | Adaptar |
| 83 | Protección documentación confidencial | Implementar |
| 84 | Permisos y consentimiento captura | Implementar |
| 85 | Control consumo API | Adaptar |
| 86 | Medición latencia | Validar |
| 87 | Recuperación interrupciones | Adaptar |
| 88 | Control memoria y recursos | Validar |
| 89 | Prevenir respuestas sin respaldo | Validar |
| 90 | Eliminar procesamiento duplicado Translator | Validar |

## Etapa 10. Validación y entrega

| N.º | Tarea | Acción |
|---|---|---|
| 91 | Prueba Teams | Validar |
| 92 | Prueba Zoom | Validar |
| 93 | Prueba Meet | Validar |
| 94 | Prueba documentación previa | Validar |
| 95 | Prueba investigación tiempo real | Validar |
| 96 | Prueba cuadros y gráficos | Validar |
| 97 | Prueba documentos | Validar |
| 98 | Prueba independiente sin Translator | Validar |
| 99 | Prueba simultánea Translator | Validar |
| 100 | Compilación Windows | Ejecutar |
| 101 | Instalador | Ejecutar |
| 102 | Validación Windows real | Validar |
| 103 | Entrega funcional | Entregar |

## Reglas
- Ejecutar secuencialmente y en paralelo cuando sean independientes.
- No repetir desarrollos ni pruebas aprobadas para el mismo componente, versión y condiciones; recuperar evidencias y validar solo cambios o regresiones necesarias.
- Conservar avances e historial MarketAccess.
- Diagnosticar, corregir y validar errores; registrar bloqueos y continuar tareas independientes.
- Actualizar código, evidencias y estado en GitHub.
- No ampliar alcance sin autorización ni emitir informes intermedios innecesarios.
- No considerar simulaciones como validación real.
- No modificar Translator sin necesidad justificada.

Paso 1: contenido heredado eliminado de la rama main, conservando historial Git. Siguiente tarea: 3. Recuperar matriz de pruebas Translator.

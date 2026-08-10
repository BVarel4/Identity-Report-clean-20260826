# Documentación del proyecto

Esta carpeta contiene documentación complementaria para analistas, operadores MSSP y responsables técnicos que necesiten entender, operar o extender el uso del reporte de CrowdStrike Identity Protection.

El `README.md` principal del repositorio se mantiene enfocado en instalación, configuración y ejecución. Esta carpeta concentra el conocimiento extendido para que el repositorio sea más fácil de usar para distintos perfiles.

## Contenido

| Documento | Audiencia | Objetivo |
| --- | --- | --- |
| [Guía para clientes](guia-para-clientes.md) | **Cliente final** | Material didáctico entregable: explica en lenguaje no técnico qué es una ruta de ataque, por qué el administrador local duplicado es grave, y el resto de conceptos detrás de los hallazgos. Incluye glosario y enlaces de aprendizaje. |
| [Base de conocimiento para revisión L1](l1-knowledge-base.md) | Analista L1 | Guía operativa: cómo revisar el Excel, validar hallazgos, crear tickets y escalar. |
| [Referencias técnicas de identidad](identity-references.md) | Analista L1 y L2 | Base de aprendizaje sobre identidad, Active Directory, Kerberos, NTLM, LDAP, AD CS, MITRE, NIST y CrowdStrike. |
| [Operación en entorno MSSP](mssp-operations.md) | Operador MSSP | Buenas prácticas para ejecutar el proyecto con múltiples clientes, proteger artefactos y evitar mezcla de tenants. |
| [Dominios de atención](risk-domains.md) | Analista L1 y L2 | Explicación de los dominios usados por el reporte, cómo interpretarlos y cuándo escalar. |

## Uso recomendado

- Si solo necesitas ejecutar el proyecto, usa el `README.md` principal.
- Si vas a entregar el reporte a un cliente, envía `guia-para-clientes.md` junto con el Excel.
- Si eres analista L1, empieza por `l1-knowledge-base.md`.
- Si necesitas entender el contexto técnico de los riesgos, consulta `identity-references.md` y `risk-domains.md`.
- Si operas varios clientes, revisa `mssp-operations.md` antes de ejecutar el reporte.

## Qué documento usar según la pregunta

| La pregunta es | El documento es |
| --- | --- |
| ¿Por qué esto es un riesgo para mi organización? | `guia-para-clientes.md` |
| ¿Cómo reviso y clasifico este hallazgo? | `l1-knowledge-base.md` |
| ¿Qué técnica de ataque hay detrás y dónde está documentada? | `identity-references.md` |
| ¿A qué dominio pertenece y cuándo escalo? | `risk-domains.md` |
| ¿Cómo evito mezclar datos entre clientes? | `mssp-operations.md` |

# Guía para entender su reporte de riesgos de identidad

Esta guía acompaña al reporte de Identity Protection. Está escrita para responsables de TI, seguridad y dirección que necesitan entender **por qué** importa cada hallazgo, sin requerir conocimiento previo de Active Directory ni de seguridad de identidad.

No es un documento técnico de remediación. Es material de contexto para que la conversación sobre el reporte parta de una base común.

---

## Contenido

- [Cómo leer el reporte sin malinterpretarlo](#cómo-leer-el-reporte-sin-malinterpretarlo)
- [Rutas de ataque: el concepto más importante](#rutas-de-ataque-el-concepto-más-importante)
- [Administrador local duplicado: la misma llave en todas las puertas](#administrador-local-duplicado-la-misma-llave-en-todas-las-puertas)
- [Contraseñas: política débil y rotación insuficiente](#contraseñas-política-débil-y-rotación-insuficiente)
- [Cuentas obsoletas e inactivas](#cuentas-obsoletas-e-inactivas)
- [Privilegios usados en el lugar equivocado](#privilegios-usados-en-el-lugar-equivocado)
- [Cuentas compartidas](#cuentas-compartidas)
- [Los hallazgos de bajo volumen que sí son graves](#los-hallazgos-de-bajo-volumen-que-sí-son-graves)
- [Preguntas frecuentes](#preguntas-frecuentes)
- [Glosario](#glosario)
- [Para aprender más](#para-aprender-más)

---

## Cómo leer el reporte sin malinterpretarlo

Antes de entrar en conceptos, tres aclaraciones que evitan las confusiones más comunes.

**Un hallazgo no es un incidente.** El reporte describe *exposición*: condiciones que facilitarían un ataque. No afirma que alguien haya entrado ni que haya un atacante activo. Es la diferencia entre "esta puerta no tiene cerradura" y "alguien entró por esta puerta".

**La severidad no es lo mismo que la prioridad.** La severidad viene de la plataforma y describe la entidad afectada. La prioridad la calcula el análisis combinando volumen, criticidad, accionabilidad y correlación. Un hallazgo de severidad media sobre una cuenta con privilegios y varios riesgos acumulados puede ser más urgente que uno de severidad alta aislado.

**El volumen no es el impacto.** Un riesgo con 900 hallazgos puede ser una configuración de política que se corrige en un solo cambio. Un riesgo con 3 hallazgos puede ser una vía directa para tomar control del dominio. Por eso el reporte ordena por atención requerida y no solo por cantidad.

---

## Rutas de ataque: el concepto más importante

Es el concepto que más cuesta explicar y el que más cambia la conversación cuando se entiende.

### La idea

Una ruta de ataque **no es una vulnerabilidad**. Es una **cadena de permisos legítimos** que, encadenados, permiten llegar desde algo poco importante hasta algo crítico.

Cada eslabón, por separado, parece razonable y probablemente fue aprobado por alguien con buenas razones. El problema aparece cuando se miran juntos.

### Un ejemplo concreto

```
  Cuenta de un usuario          Equipo de soporte           Servidor de archivos
  sin privilegios         →     con admin local        →    con datos sensibles
  (phishing exitoso)            compartido                   (objetivo real)

  paso 1: el atacante           paso 2: reutiliza la        paso 3: usa esos
  obtiene una cuenta            credencial local que        privilegios para
  común de la empresa           es igual en 200 equipos     llegar al servidor
```

Ninguno de los tres pasos es, en sí mismo, una falla de seguridad grave:

- que un usuario tenga una cuenta es normal;
- que soporte tenga administrador local en los equipos es operativamente útil;
- que el servidor confíe en cuentas administrativas es su diseño.

La ruta completa, sin embargo, convierte **un correo de phishing** en **acceso a datos sensibles**.

### Por qué esto es una buena noticia

Aquí está el valor práctico: **no hay que arreglar los tres pasos**. Basta cortar un eslabón para que la ruta deje de existir.

Si las credenciales de administrador local dejan de ser iguales en todos los equipos, el paso 2 se rompe y la ruta se corta, aunque el paso 1 y el 3 sigan igual. Un solo cambio bien elegido puede eliminar decenas de rutas a la vez.

Por eso el reporte incluye una hoja dedicada a rutas de ataque y por eso conviene atenderlas antes que hallazgos aislados de mayor volumen: **una ruta describe una consecuencia, no una condición**.

### Cómo se ve en el reporte

En la hoja `Rutas de Ataque` cada fila es una relación entre dos entidades, con las etapas observadas y el resultado esperado si la ruta se explota. En el `Resumen Ejecutivo` aparecen contabilizadas como un indicador aparte.

**Para aprender más:**

- MITRE ATT&CK — Movimiento lateral: https://attack.mitre.org/tactics/TA0008/
- MITRE ATT&CK — Uso de material de autenticación alternativo: https://attack.mitre.org/techniques/T1550/
- CrowdStrike — Attack Path Analysis: https://www.crowdstrike.com/en-us/platform/exposure-management/attack-path-analysis/

---

## Administrador local duplicado: la misma llave en todas las puertas

Aparece en el reporte como **`Duplicated local administrator`**, en el dominio `Privilege Exposure`. Suele ser uno de los hallazgos de mayor volumen y de los más rentables de corregir.

### Qué es una cuenta de administrador local

Cada equipo con Windows tiene su propia cuenta de administrador, independiente del dominio. Sirve para instalar software, resolver problemas y administrar el equipo incluso si no hay conexión con el directorio. Es una cuenta necesaria.

### De dónde viene el problema

Casi siempre del proceso de despliegue. Los equipos se preparan a partir de una imagen base, y esa imagen trae una contraseña de administrador local ya configurada. Al clonarla, **los 200 equipos terminan con la misma contraseña de administrador**.

Es una decisión que en su momento simplifica la operación: soporte memoriza una sola credencial y puede atender cualquier equipo.

### Por qué es grave

Con la misma credencial en todos los equipos, **comprometer uno equivale a comprometer todos**.

Y hay un detalle que sorprende a la mayoría: el atacante **no necesita descubrir la contraseña**. Windows guarda una representación matemática de ella, y en muchos escenarios basta con reutilizar esa representación para autenticarse en otro equipo, sin conocer nunca el texto original. La técnica se conoce como *pass-the-hash*.

La consecuencia práctica es que una contraseña larga y compleja **no resuelve el problema si es la misma en todas partes**. La longitud no importa; la reutilización sí.

```
  ESCENARIO ACTUAL                        CON CREDENCIAL ÚNICA POR EQUIPO

  Equipo A  ──┐                           Equipo A  ──X   (credencial propia)
  Equipo B  ──┤ misma credencial          Equipo B  ──X   (credencial propia)
  Equipo C  ──┤ → 1 compromiso            Equipo C  ──X   (credencial propia)
  ...       ──┤   compromete todo         ...       ──X
  Equipo Z  ──┘                           Equipo Z  ──X   el compromiso
                                                          queda contenido
```

### Qué se hace al respecto

La solución estándar es que **cada equipo tenga su propia contraseña de administrador local, distinta y rotada automáticamente**. Microsoft provee esta capacidad sin costo adicional bajo el nombre **Windows LAPS**: genera una contraseña única por equipo, la rota sola y la guarda en el directorio, de modo que soporte la consulta cuando la necesita.

En paralelo conviene revisar **quién tiene administrador local y por qué**. Muchos privilegios locales se otorgaron para una instalación puntual y nunca se retiraron.

Este cambio es especialmente valioso porque, como se explicó arriba, suele cortar el eslabón intermedio de muchas rutas de ataque a la vez.

**Para aprender más:**

- Microsoft — Windows LAPS, credencial local única por equipo: https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview
- MITRE ATT&CK — Cuentas locales como vector: https://attack.mitre.org/techniques/T1078/003/
- MITRE ATT&CK — Pass the Hash: https://attack.mitre.org/techniques/T1550/002/
- Microsoft — Cuentas atractivas para robo de credenciales: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/attractive-accounts-for-credential-theft

---

## Contraseñas: política débil y rotación insuficiente

Aparecen como **`Weak password policy`**, **`Weak password`**, **`Duplicate password`** e **`Insufficient password rotation`**, en el dominio `Password Hygiene`. Normalmente concentran el mayor volumen del reporte.

### Por qué no es solo burocracia

El objetivo de una política de contraseñas no es cumplir una casilla de auditoría, es encarecer dos ataques concretos y muy comunes:

- **Adivinación masiva:** el atacante prueba unas pocas contraseñas frecuentes contra miles de cuentas. Le basta acertar en una.
- **Reutilización:** el atacante usa credenciales filtradas de otros servicios, apostando a que alguien repitió su contraseña corporativa.

Contra el primero ayuda la longitud. Contra el segundo, bloquear contraseñas ya conocidas en filtraciones.

### Una precisión importante sobre la rotación

La guía moderna de referencia, la del NIST estadounidense, **ya no recomienda forzar cambios periódicos de contraseña para usuarios finales**. La razón es que obligar a cambiar cada 60 o 90 días empuja a las personas a patrones predecibles del tipo `Empresa2026!` seguido de `Empresa2027!`, lo que reduce la seguridad real.

Lo que sí recomienda esa guía es priorizar **longitud sobre complejidad**, bloquear contraseñas presentes en filtraciones conocidas y forzar el cambio **cuando hay indicio de exposición**.

Entonces, ¿por qué el reporte marca rotación insuficiente? Porque la rotación sigue siendo relevante en dos casos donde el argumento anterior no aplica:

- **cuentas de servicio y privilegiadas**, cuyas credenciales suelen quedar años sin cambiar y a menudo aparecen embebidas en scripts o configuraciones;
- **cuentas con exposición sospechada**, donde la antigüedad de la credencial define el tamaño de la ventana de riesgo.

Distinguir estos dos casos del resto evita gastar esfuerzo en una rotación masiva que aporta poco, y concentrarlo donde sí importa.

**Para aprender más:**

- NIST SP 800-63B — Guía de identidad digital, sección de contraseñas: https://pages.nist.gov/800-63-3/sp800-63b.html
- Microsoft Entra — Bloqueo de contraseñas conocidas: https://learn.microsoft.com/en-us/entra/identity/authentication/concept-password-ban-bad
- MITRE ATT&CK — Password spraying: https://attack.mitre.org/techniques/T1110/003/
- MITRE ATT&CK — Credential stuffing: https://attack.mitre.org/techniques/T1110/004/

---

## Cuentas obsoletas e inactivas

Aparecen como **`Stale account`** e **`Inactive account`**, en el dominio `Account Lifecycle`.

### El razonamiento

Una cuenta que nadie usa parece inofensiva justamente por eso: nadie la usa. El problema es que **nadie la mira tampoco**.

Si un atacante toma control de la cuenta de una persona activa, hay probabilidades de que algo se note: la persona ve actividad rara, un acceso desde otro país, una sesión que no inició. Si toma control de la cuenta de alguien que salió de la empresa hace dos años, **no hay nadie del otro lado para notarlo**.

A eso se suma que las cuentas obsoletas suelen conservar los privilegios que tenían cuando estaban en uso, y que rara vez aparecen en revisiones de acceso porque no generan actividad.

### El caso que exige cuidado

No todas las cuentas sin actividad reciente deben deshabilitarse sin más. Las **cuentas de servicio** legítimas pueden mostrar poca actividad interactiva y aun así sostener un proceso crítico. Deshabilitar una sin verificar puede detener un sistema en producción.

Por eso la recomendación correcta es **validar propietario y necesidad antes de deshabilitar**, no borrar por antigüedad.

**Para aprender más:**

- Microsoft Entra — Gobierno de identidad: https://learn.microsoft.com/en-us/entra/id-governance/identity-governance-overview
- Microsoft Entra — Revisiones de acceso: https://learn.microsoft.com/en-us/entra/id-governance/access-reviews-overview
- Microsoft Entra — Flujos de ciclo de vida: https://learn.microsoft.com/en-us/entra/id-governance/what-are-lifecycle-workflows

---

## Privilegios usados en el lugar equivocado

Aparecen como **`Privileged user using unmanaged endpoint`**, **`Uses locally administrated machines`**, **`Privileged machine`** y **`Shared endpoint used by privileged user`**, en el dominio `Privilege Exposure`.

### La idea

Cuando alguien inicia sesión en un equipo, parte de su credencial queda disponible en la memoria de ese equipo mientras la sesión está activa. Es así por diseño: permite acceder a recursos de red sin volver a escribir la contraseña.

La consecuencia es directa: **la credencial queda expuesta al nivel de seguridad del equipo donde se usó**, no al nivel de importancia de la cuenta.

Si una cuenta con privilegios de administración del dominio se usa en un equipo compartido, sin gestionar o con administradores locales de más, esa credencial de alto valor queda al alcance de cualquiera que controle ese equipo. Se pierde toda la protección que justificaba tratarla como privilegiada.

La analogía: es como usar la llave maestra del edificio en una cerradura que alguien más puede desarmar.

### Qué se hace al respecto

El principio se llama habitualmente **separación de niveles de administración**: las cuentas privilegiadas se usan únicamente desde equipos gestionados y dedicados a esa función, nunca desde estaciones de uso general, y menos desde equipos compartidos o sin gestión.

**Para aprender más:**

- Microsoft — Modelo de acceso empresarial por niveles: https://learn.microsoft.com/en-us/security/privileged-access-workstations/privileged-access-access-model
- Microsoft — Modelos administrativos de mínimo privilegio: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/implementing-least-privilege-administrative-models
- MITRE ATT&CK — Escalamiento de privilegios: https://attack.mitre.org/tactics/TA0004/

---

## Cuentas compartidas

Aparecen como **`Shared user`** y **`Shared endpoint`**.

El riesgo aquí es distinto: no es que la cuenta sea débil, es que **se pierde la trazabilidad**.

Si diez personas usan la misma cuenta y ocurre una acción indebida, no hay forma técnica de saber quién la hizo. Eso tiene tres consecuencias concretas:

- **la investigación se detiene**: el registro dice qué pasó, pero no quién;
- **el control disuasivo desaparece**: nadie es identificable, así que nadie es responsable;
- **la cuenta no se puede retirar limpiamente**: cuando alguien sale de la empresa, cambiar la contraseña afecta a los otros nueve, así que normalmente no se cambia.

Ese último punto es el más importante: **las cuentas compartidas casi nunca se rotan cuando alguien sale**, lo que significa que ex-colaboradores conservan acceso.

---

## Los hallazgos de bajo volumen que sí son graves

Es habitual asumir que un hallazgo con 3 casos importa menos que uno con 900. En identidad, con frecuencia es al revés.

Estos aparecen con muy pocos casos y merecen atención desproporcionada a su cantidad:

| Hallazgo en el reporte | Por qué importa aunque haya pocos |
| --- | --- |
| `Certificate template allows authentication as any domain user` | Una plantilla de certificados mal configurada permite a un usuario común solicitar un certificado que lo identifique como cualquier otro usuario del dominio, incluido un administrador. Es una vía directa de escalamiento, difícil de detectar porque usa un mecanismo legítimo. |
| `Certificate request agent can authenticate as any domain user without restrictions` | Variante de lo anterior sin restricciones aplicadas, lo que amplía quién puede aprovecharla. |
| `KRBTGT aged password` | La cuenta `krbtgt` firma los tickets de autenticación de todo el dominio. Si su credencial fue expuesta en algún momento y no se rotó, un atacante puede emitir tickets válidos para cualquier identidad, de forma persistente. |
| `Has SPNs` en cuentas privilegiadas | Permite a cualquier usuario autenticado solicitar un ticket asociado a esa cuenta e intentar descifrar su contraseña sin dejar rastro en el equipo objetivo. |
| `LDAP signing disabled` | Sin firma, el tráfico del directorio puede ser interceptado y manipulado, habilitando ataques de retransmisión de autenticación. |

El patrón común: son **fallas estructurales**, no acumulación de casos. Corrigen una configuración y el riesgo desaparece; se ignoran y ofrecen una vía directa al control del dominio.

**Para aprender más:**

- Microsoft — Servicios de certificados de Active Directory: https://learn.microsoft.com/en-us/windows-server/identity/ad-cs/active-directory-certificate-services-overview
- SpecterOps — Certified Pre-Owned, investigación de referencia sobre AD CS: https://specterops.io/blog/2021/06/17/certified-pre-owned/
- MITRE ATT&CK — Robo o falsificación de tickets Kerberos: https://attack.mitre.org/techniques/T1558/
- MITRE ATT&CK — Kerberoasting: https://attack.mitre.org/techniques/T1558/003/

---

## Preguntas frecuentes

**¿Esto significa que nos comprometieron?**

No. El reporte describe exposición, no compromiso. Identifica condiciones que facilitarían un ataque. Los hallazgos de la categoría de actividad adversaria, como fuerza bruta o reconocimiento, sí describen comportamiento observado y requieren revisión inmediata, pero tampoco confirman por sí solos un compromiso exitoso.

**¿Por qué hay tantos hallazgos?**

Porque se cuenta cada entidad afectada, no cada problema distinto. Una sola política de contraseñas mal configurada genera un hallazgo por cada cuenta bajo esa política. El reporte incluye por eso el número de tipos de riesgo distintos: es la cifra que refleja cuántos problemas diferentes hay que resolver.

**Si la severidad máxima es media, ¿podemos esperar?**

La severidad describe la entidad, no la ruta. Varios hallazgos de severidad media encadenados producen un resultado grave, y es precisamente eso lo que mide una ruta de ataque. La ausencia de hallazgos críticos es una buena señal, no una autorización para posponer.

**Ya tenemos MFA y antivirus avanzado. ¿Por qué importa esto?**

Porque estos hallazgos describen **uso de credenciales legítimas**, que es justo lo que esos controles no bloquean. El MFA protege el momento de inicio de sesión; no impide que una credencial de administrador local reutilizada sirva para autenticarse máquina a máquina. Un atacante que usa accesos válidos no ejecuta nada que un antivirus reconozca como malicioso.

**¿Por dónde empezamos?**

Por lo que el reporte marca como prioritario y de acción directa: son los hallazgos de alta prioridad que pueden corregirse sin investigación previa. En volumen suelen ser la mayoría, y avanzar en ellos reduce exposición rápido mientras se analizan los casos que requieren validación.

**¿Cada cuánto conviene repetir el análisis?**

El entorno cambia: se crean cuentas, se despliegan equipos, se otorgan privilegios. Un reporte es una fotografía. Repetirlo periódicamente permite ver si la exposición baja y si las correcciones se sostienen.

---

## Glosario

**Active Directory (AD).** El directorio corporativo de Microsoft: guarda las cuentas de usuario, equipos y grupos, y decide quién puede acceder a qué.

**Administrador local.** Cuenta con control total sobre un equipo específico, independiente de las cuentas del directorio.

**Cuenta de servicio.** Cuenta usada por un sistema o aplicación, no por una persona. Suele tener privilegios amplios y contraseñas que casi nunca cambian.

**Entidad.** Cualquier objeto del directorio: una persona, un equipo o una cuenta de servicio. El reporte cuenta hallazgos por entidad.

**Escalamiento de privilegios.** Pasar de un acceso limitado a uno con mayor control.

**Hash de contraseña.** Representación matemática de una contraseña. No es reversible, pero en ciertos escenarios puede reutilizarse para autenticarse sin conocer la contraseña original.

**Kerberos.** Protocolo de autenticación principal en dominios Windows. Emite tickets que prueban la identidad de quien los presenta.

**LAPS.** Mecanismo de Microsoft que asigna a cada equipo una contraseña de administrador local distinta y la rota automáticamente.

**LDAP.** Protocolo de consulta al directorio.

**Movimiento lateral.** Desplazarse de un equipo o cuenta a otro dentro de la red, una vez dentro.

**Pass-the-hash.** Técnica que reutiliza el hash de una contraseña para autenticarse, sin necesidad de conocerla.

**Ruta de ataque.** Cadena de permisos legítimos que permite llegar desde un acceso poco relevante hasta un objetivo crítico.

**SPN.** Identificador que asocia un servicio a una cuenta. Las cuentas con SPN pueden ser objetivo de ataques de descifrado offline.

---

## Para aprender más

Material ordenado por profundidad. Los primeros no requieren conocimiento previo.

### Para empezar

- CIS Controls, controles de seguridad priorizados y en lenguaje accesible: https://www.cisecurity.org/controls/cis-controls-list
- MITRE ATT&CK, catálogo de técnicas reales de atacantes: https://attack.mitre.org/
- NIST SP 800-63B, guía moderna de contraseñas e identidad digital: https://pages.nist.gov/800-63-3/sp800-63b.html

### Para profundizar en identidad Windows

- Microsoft — Autenticación en Windows: https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/windows-authentication-overview
- Microsoft — Kerberos: https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview
- Microsoft — NTLM y por qué su presencia amplía la superficie de ataque: https://learn.microsoft.com/en-us/windows-server/security/kerberos/ntlm-overview
- Microsoft — Modelo de acceso empresarial por niveles: https://learn.microsoft.com/en-us/security/privileged-access-workstations/privileged-access-access-model

### Sobre la plataforma que genera el reporte

- CrowdStrike Falcon Identity Protection: https://www.crowdstrike.com/en-us/platform/next-gen-identity-security/identity-protection/
- CrowdStrike — Detección y respuesta de amenazas de identidad: https://www.crowdstrike.com/en-us/platform/next-gen-identity-security/itdr/
- CrowdStrike — Análisis de rutas de ataque: https://www.crowdstrike.com/en-us/platform/exposure-management/attack-path-analysis/

---

Para el detalle técnico de cada tipo de riesgo, los criterios de interpretación por dominio y las referencias orientadas a analistas, consulte los documentos técnicos que acompañan a este reporte.

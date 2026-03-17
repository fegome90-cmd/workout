# 🏋️ Training Vault

Bienvenido a tu centro de entrenamiento personal.

---

## 🚀 Quick Access

### Hoy
[[{{date:YYYY-MM-DD}}|📅 Ver sesión de hoy]]

### Acciones Rápidas
- [📝 Nueva Sesión](obsidian://new-file?path=rutinas/sessions/{{date:YYYY-MM-DD}})&template=rutinas/plantillas/Session%20Template.md)
- [📊 Nuevo Ciclo](obsidian://new-file?path=rutinas/ciclos/)
- [🔍 Buscar Ejercicio](obsidian://search)

---

## 📁 Navegación

### Por Tipo
- [[rutinas/sessions/|💪 Sessions]] - Registro de entrenamientos
- [[rutinas/ciclos/|📅 Ciclos]] - Mesociclos planificados
- [[rutinas/plantillas/|📋 Plantillas]] - Templates para sesiones

### Por Fecha
```dataview
TABLE date as "Fecha", type as "Tipo", goal as "Objetivo"
FROM "rutinas/sessions"
WHERE date = date(today)
SORT date DESC
```

### Por Ciclo Activo
```dataview
LIST
FROM "rutinas/ciclos"
WHERE status = "active"
```

---

## 📊 Estadísticas

### Esta Semana
- **Sesiones completadas**: 
- **Volumen total**: 
- **Ejercicio más frecuente**: 

### Este Mes
- **Días de entrenamiento**: 
- **Peso promedio**: 
- **Mejora en**: 

---

## 🎯 Objetivos Actuales

### Ciclo Actual: 
- Progreso: / semanas
- Estado: 🟢 Activo

### Próximas Sesiones
```dataview
TABLE date as "Fecha", day as "Día", goal as "Tipo"
FROM "rutinas/sessions"
WHERE status = "planned"
SORT date ASC
LIMIT 3
```

---

## 🏷️ Tags Principales

#session #cycle #practice #strength #endurance #recovery

---

## 🔗 Recursos

- [📖 Guía del Generador](docs/GENERATOR_GUIDE.md)
- [📋 MIGRATIONS](docs/MIGRATIONS.md)
- [⚙️ AGENTS](AGENTS.md)

---

*Última actualización: {{date:YYYY-MM-DD HH:mm}}*

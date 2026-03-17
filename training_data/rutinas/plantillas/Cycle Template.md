---
cycle_name: {{title}}
start_date: {{date:YYYY-MM-DD}}
duration_weeks: 
goal: 
status: active
---

# {{title}}

## Información del Ciclo
- **Nombre**: {{title}}
- **Fecha inicio**: {{date:YYYY-MM-DD}}
- **Duración**: {{duration}} semanas
- **Objetivo**: {{goal}}
- **Progresión**: Linear / Ondulada / Wave
- **Estado**: 🟢 Activo

---

## 📅 Semanas

```dataview
TABLE week as "Semana", focus as "Enfoque", intensity_target as "Intensidad"
FROM "rutinas/ciclos/{{title}}"
SORT week_number ASC
```

---

## 🎯 Objetivos del Ciclo

### Primarios
- [ ] Objetivo 1
- [ ] Objetivo 2
- [ ] Objetivo 3

### Métricas a Trackear
- Volumen semanal total
- Carga promedio en ejercicios clave
- RPE promedio
- Adherencia al programa

---

## 📈 Progresión Planeada

| Semana | Enfoque | Intensidad | Volumen | Notas |
|--------|---------|------------|---------|-------|
| 1 | Técnica | 7/10 | Alto | Fundación |
| 2 | Fuerza | 8/10 | Medio | Build |
| 3 | Fuerza | 9/10 | Medio | Intensificación |
| 4 | Pico/Deload | 6/10 | Bajo | Recuperación |

---

## 🏋️ Ejercicios Clave

### Block A (Circuito Principal)
- Swing
- Clean
- Press
- Squat

### Variaciones por Semana
- Semana 1: Énfasis técnico
- Semana 2: Aumento de carga
- Semana 3: Máxima intensidad
- Semana 4: Variación/Deload

---

## 📊 Review Semanal

### Semana 1
**Fecha**: 
**Volumen total**: 
**Peso promedio**: 
**Observaciones**:
- 

### Semana 2
**Fecha**: 
**Volumen total**: 
**Peso promedio**: 
**Observaciones**:
- 

### Semana 3
**Fecha**: 
**Volumen total**: 
**Peso promedio**: 
**Observaciones**:
- 

### Semana 4
**Fecha**: 
**Volumen total**: 
**Peso promedio**: 
**Observaciones**:
- 

---

## 📝 Notas del Ciclo

<!-- Espacio para reflexiones, aprendizajes, ajustes para próximos ciclos -->


---

## Próximo Ciclo
**Ideas**:
- 
- 

---

#cycle #{{goal}} #active

---

*Creado: {{date:YYYY-MM-DD HH:mm}}*

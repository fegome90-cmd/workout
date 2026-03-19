# Macro-to-Micro Periodization Framework for Kettlebell Training

## Executive Summary

This framework defines how high-level training goals ("improve leg push strength") decompose into daily session decisions (anterior vs posterior emphasis, TUT vs strength, joint range focus). It enables an LLM to guide training with a complete plan while allowing daily autoregulation.

---

## 1. The Periodization Hierarchy

```
MACROCYCLE (6-12 months)
├── High-level objectives: "Build posterior chain endurance", "Increase overhead stability"
├── Competition/peak targets
└── Injury prevention focus areas
    │
    ▼
MESOCYCLE (3-6 weeks)
├── Specific adaptations: "Hypertrophy block", "Strength block", "Power block"
├── Volume/intensity distribution
└── Primary movement patterns
    │
    ▼
MICROCYCLE (1 week)
├── Session distribution across days
├── Recovery windows
└── Movement pattern rotation
    │
    ▼
SESSION (single workout)
├── Exercise selection
├── Load/intensity (RPE-based)
├── Volume (sets × reps)
└── Rest periods
```

---

## 2. Goal Decomposition Matrix

### 2.1 Macro Goal Categories

| Goal Type | Description | Primary Adaptation | Kettlebell Expression |
|-----------|-------------|-------------------|----------------------|
| **Leg Push Strength** | Squat pattern, quad dominance | Absolute strength | Goblet squat, Front squat, Double KB squat |
| **Leg Pull Strength** | Hip hinge, posterior chain | Absolute strength | KB deadlift, Swing, Snatch |
| **Overhead Stability** | Pressing overhead, scapular control | Strength-endurance | Press, Push press, Jerk |
| **Posterior Chain Endurance** | Back/glutes/hamstrings capacity | Muscular endurance | Swing volume, Snatch, Clean |
| **Anterior Chain Power** | Explosive knee extension | Rate of force development | Jump squat, Clean |
| **Rotational Power** | Core rotation, anti-rotation | Power | Windmill, Turkish get-up |
| **Grip Endurance** | Forearm/hand stamina | Endurance | Farmer's carry, High-rep swings |

### 2.2 Decomposition Axes

Every macro goal decomposes along **4 decision axes**:

```
AXIS 1: Chain Emphasis
├── Anterior (front body: quads, chest, anterior delts, abs)
├── Posterior (back body: glutes, hams, lats, rear delts, erectors)
└── Integrated (full body, balanced)

AXIS 2: Contraction Quality
├── Absolute Strength (high force, low velocity, 1-5 reps, RPE 8-10)
├── Strength-Speed (moderate force, moderate velocity, 3-6 reps)
├── Speed-Strength (moderate force, high velocity, 2-4 reps explosive)
├── Hypertrophy (moderate load, moderate reps, 6-12, RPE 7-9)
└── Endurance (low-moderate load, high reps, 15+, RPE 6-8)

AXIS 3: Joint Range Focus
├── Shortened (contracted position emphasis)
├── Mid-range (full ROM standard)
├── Lengthened (stretched position emphasis)
└── End-range (mobility/stability at limits)

AXIS 4: Time Under Tension
├── Explosive (accelerate, <1s concentric)
├── Standard (controlled, 1-2s concentric)
├── Tempo (slow eccentric, 3-4s)
└── Isometric (pauses, holds)
```

### 2.3 Goal → Axis Mapping

| Macro Goal | Chain | Contraction | Joint Range | TUT |
|------------|-------|-------------|-------------|-----|
| **Leg Push Strength** | Anterior | Absolute Strength | Mid-range | Standard/Explosive |
| **Leg Pull Strength** | Posterior | Absolute Strength | Mid-range | Explosive |
| **Overhead Stability** | Integrated | Strength-Endurance | End-range | Tempo/Isometric |
| **Posterior Chain Endurance** | Posterior | Endurance | Full ROM | Standard |
| **Anterior Chain Power** | Anterior | Speed-Strength | Mid-range | Explosive |
| **Rotational Power** | Integrated | Speed-Strength | End-range | Standard |
| **Grip Endurance** | Integrated | Endurance | Mid-range | Standard |

---

## 3. Session Design Protocol

### 3.1 The Four-Block Session Structure

```
BLOCK 1: PREPARATION (5-10 min)
├── Mobility for session focus
├── Activation drills
└── Movement prep

BLOCK 2: PRIMARY (10-20 min)
├── Main compound lift
├── Highest neural demand
├── RPE 7-9
└── 3-5 sets

BLOCK 3: SECONDARY (10-15 min)
├── Complementary movement
├── Moderate neural demand
├── RPE 6-8
└── 2-4 sets

BLOCK 4: ACCESSORY (5-10 min)
├── Weak point or mobility
├── Lower neural demand
├── RPE 5-7
└── 2-3 sets
```

### 3.2 Exercise Selection by Chain + Goal

#### ANTERIOR EMPHASIS
| Goal | Primary | Secondary | Accessory |
|------|---------|-----------|-----------|
| Absolute Strength | Double KB Front Squat | Goblet Squat | Bulgarian Split Squat |
| Strength-Speed | KB Clean | Goblet Squat Jump | Step-ups |
| Hypertrophy | Goblet Squat | Lunges | Leg Extension (single KB) |
| Endurance | Goblet Squat (high rep) | Step-ups | Walking Lunges |

#### POSTERIOR EMPHASIS
| Goal | Primary | Secondary | Accessory |
|------|---------|-----------|-----------|
| Absolute Strength | KB Deadlift | Single-Leg RDL | Hip Thrust |
| Strength-Speed | KB Swing | Snatch (partial) | Kettlebell Halo |
| Hypertrophy | RDL | Swing (controlled) | Glute Bridge |
| Endurance | KB Swing (volume) | Snatch | Farmer's Carry |

#### OVERHEAD/INTEGRATED
| Goal | Primary | Secondary | Accessory |
|------|---------|-----------|-----------|
| Absolute Strength | Double KB Press | Single KB Press | Bottoms-Up Press |
| Strength-Speed | Push Press | Jerk | Snatch Balance |
| Stability | Turkish Get-Up | Windmill | Arm Bar |
| Endurance | Press (high rep) | Push Press | Overhead Carry |

---

## 4. Autoregulation System

### 4.1 RPE-Based Load Selection

From Eric Helms' research (Stronger By Science):

| RPE | Meaning | Application |
|-----|---------|-------------|
| 10 | Could not do more reps | Max effort (test days only) |
| 9 | Could do 1 more rep | Heavy work, primary lifts |
| 8 | Could do 2 more reps | Working sets, strength |
| 7 | Could do 3 more reps | Volume work, hypertrophy |
| 6 | Could do 4+ more reps | Warm-up, technique |

### 4.2 Daily Readiness Adjustment

```yaml
# Daily readiness check
readiness_check:
  sleep_quality: [1-5]
  energy_level: [1-5]
  muscle_soreness: [1-5]
  motivation: [1-5]
  
readiness_score: (sleep + energy + (6-soreness) + motivation) / 4

adjustments:
  if readiness >= 4:
    - Follow planned RPE
    - Optional: Add 1 set to primary
  if readiness 3-3.9:
    - Reduce planned RPE by 1
    - Remove 1 accessory set
  if readiness < 3:
    - Reduce planned RPE by 2
    - Convert to mobility/light technique
    - Or take rest day
```

### 4.3 Within-Session Autoregulation

```
RPE STOP METHOD:
- Perform sets until RPE reaches target + 1
- Example: Target RPE 7, stop when set reaches RPE 8
- Naturally autoregulates volume based on fatigue

LOAD ADJUSTMENT:
- If first set exceeds target RPE: reduce weight 5-10%
- If first set below target RPE: increase weight 5-10%
- Recalibrate each session
```

---

## 5. The LLM Planning System

### 5.1 Plan Structure

```yaml
macrocycle:
  id: "mc_2024_q1"
  duration_weeks: 12
  primary_goals:
    - "Improve leg push strength"
    - "Build overhead stability"
  secondary_goals:
    - "Increase grip endurance"
  constraints:
    max_sessions_per_week: 4
    session_duration_minutes: 45
    
mesocycles:
  - week_range: [1, 4]
    focus: "Accumulation"
    primary_adaptation: "Hypertrophy"
    volume: "high"
    intensity: "moderate"
    
  - week_range: [5, 8]
    focus: "Intensification"
    primary_adaptation: "Strength"
    volume: "moderate"
    intensity: "high"
    
  - week_range: [9, 12]
    focus: "Peaking"
    primary_adaptation: "Power"
    volume: "low"
    intensity: "very_high"
```

### 5.2 Weekly Microcycle Template

```yaml
# Example: 4-day split for leg push + overhead goals
microcycle:
  days:
    monday:
      chain: "anterior"
      primary_goal: "leg_push_strength"
      contraction: "absolute_strength"
      rpe_target: 8
      
    tuesday:
      chain: "integrated"
      primary_goal: "overhead_stability"
      contraction: "strength_endurance"
      rpe_target: 7
      
    thursday:
      chain: "posterior"
      primary_goal: "posterior_chain_endurance"
      contraction: "endurance"
      rpe_target: 7
      
    friday:
      chain: "anterior"
      primary_goal: "leg_push_power"
      contraction: "speed_strength"
      rpe_target: 8
      
  recovery_days: [wednesday, saturday, sunday]
```

### 5.3 Session Generation Prompt Template

```markdown
Given:
- Macro goal: {{macro_goal}}
- Today's chain emphasis: {{chain}}
- Contraction quality: {{contraction}}
- Target RPE: {{rpe}}
- Available time: {{duration}} minutes
- Equipment: {{equipment}}
- User's readiness today: {{readiness_score}}

Generate a session with:
1. 2-3 mobility exercises for the chain focus (5 min)
2. Primary compound lift matching goal + chain + contraction (15 min)
3. Secondary lift complementary to primary (10 min)
4. 1-2 accessories for weak points or goals (10 min)

Output format:
- Exercise name
- Sets × Reps (with RPE guidance)
- Rest periods
- Key technique cues
- Regression/progression options
```

### 5.4 Daily Customization Points

The LLM can customize within the macro plan:

| Element | Fixed by Plan | Customizable Daily |
|---------|---------------|-------------------|
| Movement pattern | ✓ | - |
| Chain emphasis | ✓ | - |
| Exercise selection | - | ✓ (within pattern) |
| Load | - | ✓ (via RPE) |
| Sets | Target | ✓ (via RPE stop) |
| Reps | Range | ✓ (within RPE) |
| Rest periods | Guidance | ✓ |
| Accessory choice | - | ✓ |

---

## 6. Three Complete Examples

### Example 1: "Improve Leg Push Strength"

```yaml
# MACROCYCLE
goal: "Improve leg push strength"
duration: 12 weeks
equipment: double kettlebells

# MESOCYCLE 1 (Weeks 1-4): Hypertrophy Base
week_1:
  monday: # Anterior, Hypertrophy
    primary:
      exercise: "Double KB Front Squat"
      sets: 4
      reps: "8-10"
      rpe: 7
    secondary:
      exercise: "Goblet Squat"
      sets: 3
      reps: "10-12"
      rpe: 7
    accessory:
      exercise: "Bulgarian Split Squat"
      sets: 2
      reps: "10 each"
      rpe: 6
      
  thursday: # Anterior, Strength-Speed
    primary:
      exercise: "KB Goblet Squat Jump"
      sets: 5
      reps: "3"
      rpe: 7
    secondary:
      exercise: "Double KB Front Squat"
      sets: 3
      reps: "5"
      rpe: 6

# MESOCYCLE 2 (Weeks 5-8): Strength Focus
week_5:
  monday: # Anterior, Absolute Strength
    primary:
      exercise: "Double KB Front Squat"
      sets: 5
      reps: "3-5"
      rpe: 8-9
    secondary:
      exercise: "Single KB Pistol Squat (assisted)"
      sets: 3
      reps: "5 each"
      rpe: 7
      
  thursday: # Anterior, Strength-Speed
    primary:
      exercise: "KB Clean + Front Squat"
      sets: 4
      reps: "2 each"
      rpe: 8
    secondary:
      exercise: "Goblet Squat"
      sets: 3
      reps: "6"
      rpe: 7

# MESOCYCLE 3 (Weeks 9-12): Peaking
week_9:
  monday: # Anterior, Max Strength
    primary:
      exercise: "Double KB Front Squat"
      sets: 5
      reps: "1-3"
      rpe: 9
    secondary:
      exercise: "Double KB Front Squat (tempo)"
      sets: 2
      reps: "3"
      rpe: 7
```

### Example 2: "Increase Overhead Stability"

```yaml
# MACROCYCLE
goal: "Increase overhead stability"
duration: 8 weeks
equipment: single + double kettlebells

# MESOCYCLE 1 (Weeks 1-4): Stability Base
week_1:
  tuesday: # Integrated, Stability
    primary:
      exercise: "Turkish Get-Up"
      sets: 3
      reps: "1 each side"
      rpe: 7
      tut: "slow, controlled"
    secondary:
      exercise: "Single KB Press"
      sets: 3
      reps: "8 each"
      rpe: 7
    accessory:
      exercise: "Arm Bar"
      sets: 2
      reps: "30s hold each"
      rpe: 6
      
  friday: # Integrated, Strength-Endurance
    primary:
      exercise: "Double KB Press"
      sets: 4
      reps: "6-8"
      rpe: 8
    secondary:
      exercise: "Windmill"
      sets: 2
      reps: "5 each"
      rpe: 6
    accessory:
      exercise: "Overhead Carry"
      sets: 2
      reps: "30m each arm"
      rpe: 6

# MESOCYCLE 2 (Weeks 5-8): Strength Integration
week_5:
  tuesday:
    primary:
      exercise: "Single KB Press"
      sets: 5
      reps: "5 each"
      rpe: 8-9
    secondary:
      exercise: "Bottoms-Up Press"
      sets: 3
      reps: "5 each"
      rpe: 7
      
  friday:
    primary:
      exercise: "Push Press"
      sets: 4
      reps: "3 each"
      rpe: 8
    secondary:
      exercise: "Turkish Get-Up"
      sets: 2
      reps: "1 each"
      rpe: 7
    accessory:
      exercise: "Overhead Squat (single KB)"
      sets: 2
      reps: "5 each"
      rpe: 6
```

### Example 3: "Build Posterior Chain Endurance"

```yaml
# MACROCYCLE
goal: "Build posterior chain endurance"
duration: 8 weeks
equipment: kettlebells

# MESOCYCLE 1 (Weeks 1-3): Volume Accumulation
week_1:
  monday: # Posterior, Endurance
    primary:
      exercise: "Two-Hand KB Swing"
      sets: 10
      reps: "10"
      rpe: 6
      rest: "60s"
    secondary:
      exercise: "KB Deadlift"
      sets: 3
      reps: "12"
      rpe: 7
    accessory:
      exercise: "Farmer's Carry"
      sets: 3
      reps: "40m"
      rpe: 7
      
  thursday: # Posterior, Mixed
    primary:
      exercise: "KB Snatch"
      sets: 5
      reps: "5 each"
      rpe: 7
    secondary:
      exercise: "Single-Leg RDL"
      sets: 3
      reps: "8 each"
      rpe: 7
    accessory:
      exercise: "Kettlebell Halo"
      sets: 2
      reps: "10 each direction"
      rpe: 6

# MESOCYCLE 2 (Weeks 4-6): Density Increase
week_4:
  monday:
    primary:
      exercise: "Two-Hand KB Swing"
      sets: 15
      reps: "10"
      rpe: 7
      rest: "45s"
    secondary:
      exercise: "KB Clean"
      sets: 4
      reps: "6 each"
      rpe: 7
      
  thursday:
    primary:
      exercise: "KB Snatch"
      sets: 8
      reps: "5 each"
      rpe: 7
    secondary:
      exercise: "Swing (one-hand)"
      sets: 3
      reps: "12 each"
      rpe: 7

# MESOCYCLE 3 (Weeks 7-8): Capacity Test
week_7:
  monday:
    primary:
      exercise: "KB Snatch Test"
      sets: 1
      reps: "max in 5 min"
      rpe: 10
    secondary:
      exercise: "Two-Hand Swing"
      sets: 3
      reps: "15"
      rpe: 6
```

---

## 7. Implementation for the Kettlebell App

### 7.1 Data Model

```typescript
interface MacroGoal {
  id: string;
  name: string; // "leg_push_strength"
  category: 'strength' | 'endurance' | 'power' | 'stability';
  chain: 'anterior' | 'posterior' | 'integrated';
  primaryContraction: ContractionType;
}

interface MicroSession {
  date: string;
  macroGoalId: string;
  chainEmphasis: ChainType;
  contractionFocus: ContractionType;
  rpeTarget: number;
  blocks: SessionBlock[];
  readinessScore?: number;
  actualRpe?: number;
}

interface SessionBlock {
  type: 'preparation' | 'primary' | 'secondary' | 'accessory';
  exercises: Exercise[];
}

interface Exercise {
  name: string;
  sets: number;
  repsRange: [number, number];
  rpeTarget: number;
  restSeconds: number;
  cues: string[];
  regression?: string;
  progression?: string;
}
```

### 7.2 LLM Integration Points

```typescript
// 1. Plan generation (weekly/monthly)
async function generateMicrocycle(
  macroGoal: MacroGoal,
  weekNumber: number,
  userConstraints: UserConstraints
): Promise<MicroSession[]>

// 2. Session customization (daily)
async function customizeSession(
  plannedSession: MicroSession,
  readinessScore: number,
  timeAvailable: number,
  userPreferences: string[]
): Promise<MicroSession>

// 3. Exercise substitution (within pattern)
async function substituteExercise(
  exercise: Exercise,
  reason: 'equipment' | 'injury' | 'preference',
  constraints: string[]
): Promise<Exercise>
```

### 7.3 User Flow

```
1. User sets macro goal → System generates mesocycle plan
2. Weekly: System generates microcycle with sessions
3. Daily: 
   a. User enters readiness score
   b. System adjusts RPE targets
   c. User can request exercise substitution
   d. Session begins with preparation block
4. During session:
   a. User logs actual RPE per set
   b. System suggests load adjustments
   c. System tracks volume for autoregulation
5. Post-session:
   a. System logs completion
   b. Updates fatigue model
   c. Adjusts next session if needed
```

---

## 8. Key Principles Summary

1. **Macro goals constrain, not prescribe** — They set the direction, not the exact exercises
2. **Mesocycles create adaptation waves** — Volume/intensity cycle over 3-6 weeks
3. **Microcycles distribute fatigue** — Chain emphasis rotates to allow recovery
4. **Sessions follow the 4-block structure** — Prep → Primary → Secondary → Accessory
5. **RPE enables daily autoregulation** — Load adjusts to readiness, not fixed percentages
6. **Exercise selection stays within pattern** — Substitutions maintain the goal alignment
7. **Progression is implicit through RPE** — As strength increases, same RPE = heavier weight

---

## References

- Helms, E. (2017). "The Science of Autoregulation" - Stronger By Science
- Simmons, L. "Westside Barbell Conjugate Method"
- Traditional periodization: Matveyev, Bompa
- RPE research: Tuchscherer, Zourdos
- Anterior/Posterior splits: JEFIT, Muscle & Fitness

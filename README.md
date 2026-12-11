# ¿Era Impreso?! — El rumor de la Facultad

> *"Tres personas hacen un tigre"* (三人成虎) — Proverbio chino.

Videojuego 2D de sigilo, estrategia y humor universitario desarrollado en Python con **Pygame**. 

En plena semana de entregas en la facultad, tu objetivo es esparcir el rumor de que el trabajo se entrega impreso (o que vendrán preguntas del *Joyanes*). Cuando logras convencer a **3 estudiantes**, el rumor se vuelve "verdad" y van juntos hacia Impresiones o la Biblioteca, sumando puntos antes de que se acabe el tiempo.

---

## Objetivo y Jugabilidad

* **Esparce el rumor:** Acércate a los estudiantes en los pasillos y mantén presionado `[ESPACIO]` para convencerlos. Cuando **3 estudiantes** creen el rumor, forman un grupo y caminan juntos al punto de entrega (`IMPRESIONES` o `BIBLIOTECA`) para darte **+10 Pts**.
* **Sigilo y entorno:** Evita ser visto mientras hablas o fuerzas puertas. Puedes interactuar (`[E]`) con **Cajas Eléctricas** para provocar apagones de 6 segundos (cegando cámaras y profesores), forzar **puertas bloqueadas** o alterar la **Hoja del Curso** para convencer a 3 alumnos de golpe.
* **Sistema de Faltas:** Si un profesor patrulla o una cámara de seguridad te atrapa cometiendo una infracción, sumas una falta. **3 faltas = Derrota**.
* **5 Niveles Progresivos:** Recorre distintos pabellones y edificios (desde el Pasillo Introductorio de 1 piso hasta el caos de 4 pisos en la Facultad).

### Controles
| Tecla | Acción |
| :--- | :--- |
| `A` / `D` o `←` / `→` | Moverse por el pasillo |
| `W` / `S` o `↑` / `↓` | Subir y bajar escaleras |
| `ESPACIO` | Esparcir rumor / Interactuar en minijuegos |
| `E` | Activar Caja Eléctrica, forzar puerta o usar Hoja del Curso |
| `ESC` | Volver al mapa de selección de niveles |

---

## Personajes (Los Profesores)

Cada arquetipo docente exige una estrategia distinta para sobrevivir en los pasillos:

* **Profesor Patrulla:** Vigila su piso con un cono de visión. Si te descubre hablando o saboteando el entorno, te pone una falta.
* **Profesor Historia:** Recorre todos los pisos usando las escaleras. Si te cruzas con él, te retiene contándote algún suceso reciente de su vida, haciéndote perder valiosos segundos (puedes presionar `[ESPACIO]` repetidamente para asentir y despedirte más rápido).
* **Profesor Actividad:** Patrulla un piso y, al interceptarte, te reta a una **Práctica Calificada Sin IA** (minijuego rápido de mecanografía). Si completas la palabra a tiempo ganas un *buff* de velocidad; si fallas, sufres lentitud temporal.
* **Profesor Pokémon:** Al detectarte, entra en modo persecución por todo el edificio con una Pokéball en mano. Si te alcanza, deberás superar un minijuego de precisión de 3 fases para escapar de la Pokéball o recibirás una falta.

---

## 🛠️ Instalación y Ejecución

### Requisitos previos
* **Python 3.12** o superior (probado en Python 3.12.9).
* Dependencias externas: `pygame 2.6.1` y `Pillow 13.0.0` (incluidas en `requirements.txt`).

### Pasos
1. **Clona el repositorio:**
   ```bash
   git clone <URL_DE_TU_REPOSITORIO>
   cd tres_hacen_un_tigre
   ```

2. **(Opcional) Crea y activa un entorno virtual:**
   ```bash
   python -m venv venv
   # En Windows:
   venv\Scripts\activate
   # En Linux / macOS:
   source venv/bin/activate
   ```

3. **Instala las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecuta el juego:**
   ```bash
   python main.py
   ```

---

## Créditos
Desarrollado para **Game Jam** — Inspirado en la vida universitaria y las anécdotas de facultad.
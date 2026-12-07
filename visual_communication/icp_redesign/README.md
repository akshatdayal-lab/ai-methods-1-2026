# Redesign: Cita Previa Extranjería (ICP), Spain

**Website analysed:** https://icp.administracionelectronica.gob.es/icpplus/index.html
This is the Spanish government site for booking appointments for immigration procedures, such as fingerprinting for the TIE card (Tarjeta de Identidad de Extranjero), a NIE number or an EU registration certificate.

**Assignment:** visual communication. UI/UX analysis, redesign and a clickable Figma prototype.

---

## ⚠️ Read first: limitations and honest disclosures

| Item | Status |
|---|---|
| **Access to the live site** | The site could not be opened from the cloud environment where these files were made: its server reset every connection. The analysis below describes the site's **publicly documented, well-known flow**, not screenshots taken today. **Before you submit, open the site yourself, take screenshots and check each point.** Remove any point you can't confirm. |
| **Content on the redesigned screens** | **Fictional example content:** the person (Amina Haddad), NIE Y1234567X, phone, e-mail, appointment number C7Q-48K-2PX, dates, times, which offices have availability, and the 04:52 session timer. |
| **Offices and requirements** | Office names, addresses and the requirements list (passport, EX-17 form, fee 790 code 012, photo) are **illustrative**, based on the usual TIE fingerprint procedure. Check them against the official page before treating them as facts. |
| **"Official name" line on screen 02** | Shows the kind of long uppercase name the current site uses. Check the exact wording on the live site. |
| **Branding** | The logo is a **simplified red/yellow mark**, not the official coat of arms or ministry logo. The footer says the design is a student concept and not an official site. |
| **Figma** | The SVGs were checked by rendering them in a browser. They have **not** been imported into Figma or connected as a prototype by me; you do those steps (section 7). |
| **New behaviour shown** | A session-timer banner, an alternative-office suggestion when there are no appointments, and live search with filters. These are proposals, not features of the current site. |

---

## 1. Analysis of the existing website (strengths and weaknesses)

The current booking flow, as publicly documented. Verify it with your screenshots.

1. **Province page:** "Seleccione la provincia…" dropdown + *Aceptar*.
2. **Procedure page:** long dropdown lists of procedures, split by organisation (Oficinas de Extranjería / Policía Nacional), with long uppercase names such as *"POLICÍA – TOMA DE HUELLA (EXPEDICIÓN DE TARJETA), RENOVACIÓN DE TARJETA DE LARGA DURACIÓN Y DUPLICADO"*.
3. **Information page** with requirements as running text and an *Entrar* button.
4. **Personal data form:** document type (NIE / DNI / Pasaporte), number, name, year of birth, nationality, then *Aceptar*.
5. **Action menu:** *Solicitar cita / Consultar citas confirmadas / Anular cita / Salir*.
6. **Result:** either office, date and time selection, or the very common message **"En este momento no hay citas disponibles."** with only a way back.

### Strengths

| Area | Strength |
|---|---|
| Overall usability | Short, linear flow with few fields. No account or password needed. |
| Information architecture | Clear separation of the three key tasks: request, check and cancel an appointment. |
| Trust and identity | Government branding and the `.gob.es` domain signal that the site is official. |
| Consistency | Every page uses the same simple pattern (form → button), so it is predictable. |
| Accessibility (partial) | Standard HTML form controls work with the keyboard and the browser's zoom. |

### Weaknesses

| Area | Weakness |
|---|---|
| Visual hierarchy | Headings, instructions and controls look alike. Nothing shows what to do first. |
| Layout and composition | Dated, narrow and dense layout. Lots of unused space; no grouping of related information. |
| Typography and readability | Small text, long uppercase procedure names and legal wording are hard to scan. This is worse for non-native speakers, who are the main users. |
| Colour and contrast | Little use of colour to show status (selected, error, available, unavailable). |
| Navigation | No progress indicator. Users can't tell how many steps remain. The browser *Back* button and session time-outs can break the flow. |
| Search | You can't search procedures. You have to find the right one in a long list of official names. |
| Information architecture | Requirements appear as long text after the procedure is chosen, not as a checklist that helps you pick the right one. |
| Interaction and feedback | "No hay citas disponibles" is a dead end with no alternative or next step. Form errors appear only after submitting. |
| Accessibility | Uppercase blocks, small targets and status shown mainly through text make the site harder for low-vision users and users of assistive technology. |

---

## 2. Key design problems (5)

| # | Existing problem | Why it hurts the experience | Proposed solution | Expected improvement |
|---|---|---|---|---|
| **1** | Procedures are chosen from long dropdowns of uppercase official names. | Users don't know the official name of what they need, so they pick the wrong procedure or give up. | **Search box** ("huella, TIE, NIE…"), **popular procedure cards**, **filters** (organisation, situation) and **plain-language titles**, with the official name kept in small text. *(Screens 01, 02)* | Faster and more accurate choice of procedure, and fewer wrong bookings. |
| **2** | No progress indicator; the multi-page flow feels endless and fragile. | Uncertainty and anxiety; users leave or press Back and lose the session. | **4-step progress bar**, a **side summary card** with "Cambiar" (Change) links, and **back links** on every step. *(Screens 02–05)* | Users always know where they are and can correct earlier choices without starting again. |
| **3** | "En este momento no hay citas disponibles" is a dead end. | This is the most frequent frustration on the site. Users must start again from the beginning. | **Office availability shown before you choose** ("Citas desde 14 ene" / "Sin citas ahora"), and an **empty state that suggests an office with availability** plus "Volver a buscar". *(Screens 04, 04b)* | Fewer dead ends and fewer repeated searches. |
| **4** | Weak form guidance: unclear NIE format; errors only after submitting. | Repeated failed attempts and re-typing, especially for non-native speakers. | **Segmented control** for document type, a **format example** next to the field, **inline validation** (green ✓ / red message) and required-field markers. *(Screen 03)* | Fewer errors, and the form is finished faster on the first try. |
| **5** | Requirements are long running text, and the final screen doesn't stand out. | Users arrive without documents, or can't find their booking reference. | **Visual requirements checklist** with icons; a **confirmation page** with a prominent booking number, date, time, office, address and download/print buttons. *(Screens 02, 05)* | Users arrive prepared, with fewer missed or wasted appointments. |

---

## 3. Design system (file `00_Sistema_de_diseno.svg`)

| Token | Value |
|---|---|
| **Primary** | `#1F4E8C` institutional blue: actions, links, focus (8.3:1 on white) |
| Primary dark / 50 / 100 | `#163A69` hover · `#EEF4FB` selected background · `#D5E3F5` focus ring |
| **Secondary / accent** | `#A6192E` institutional red: brand stripe and Extranjería tag (7.5:1) · `#F2B705` gold, logo only |
| Neutrals | Text `#101828` · Text 2 `#475467` · Text 3 `#667085` · Border `#D0D5DD` · Background `#F5F7FA` |
| Status | Success `#067647` · Warning `#B54708` · Error `#B42318`, each with a pale background |
| **Typeface** | **Inter** (free and built into Figma) |
| Headings | Display 44/54 Bold · H1 page 32/40 Bold · H2 section 28/36 SemiBold · H3 card 20/28 SemiBold |
| Body | Large 18/28 · Body 16/24 · Small/label 14/20 Medium · Note 13/18 |
| **Spacing** | 4-px scale: 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64 |
| **Grid** | Frame 1440 px · 12 columns of 78 px · 24 px gutter · 120 px margins · 1200 px content |
| **Buttons** | 48 px high, radius 8. Primary (blue), secondary (white + border), tertiary (text), disabled (grey), danger (red outline). Focus ring 3 px |
| **Inputs** | 48 px high, label above, optional icon. States: default, focus, success, error (+ message), disabled |
| **Cards** | White, 1 px `#EAECF0` border, radius 12, 24 px padding. Selected = 2 px primary border + pale blue fill |
| **Navigation** | Header with logo, 4 links and a language selector · 4-step progress bar · breadcrumbs · back links |
| **Icons** | 24 px line icons, 2 px stroke, rounded ends (search, pin, calendar, clock, user, ID, fingerprint, document…) |
| **Radii** | 6 (inner) · 8 (buttons, inputs) · 12 (cards) · pill (chips) |

---

## 4. Screens (all 1440 px wide)

| File | Screen | Height | Shows |
|---|---|---|---|
| `01_Inicio.svg` | Home | 1900 | Province + procedure search, popular procedure cards, how it works, check/cancel appointment |
| `02_Resultados.svg` | Search results / procedure chosen | 1640 | Filters, active filter chips, selected result with requirements checklist |
| `03_Tus_datos.svg` | Personal data | 1500 | Segmented document type, inline validation (success and error), side summary |
| `04_Fecha_y_hora.svg` | Office, date and time | 1472 | Offices with availability, calendar, time slots, session timer, Confirm |
| `04b_Sin_citas.svg` | Alternative state: no appointments | 1472 | Empty state with a suggested office, Confirm disabled |
| `05_Confirmacion.svg` | Confirmation | 1448 | Booking number, details, download/print, what to bring, cancel |
| `00_Sistema_de_diseno.svg` | Design system sheet | 2600 | All tokens and components |
| `06_Mapa_prototipo.svg` | Prototype flow map | 900 | Screens and arrows (for your presentation) |

The screen content is in Spanish, like the real site. Every element sits in a named group (for example `btn/buscar-citas`, `card/oficina-1-seleccionada`, `input/numero-nie`), which Figma shows in the Layers panel.

---

## 6. Prototype interaction table

Type the group name into the Layers search to find each hotspot quickly.

| # | Source screen | Clickable element (layer name) | Trigger | Action | Destination | Transition |
|---|---|---|---|---|---|---|
| 1 | 01 Inicio | `btn/buscar-citas` | On click | Navigate to | 02 Resultados | Smart animate, ease out, 250 ms |
| 2 | 01 Inicio | `card/tramite-1` (Toma de huella card) | On click | Navigate to | 02 Resultados | Smart animate, 250 ms |
| 3 | 01 Inicio | `link/ver-todos-los-tramites` | On click | Navigate to | 02 Resultados | Dissolve, 200 ms |
| 4 | 02 Resultados | `btn/continuar-tramite` | On click | Navigate to | 03 Tus datos | Push → left, 300 ms |
| 5 | 02 Resultados | `breadcrumb/inicio` | On click | Navigate to | 01 Inicio | Dissolve, 200 ms |
| 6 | 02 Resultados | `filtro/policia-nacional` *(optional)* | On click | Navigate to | 02 Resultados (same) | Instant |
| 7 | 03 Tus datos | `btn/continuar` | On click | Navigate to | 04 Fecha y hora | Push → left, 300 ms |
| 8 | 03 Tus datos | `btn/volver`, `link/volver-tramites` | On click | Back | 02 Resultados | Push → right, 300 ms |
| 9 | 03 Tus datos | `link/cambiar-tramite` | On click | Navigate to | 02 Resultados | Dissolve, 200 ms |
| 10 | 04 Fecha y hora | `card/oficina-2` (Mallorca – Granados) | On click | Navigate to | 04b Sin citas | Smart animate, 200 ms |
| 11 | 04 Fecha y hora | `btn/confirmar-cita` | On click | Navigate to | 05 Confirmación | Dissolve, 300 ms |
| 12 | 04 Fecha y hora | `link/volver-datos` | On click | Back | 03 Tus datos | Push → right, 300 ms |
| 13 | 04b Sin citas | `btn/ver-oficina-con-citas`, `card/oficina-1` | On click | Navigate to | 04 Fecha y hora | Smart animate, 200 ms |
| 14 | 04b Sin citas | `btn/volver-a-buscar` | On click | Navigate to | 02 Resultados | Dissolve, 200 ms |
| 15 | 05 Confirmación | `link/volver-inicio` | On click | Navigate to | 01 Inicio | Dissolve, 300 ms |
| 16 | 05 Confirmación | `link/anular-esta-cita` *(optional)* | On click | Open overlay *(optional)* or Navigate | 01 Inicio | Dissolve |
| 17 | All screens | `nav/logo-home`, `nav/pedir-cita` | On click | Navigate to | 01 Inicio | Instant |

The download and print buttons on screen 05 stay as visual elements only; no backend is needed.

---

## 7. Figma step by step (free plan, no AI credits, no plugins)

1. **Download and extract.** Download `icp_redesign_figma.zip` and double-click it (Windows: right-click → *Extract All*). Open the `svg` folder.
2. **Open a Figma Design file.** Go to figma.com → **+ New design file** (not FigJam, Slides or Make). Rename it, for example *"ICP Redesign – Prototype"*.
3. **Import the SVGs.** Select all the `.svg` files in the folder and **drag them onto the Figma canvas**. Each file arrives as its own layer. Text comes in as text layers in **Inter**, which is built into Figma.
4. **Make each screen a frame.** Click an imported screen. If the Layers panel shows a **frame icon (#)**, it's already a frame. If it shows a group or vector icon instead, right-click it → **Frame selection** (`Ctrl/Cmd + Alt + G`). Check the right panel: width **1440**. Also turn on **Clip content** for each frame.
5. **Organise and name.** Place the screens left to right in order: 01, 02, 03, 04, 04b, 05. Double-click each frame's name and use the file names (*01 Inicio*, *02 Resultados*…). Put `00_Sistema_de_diseno` and `06_Mapa_prototipo` on a second page called *"Design system"*.
6. **Select the interactive elements.** In the Layers panel, expand a frame and click a group named `btn/…`, `card/…` or `link/…`. Typing `btn/` into the Layers search finds every button. *Alternative:* draw a rectangle over the button, set its fill opacity to 0 %, and use that as the hotspot.
7. **Connect the screens.** Switch to the **Prototype** tab (top right). With the element selected, drag the small **blue + circle** onto the destination frame. In the panel that pops up, choose **On click → Navigate to → [screen]** and the **Animation** from the table in section 6. Repeat for each row.
8. **Set the starting screen.** Click an empty area of the canvas, select frame **01 Inicio**, and under **Flow starting point** click **+**. Name the flow *"Pedir cita"*.
9. **Preview.** Press the **▶ Present** button (top right), or `Ctrl/Cmd + Alt + Enter`. Click through: Buscar citas → Continuar con este trámite → Continuar → Confirmar cita. Also try clicking the Mallorca – Granados office to see the "no appointments" state.
10. **Share with your professor.** Click **Share** (top right) → type their e-mail → set **can view** → **Send**. Or set *"Anyone with the link: can view"* and click **Copy link**. To share only the prototype, open it with **▶ Present** and click **Share prototype** there.

**If text arrives as outlines instead of editable text:** the font didn't map on import. Retype the text with the **Inter** font; sizes and weights are listed on the design-system sheet.

---

## 8. Before-and-after comparison

**How to build it:** on a new Figma page, put a screenshot of the **original page on the left** and the **matching redesigned frame on the right**, at the same width. Add **numbered red circles (1–5)** and **red outlines** on the problems in the original, and **matching green circles** on the solutions in the redesign. Keep one slide per pair.

| # | Original screenshot: highlight | Redesign: highlight | Caption (≤ 10 words) |
|---|---|---|---|
| 1 | Uppercase procedure dropdown | Search bar + popular cards (01) | "Search in plain words instead of official codes." |
| 2 | Pages with no step indicator | 4-step progress bar (02–05) | "Users always know where they are." |
| 3 | "No hay citas disponibles" message | Empty state with alternative office (04b) | "No more dead ends: suggest another office." |
| 4 | NIE field with no format hint | Example + inline validation (03) | "Errors shown instantly, with examples." |
| 5 | Requirements as long text | Icon checklist (02) and confirmation card (05) | "Know what to bring before you go." |
| 6 | Small grey text, weak hierarchy | Type scale and contrast (00) | "Clear hierarchy, readable type, accessible contrast." |

---

## 9. Presentation script (about 2 minutes)

> **What was wrong.** The Cita Previa Extranjería site is how foreigners in Spain book appointments for their NIE or TIE card. It works, but it feels like a maze. You pick your procedure from long lists of uppercase official names, there's no sign of how many steps are left, and very often you reach a message saying there are no appointments, with nothing else to do but start again.
>
> **Why it matters.** Most users aren't native Spanish speakers and don't know the official procedure names. Confusing choices lead to wrong bookings, repeated attempts and stress, for a service people can't avoid.
>
> **What we changed.** We kept the same purpose, the same steps and the official identity, but redesigned how it communicates. First, a search box and plain-language cards for choosing a procedure. Second, a four-step progress bar and a summary that follows you. Third, inline help and validation in the form. Fourth, offices show their availability up front, and when there are no appointments we suggest another office instead of a dead end. Finally, a clear confirmation page with the booking number and a checklist of what to bring.
>
> **Why it's better.** The new interface is easier to scan, gives feedback at every step and reduces dead ends. It's built on a consistent design system: one font, an accessible blue palette, a 12-column grid and reusable components. The result is a calmer, clearer and more inclusive booking experience.

---

## Files

```
icp_redesign/
├── svg/            # the 8 editable SVG files (import these into Figma)
├── previews/       # PNG previews for quick viewing only (in the ZIP; not for Figma)
├── generator/      # Python code that generated the SVGs (svgkit.py, components.py, screens.py, screens2.py, flowmap.py)
└── README.md       # this document
```

To regenerate: `cd generator && python3 screens.py && python3 flowmap.py`. This needs Python 3 with Pillow and the Inter font installed. The build fails if any text overflows its box.

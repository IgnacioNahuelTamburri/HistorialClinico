import sqlite3
import os
from datetime import datetime
import customtkinter as ctk
from tkinter import messagebox

# Configuración de apariencia de CustomTkinter
ctk.set_appearance_mode("System")  # Toma el modo del sistema (Claro/Oscuro)
ctk.set_default_color_theme("blue")

# --- FUNCIONES AUXILIARES ---
def validar_fecha(fecha_str):
    if not fecha_str:
        return True
    try:
        datetime.strptime(fecha_str, "%d/%m/%Y")
        return True
    except ValueError:
        return False

def calcular_edad(fecha_str):
    if not fecha_str:
        return None
    try:
        born = datetime.strptime(fecha_str, "%d/%m/%Y")
        today = datetime.today()
        # Cálculo de edad
        age = today.year - born.year - ((today.month, today.day) < (born.month, born.day))
        return age
    except ValueError:
        return None


# =====================================================================
# VISTA: PANEL DE CONTROL (DASHBOARD)
# =====================================================================
class DashboardFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        
        # Distribución de grid para las tarjetas de estadísticas
        self.grid_columnconfigure((0, 1, 2), weight=1, uniform="equal")
        self.grid_rowconfigure(0, weight=0)  # Tarjetas
        self.grid_rowconfigure(1, weight=1)  # Secciones inferiores
        
        # --- FILA 0: TARJETAS DE ESTADÍSTICAS ---
        
        # Tarjeta 1: Total Pacientes
        self.card_total = ctk.CTkFrame(self, fg_color=("#ffffff", "#1e293b"), corner_radius=16, border_width=1, border_color=("#e2e8f0", "#334155"))
        self.card_total.grid(row=0, column=0, padx=12, pady=12, sticky="nsew")
        self.card_total.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self.card_total, text="Total Pacientes", font=ctk.CTkFont(size=15, weight="bold"), text_color=("#475569", "#94a3b8")).grid(row=0, column=0, pady=(20, 5))
        self.lbl_total_val = ctk.CTkLabel(self.card_total, text="0", font=ctk.CTkFont(size=40, weight="bold"))
        self.lbl_total_val.grid(row=1, column=0, pady=(0, 20))
        
        # Tarjeta 2: Obras Sociales Activas
        self.card_os = ctk.CTkFrame(self, fg_color=("#ffffff", "#1e293b"), corner_radius=16, border_width=1, border_color=("#e2e8f0", "#334155"))
        self.card_os.grid(row=0, column=1, padx=12, pady=12, sticky="nsew")
        self.card_os.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self.card_os, text="Obras Sociales Activas", font=ctk.CTkFont(size=15, weight="bold"), text_color=("#475569", "#94a3b8")).grid(row=0, column=0, pady=(20, 5))
        self.lbl_os_val = ctk.CTkLabel(self.card_os, text="0", font=ctk.CTkFont(size=40, weight="bold"))
        self.lbl_os_val.grid(row=1, column=0, pady=(0, 20))
        
        # Tarjeta 3: Último Paciente Registrado
        self.card_recent = ctk.CTkFrame(self, fg_color=("#ffffff", "#1e293b"), corner_radius=16, border_width=1, border_color=("#e2e8f0", "#334155"))
        self.card_recent.grid(row=0, column=2, padx=12, pady=12, sticky="nsew")
        self.card_recent.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self.card_recent, text="Último Registro", font=ctk.CTkFont(size=15, weight="bold"), text_color=("#475569", "#94a3b8")).grid(row=0, column=0, pady=(20, 5))
        self.lbl_recent_val = ctk.CTkLabel(self.card_recent, text="Ninguno", font=ctk.CTkFont(size=18, weight="bold"), wraplength=200)
        self.lbl_recent_val.grid(row=1, column=0, pady=(0, 20))
        
        # --- FILA 1: TABLA DE RECIENTES & ACCIONES RÁPIDAS ---
        self.bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.bottom_frame.grid(row=1, column=0, columnspan=3, pady=15, sticky="nsew")
        self.bottom_frame.grid_columnconfigure(0, weight=2)  # Más espacio para el listado reciente
        self.bottom_frame.grid_columnconfigure(1, weight=1)  # Menos espacio para las acciones rápidas
        self.bottom_frame.grid_rowconfigure(0, weight=1)
        
        # Contenedor de Registros Recientes
        self.recent_container = ctk.CTkFrame(self.bottom_frame, fg_color=("#ffffff", "#1e293b"), corner_radius=16, border_width=1, border_color=("#e2e8f0", "#334155"))
        self.recent_container.grid(row=0, column=0, padx=12, sticky="nsew")
        self.recent_container.grid_columnconfigure(0, weight=1)
        self.recent_container.grid_rowconfigure(1, weight=1)
        
        ctk.CTkLabel(self.recent_container, text="🕒 Pacientes Registrados Recientemente", font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=0, padx=25, pady=20, sticky="w")
        
        # Contenedor interno para los elementos
        self.recent_list_frame = ctk.CTkFrame(self.recent_container, fg_color="transparent")
        self.recent_list_frame.grid(row=1, column=0, padx=25, pady=(0, 25), sticky="nsew")
        self.recent_list_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Contenedor de Acciones Rápidas
        self.actions_container = ctk.CTkFrame(self.bottom_frame, fg_color=("#ffffff", "#1e293b"), corner_radius=16, border_width=1, border_color=("#e2e8f0", "#334155"))
        self.actions_container.grid(row=0, column=1, padx=12, sticky="nsew")
        self.actions_container.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(self.actions_container, text="⚡ Acciones Rápidas", font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=0, padx=25, pady=20, sticky="w")
        
        self.btn_quick_reg = ctk.CTkButton(
            self.actions_container, 
            text="Registrar Nuevo Paciente", 
            height=48, 
            fg_color=("#4f46e5", "#6366f1"), 
            hover_color=("#4338ca", "#4f46e5"),
            font=ctk.CTkFont(weight="bold"),
            command=lambda: self.app.show_frame("registrar")
        )
        self.btn_quick_reg.grid(row=1, column=0, padx=25, pady=12, sticky="ew")
        
        self.btn_quick_search = ctk.CTkButton(
            self.actions_container, 
            text="🔍  Buscar por DNI", 
            height=48, 
            fg_color=("#475569", "#334155"), 
            hover_color=("#334155", "#1e293b"),
            font=ctk.CTkFont(weight="bold"),
            command=lambda: self.app.show_frame("buscar")
        )
        self.btn_quick_search.grid(row=2, column=0, padx=25, pady=12, sticky="ew")
        
        self.btn_quick_list = ctk.CTkButton(
            self.actions_container, 
            text="📋  Ver Listado General", 
            height=48, 
            fg_color=("#475569", "#334155"), 
            hover_color=("#334155", "#1e293b"),
            font=ctk.CTkFont(weight="bold"),
            command=lambda: self.app.show_frame("listado")
        )
        self.btn_quick_list.grid(row=3, column=0, padx=25, pady=12, sticky="ew")
        
    def refresh(self):
        """Actualiza los datos visualizados en el Dashboard."""
        # 1. Total Pacientes
        self.app.cursor.execute("SELECT COUNT(*) FROM pacientes")
        total = self.app.cursor.fetchone()[0]
        self.lbl_total_val.configure(text=str(total))
        
        # 2. Obras Sociales Activas
        self.app.cursor.execute("SELECT COUNT(DISTINCT obra_social) FROM pacientes WHERE obra_social IS NOT NULL AND obra_social != ''")
        total_os = self.app.cursor.fetchone()[0]
        self.lbl_os_val.configure(text=str(total_os))
        
        # 3. Último paciente
        self.app.cursor.execute("SELECT nombre_apellido FROM pacientes ORDER BY rowid DESC LIMIT 1")
        last_patient = self.app.cursor.fetchone()
        if last_patient:
            self.lbl_recent_val.configure(text=last_patient[0])
        else:
            self.lbl_recent_val.configure(text="Ninguno")
            
        # 4. Listar los 5 más recientes
        for widget in self.recent_list_frame.winfo_children():
            widget.destroy()
            
        self.app.cursor.execute("SELECT nombre_apellido, dni, obra_social FROM pacientes ORDER BY rowid DESC LIMIT 5")
        recent_patients = self.app.cursor.fetchall()
        
        if not recent_patients:
            ctk.CTkLabel(self.recent_list_frame, text="No hay registros recientes en la base de datos.", font=ctk.CTkFont(size=14, slant="italic"), text_color="gray").grid(row=0, column=0, columnspan=3, pady=40)
        else:
            # Encabezados de mini tabla
            ctk.CTkLabel(self.recent_list_frame, text="Nombre y Apellido", font=ctk.CTkFont(weight="bold", size=13), text_color=("#475569", "#94a3b8")).grid(row=0, column=0, sticky="w", pady=5)
            ctk.CTkLabel(self.recent_list_frame, text="DNI", font=ctk.CTkFont(weight="bold", size=13), text_color=("#475569", "#94a3b8")).grid(row=0, column=1, sticky="w", pady=5)
            ctk.CTkLabel(self.recent_list_frame, text="Obra Social", font=ctk.CTkFont(weight="bold", size=13), text_color=("#475569", "#94a3b8")).grid(row=0, column=2, sticky="w", pady=5)
            
            for idx, (name, dni, os_name) in enumerate(recent_patients):
                r = idx + 1
                
                # Línea divisoria sutil para filas
                divider = ctk.CTkFrame(self.recent_list_frame, height=1, fg_color=("#f1f5f9", "#334155"))
                divider.grid(row=r*2-1, column=0, columnspan=3, sticky="ew", pady=5)
                
                ctk.CTkLabel(self.recent_list_frame, text=name, font=ctk.CTkFont(size=13)).grid(row=r*2, column=0, sticky="w")
                ctk.CTkLabel(self.recent_list_frame, text=dni, font=ctk.CTkFont(size=13)).grid(row=r*2, column=1, sticky="w")
                ctk.CTkLabel(self.recent_list_frame, text=os_name if os_name else "Particular", font=ctk.CTkFont(size=13)).grid(row=r*2, column=2, sticky="w")


# =====================================================================
# VISTA: REGISTRAR PACIENTE
# =====================================================================
class RegistrarFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        
        # Alinear el formulario al centro
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Tarjeta c        # Tarjeta contenedora del formulario
        self.card = ctk.CTkFrame(self, width=720, fg_color=("#ffffff", "#1e293b"), corner_radius=20, border_width=1, border_color=("#e2e8f0", "#334155"))
        self.card.grid(row=0, column=0, padx=20, pady=20, sticky="n")
        self.card.grid_columnconfigure((0, 1), weight=1)
        
        # Título interno
        ctk.CTkLabel(self.card, text="Ficha de Registro", font=ctk.CTkFont(size=26, weight="bold")).grid(row=0, column=0, columnspan=2, pady=(30, 25))
        
        pady_fields = 12
        font_labels = ctk.CTkFont(weight="bold", size=15)
        font_inputs = ctk.CTkFont(size=15)
        
        # Campo: Nombre y Apellido
        ctk.CTkLabel(self.card, text="Nombre y Apellido:", font=font_labels).grid(row=1, column=0, padx=35, pady=pady_fields, sticky="w")
        self.entry_nombre = ctk.CTkEntry(self.card, width=380, height=42, font=font_inputs, placeholder_text="Ejemplo: Juan Lopez")
        self.entry_nombre.grid(row=1, column=1, padx=35, pady=pady_fields, sticky="ew")
        
        # Campo: DNI
        ctk.CTkLabel(self.card, text="DNI:", font=font_labels).grid(row=2, column=0, padx=35, pady=pady_fields, sticky="w")
        self.entry_dni = ctk.CTkEntry(self.card, width=380, height=42, font=font_inputs, placeholder_text="Sin puntos ni espacios")
        self.entry_dni.grid(row=2, column=1, padx=35, pady=pady_fields, sticky="ew")
        
        # Campo: Fecha de Nacimiento
        ctk.CTkLabel(self.card, text="Fecha de Nacimiento:", font=font_labels).grid(row=3, column=0, padx=35, pady=pady_fields, sticky="w")
        self.entry_fecha = ctk.CTkEntry(self.card, width=380, height=42, font=font_inputs, placeholder_text="DD/MM/AAAA")
        self.entry_fecha.grid(row=3, column=1, padx=35, pady=pady_fields, sticky="ew")
        
        # Campo: Teléfono
        ctk.CTkLabel(self.card, text="Teléfono:", font=font_labels).grid(row=4, column=0, padx=35, pady=pady_fields, sticky="w")
        self.entry_telefono = ctk.CTkEntry(self.card, width=380, height=42, font=font_inputs, placeholder_text="Ejemplo: 2346-411223")
        self.entry_telefono.grid(row=4, column=1, padx=35, pady=pady_fields, sticky="ew")
 
        # Campo: Obra Social
        ctk.CTkLabel(self.card, text="Obra Social / Prepaga:", font=font_labels).grid(row=5, column=0, padx=35, pady=pady_fields, sticky="w")
        self.entry_os = ctk.CTkEntry(self.card, width=380, height=42, font=font_inputs, placeholder_text="Ejemplo: OSDE, IOMA, OSECAC, ...")
        self.entry_os.grid(row=5, column=1, padx=35, pady=pady_fields, sticky="ew")
        
        # Campo: Observaciones
        ctk.CTkLabel(self.card, text="Observaciones:", font=font_labels).grid(row=6, column=0, padx=35, pady=pady_fields, sticky="nw")
        self.txt_observaciones = ctk.CTkTextbox(self.card, width=380, height=140, font=font_inputs, border_width=1, border_color=("#cbd5e1", "#475569"))
        self.txt_observaciones.grid(row=6, column=1, padx=35, pady=pady_fields, sticky="ew")
        
        # Contenedor para botones
        self.btn_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        self.btn_frame.grid(row=7, column=0, columnspan=2, pady=(35, 30), padx=35, sticky="ew")
        self.btn_frame.grid_columnconfigure((0, 1), weight=1)
        
        self.btn_limpiar = ctk.CTkButton(
            self.btn_frame, 
            text="Limpiar Formulario", 
            height=46,
            fg_color=("#cbd5e1", "#475569"), 
            hover_color=("#94a3b8", "#334155"), 
            text_color=("#0f172a", "#f8fafc"),
            font=ctk.CTkFont(weight="bold", size=15),
            command=self.limpiar_formulario
        )
        self.btn_limpiar.grid(row=0, column=0, padx=10, sticky="ew")
        
        self.btn_guardar = ctk.CTkButton(
            self.btn_frame, 
            text="Guardar Paciente", 
            height=46,
            fg_color=("#10b981", "#059669"), 
            hover_color=("#059669", "#047857"), 
            text_color="white",
            font=ctk.CTkFont(weight="bold", size=15),
            command=self.guardar_paciente
        )
        self.btn_guardar.grid(row=0, column=1, padx=10, sticky="ew")
        
    def guardar_paciente(self):
        nombre = self.entry_nombre.get().strip()
        dni = self.entry_dni.get().strip()
        fecha = self.entry_fecha.get().strip()
        telefono = self.entry_telefono.get().strip()
        os_paciente = self.entry_os.get().strip()
        obs = self.txt_observaciones.get("1.0", "end-1c").strip()
        
        if not nombre or not dni:
            messagebox.showerror("Error", "Los campos 'Nombre y Apellido' y 'DNI' son obligatorios.")
            return
            
        if not dni.isdigit():
            messagebox.showerror("Error", "El DNI debe contener solo números.")
            return
            
        if fecha:
            if not validar_fecha(fecha):
                messagebox.showerror("Error", "La fecha de nacimiento debe tener el formato DD/MM/AAAA y ser una fecha válida.")
                return
                
        try:
            self.app.cursor.execute("""
                INSERT INTO pacientes (dni, nombre_apellido, fecha_nacimiento, telefono, obra_social, observaciones)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (dni, nombre, fecha, telefono, os_paciente, obs))
            self.app.conn.commit()
            
            messagebox.showinfo("Éxito", f"Paciente {nombre} registrado correctamente.")
            self.limpiar_formulario()
            self.app.show_frame("dashboard")  # Regresa al dashboard tras registrar
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Ya existe un paciente registrado con ese DNI.")
            
    def limpiar_formulario(self):
        self.entry_nombre.delete(0, "end")
        self.entry_dni.delete(0, "end")
        self.entry_fecha.delete(0, "end")
        self.entry_telefono.delete(0, "end")
        self.entry_os.delete(0, "end")
        self.txt_observaciones.delete("1.0", "end")


# =====================================================================
# VISTA: BÚSQUEDA & FICHAS MÉDICAS
# =====================================================================
class BuscarFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        
        # Configuración de layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # Barra de búsqueda
        self.grid_rowconfigure(1, weight=1)  # Ficha de resultado
        
        # --- 1. BARRA DE BÚSQUEDA ---
        self.search_box = ctk.CTkFrame(self, fg_color=("#ffffff", "#1e293b"), corner_radius=16, border_width=1, border_color=("#e2e8f0", "#334155"))
        self.search_box.grid(row=0, column=0, padx=20, pady=12, sticky="ew")
        self.search_box.grid_columnconfigure(1, weight=1)
        
        self.lbl_search = ctk.CTkLabel(self.search_box, text="DNI del Paciente:", font=ctk.CTkFont(weight="bold", size=15))
        self.lbl_search.grid(row=0, column=0, padx=(25, 10), pady=18)
        
        self.entry_busqueda_dni = ctk.CTkEntry(self.search_box, height=42, font=ctk.CTkFont(size=15), placeholder_text="Ingrese DNI (ej: 34567890)")
        self.entry_busqueda_dni.grid(row=0, column=1, padx=10, pady=18, sticky="ew")
        self.entry_busqueda_dni.bind("<Return>", lambda e: self.buscar_paciente())
        
        self.btn_buscar = ctk.CTkButton(
            self.search_box, 
            text="🔍 Buscar", 
            width=130, 
            height=42,
            fg_color=("#4f46e5", "#6366f1"), 
            hover_color=("#4338ca", "#4f46e5"),
            font=ctk.CTkFont(weight="bold", size=15),
            command=self.buscar_paciente
        )
        self.btn_buscar.grid(row=0, column=2, padx=(10, 25), pady=18)
        
        # --- 2. CONTENEDOR DE RESULTADOS ---
        self.result_container = ctk.CTkFrame(self, fg_color="transparent")
        self.result_container.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.result_container.grid_columnconfigure(0, weight=1)
        self.result_container.grid_rowconfigure(0, weight=1)
        
        # Estado Inicial: Vacío
        self.empty_label = ctk.CTkLabel(
            self.result_container, 
            text="Ingrese un DNI arriba para ver la ficha digital del paciente.", 
            font=ctk.CTkFont(size=18, slant="italic"), 
            text_color=("#64748b", "#94a3b8")
        )
        self.empty_label.grid(row=0, column=0, pady=120)
        
        self.patient_card = None
        self.current_paciente = None
        self.is_editing = False
        
    def buscar_paciente(self, dni_to_find=None):
        if dni_to_find is not None:
            dni_buscar = str(dni_to_find)
            self.entry_busqueda_dni.delete(0, "end")
            self.entry_busqueda_dni.insert(0, dni_buscar)
        else:
            dni_buscar = self.entry_busqueda_dni.get().strip()
            
        if not dni_buscar:
            messagebox.showwarning("Atención", "Por favor, ingrese un DNI para buscar.")
            return
            
        self.app.cursor.execute("SELECT dni, nombre_apellido, fecha_nacimiento, telefono, obra_social, observaciones FROM pacientes WHERE dni = ?", (dni_buscar,))
        paciente = self.app.cursor.fetchone()
        
        # Ocultar el estado vacío
        self.empty_label.grid_remove()
        
        if self.patient_card:
            self.patient_card.destroy()
            
        if paciente:
            self.current_paciente = paciente
            self.is_editing = False
            self.render_ficha()
        else:
            self.current_paciente = None
            self.patient_card = ctk.CTkFrame(self.result_container, fg_color=("#ffffff", "#1e293b"), corner_radius=16, border_width=1, border_color=("#e2e8f0", "#334155"))
            self.patient_card.grid(row=0, column=0, padx=10, pady=20, sticky="n")
            ctk.CTkLabel(
                self.patient_card, 
                text="⚠️ No se encontró ningún paciente con el DNI ingresado.", 
                font=ctk.CTkFont(size=14, weight="bold"), 
                text_color="#ef4444"
            ).pack(padx=50, pady=40)
            
    def render_ficha(self):
        if self.patient_card:
            self.patient_card.destroy()
            
        self.patient_card = ctk.CTkFrame(self.result_container, fg_color=("#ffffff", "#1e293b"), corner_radius=20, border_width=1, border_color=("#e2e8f0", "#334155"), width=720)
        self.patient_card.grid(row=0, column=0, padx=10, pady=10, sticky="n")
        self.patient_card.grid_columnconfigure(0, weight=1)
        self.patient_card.grid_columnconfigure(1, weight=0)
        
        # Encabezado con Icono
        header_card = ctk.CTkFrame(self.patient_card, fg_color=("#f1f5f9", "#334155"), corner_radius=12)
        header_card.grid(row=0, column=0, padx=(20, 10), pady=20, sticky="ew")
        header_card.grid_columnconfigure(0, weight=1)
        
        font_title = ctk.CTkFont(size=24, weight="bold")
        font_labels = ctk.CTkFont(weight="bold", size=15)
        font_values = ctk.CTkFont(size=15)
        
        title_txt = f"Expediente: {self.current_paciente[1]}"
        ctk.CTkLabel(header_card, text=title_txt, font=font_title).grid(row=0, column=0, padx=20, pady=15, sticky="w")
        
        # Botón para cerrar la ficha (Separado del recuadro, color rojo tipo Salir)
        self.btn_cerrar_ficha = ctk.CTkButton(
            self.patient_card, 
            text="❌ Cerrar", 
            width=90, 
            height=34, 
            fg_color=("#fca5a5", "#7f1d1d"), 
            hover_color=("#f87171", "#991b1b"), 
            text_color=("#7f1d1d", "#fca5a5"),
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.cerrar_ficha
        )
        self.btn_cerrar_ficha.grid(row=0, column=1, padx=(10, 20), pady=20, sticky="e")
        
        if not self.is_editing:
            # MODO VISTA
            fecha_nac = self.current_paciente[2]
            edad = calcular_edad(fecha_nac)
            if edad is not None:
                fecha_nac_display = f"{fecha_nac} ({edad} años)"
            else:
                fecha_nac_display = fecha_nac if fecha_nac else "No especificada"
                
            fields = [
                ("Nombre y Apellido:", self.current_paciente[1]),
                ("DNI:", self.current_paciente[0]),
                ("Fecha de Nacimiento:", fecha_nac_display),
                ("Teléfono:", self.current_paciente[3] if self.current_paciente[3] else "No especificado"),
                ("Obra Social / Prepaga:", self.current_paciente[4] if self.current_paciente[4] else "Particular / Sin obra social"),
            ]
            
            # Contenedor central para alinear etiquetas y valores en el centro
            self.info_container = ctk.CTkFrame(self.patient_card, fg_color="transparent")
            self.info_container.grid(row=1, column=0, columnspan=2, pady=10, sticky="")
            
            for idx, (label, val) in enumerate(fields):
                ctk.CTkLabel(
                    self.info_container, 
                    text=label, 
                    font=font_labels, 
                    text_color=("#475569", "#94a3b8"),
                    anchor="w"
                ).grid(row=idx, column=0, padx=(10, 15), pady=8, sticky="w")
                
                ctk.CTkLabel(
                    self.info_container, 
                    text=val, 
                    font=font_values,
                    anchor="w"
                ).grid(row=idx, column=1, padx=(15, 10), pady=8, sticky="w")
                
            obs_row = 2
            ctk.CTkLabel(self.patient_card, text="Observaciones Médicas:", font=font_labels, text_color=("#475569", "#94a3b8")).grid(row=obs_row, column=0, columnspan=2, padx=35, pady=(18, 5), sticky="w")
            
            obs_frame = ctk.CTkFrame(self.patient_card, fg_color=("#f8fafc", "#0f172a"), corner_radius=10, border_width=1, border_color=("#e2e8f0", "#1e293b"))
            obs_frame.grid(row=obs_row+1, column=0, columnspan=2, padx=35, pady=(0, 25), sticky="ew")
            
            obs_text = self.current_paciente[5] if self.current_paciente[5] else "Sin observaciones registradas."
            lbl_obs = ctk.CTkLabel(obs_frame, text=obs_text, justify="left", wraplength=600, font=font_values)
            lbl_obs.pack(padx=20, pady=15, anchor="w")
            
            # Botones de Acción
            btn_row = obs_row + 2
            actions_frame = ctk.CTkFrame(self.patient_card, fg_color="transparent")
            actions_frame.grid(row=btn_row, column=0, columnspan=2, padx=35, pady=(0, 25), sticky="ew")
            actions_frame.grid_columnconfigure((0, 1), weight=1)
            
            self.btn_eliminar = ctk.CTkButton(
                actions_frame, 
                text="Eliminar Paciente", 
                height=46,
                fg_color=("#ef4444", "#dc2626"), 
                hover_color=("#dc2626", "#b91c1c"), 
                text_color="white",
                font=ctk.CTkFont(weight="bold", size=15),
                command=self.eliminar_paciente
            )
            self.btn_eliminar.grid(row=0, column=0, padx=8, sticky="ew")
            
            self.btn_editar = ctk.CTkButton(
                actions_frame, 
                text="Editar Información", 
                height=46,
                fg_color=("#3b82f6", "#2563eb"), 
                hover_color=("#2563eb", "#1d4ed8"), 
                text_color="white",
                font=ctk.CTkFont(weight="bold", size=15),
                command=self.activar_edicion
            )
            self.btn_editar.grid(row=0, column=1, padx=8, sticky="ew")
            
        else:
            # MODO EDICIÓN
            self.info_container = ctk.CTkFrame(self.patient_card, fg_color="transparent")
            self.info_container.grid(row=1, column=0, columnspan=2, pady=10, sticky="")
            
            # DNI (Clave primaria - no editable)
            ctk.CTkLabel(
                self.info_container, 
                text="DNI (No modificable):", 
                font=font_labels, 
                text_color=("#475569", "#94a3b8"),
                anchor="w"
            ).grid(row=0, column=0, padx=(10, 15), pady=10, sticky="w")
            lbl_dni = ctk.CTkLabel(self.info_container, text=self.current_paciente[0], font=ctk.CTkFont(weight="bold", size=16), anchor="w")
            lbl_dni.grid(row=0, column=1, padx=(15, 10), pady=10, sticky="w")
            
            # Campo Nombre
            ctk.CTkLabel(
                self.info_container, 
                text="Nombre y Apellido *:", 
                font=font_labels, 
                text_color=("#475569", "#94a3b8"),
                anchor="w"
            ).grid(row=1, column=0, padx=(10, 15), pady=10, sticky="w")
            self.edit_nombre = ctk.CTkEntry(self.info_container, height=42, width=380, font=font_values)
            self.edit_nombre.grid(row=1, column=1, padx=(15, 10), pady=10, sticky="w")
            self.edit_nombre.insert(0, self.current_paciente[1])
            
            # Campo Fecha de Nacimiento
            ctk.CTkLabel(
                self.info_container, 
                text="Fecha de Nacimiento:", 
                font=font_labels, 
                text_color=("#475569", "#94a3b8"),
                anchor="w"
            ).grid(row=2, column=0, padx=(10, 15), pady=10, sticky="w")
            self.edit_fecha = ctk.CTkEntry(self.info_container, height=42, width=380, font=font_values)
            self.edit_fecha.grid(row=2, column=1, padx=(15, 10), pady=10, sticky="w")
            self.edit_fecha.insert(0, self.current_paciente[2] if self.current_paciente[2] else "")
            
            # Campo Teléfono
            ctk.CTkLabel(
                self.info_container, 
                text="Teléfono:", 
                font=font_labels, 
                text_color=("#475569", "#94a3b8"),
                anchor="w"
            ).grid(row=3, column=0, padx=(10, 15), pady=10, sticky="w")
            self.edit_telefono = ctk.CTkEntry(self.info_container, height=42, width=380, font=font_values)
            self.edit_telefono.grid(row=3, column=1, padx=(15, 10), pady=10, sticky="w")
            self.edit_telefono.insert(0, self.current_paciente[3] if self.current_paciente[3] else "")
            
            # Campo Obra Social
            ctk.CTkLabel(
                self.info_container, 
                text="Obra Social / Prepaga:", 
                font=font_labels, 
                text_color=("#475569", "#94a3b8"),
                anchor="w"
            ).grid(row=4, column=0, padx=(10, 15), pady=10, sticky="w")
            self.edit_os = ctk.CTkEntry(self.info_container, height=42, width=380, font=font_values)
            self.edit_os.grid(row=4, column=1, padx=(15, 10), pady=10, sticky="w")
            self.edit_os.insert(0, self.current_paciente[4] if self.current_paciente[4] else "")
            
            # Campo Observaciones
            ctk.CTkLabel(self.patient_card, text="Observaciones Médicas:", font=font_labels, text_color=("#475569", "#94a3b8")).grid(row=2, column=0, columnspan=2, padx=35, pady=(15, 5), sticky="w")
            self.edit_obs = ctk.CTkTextbox(self.patient_card, width=380, height=140, font=font_values, border_width=1, border_color=("#cbd5e1", "#475569"))
            self.edit_obs.grid(row=3, column=0, columnspan=2, padx=35, pady=(0, 20), sticky="ew")
            self.edit_obs.insert("1.0", self.current_paciente[5] if self.current_paciente[5] else "")
            
            # Botones de Edición
            actions_frame = ctk.CTkFrame(self.patient_card, fg_color="transparent")
            actions_frame.grid(row=4, column=0, columnspan=2, padx=35, pady=(0, 25), sticky="ew")
            actions_frame.grid_columnconfigure((0, 1), weight=1)
            
            self.btn_cancelar = ctk.CTkButton(
                actions_frame, 
                text="Cancelar", 
                height=46,
                fg_color=("#cbd5e1", "#475569"), 
                hover_color=("#94a3b8", "#334155"), 
                text_color=("#0f172a", "#f8fafc"),
                font=ctk.CTkFont(weight="bold", size=15),
                command=self.cancelar_edicion
            )
            self.btn_cancelar.grid(row=0, column=0, padx=8, sticky="ew")
            
            self.btn_guardar_cambios = ctk.CTkButton(
                actions_frame, 
                text="Guardar Cambios", 
                height=46,
                fg_color=("#10b981", "#059669"), 
                hover_color=("#059669", "#047857"), 
                text_color="white",
                font=ctk.CTkFont(weight="bold", size=15),
                command=self.guardar_cambios
            )
            self.btn_guardar_cambios.grid(row=0, column=1, padx=8, sticky="ew")
            
    def activar_edicion(self):
        self.is_editing = True
        self.render_ficha()
        
    def cancelar_edicion(self):
        self.is_editing = False
        self.render_ficha()
        
    def guardar_cambios(self):
        nombre = self.edit_nombre.get().strip()
        fecha = self.edit_fecha.get().strip()
        telefono = self.edit_telefono.get().strip()
        os_paciente = self.edit_os.get().strip()
        obs = self.edit_obs.get("1.0", "end-1c").strip()
        dni = self.current_paciente[0]
        
        if not nombre:
            messagebox.showerror("Error", "El campo 'Nombre y Apellido' es obligatorio.")
            return
            
        if fecha:
            if not validar_fecha(fecha):
                messagebox.showerror("Error", "La fecha de nacimiento debe tener el formato DD/MM/AAAA y ser una fecha válida.")
                return
                
        self.app.cursor.execute("""
            UPDATE pacientes 
            SET nombre_apellido = ?, fecha_nacimiento = ?, telefono = ?, obra_social = ?, observaciones = ?
            WHERE dni = ?
        """, (nombre, fecha, telefono, os_paciente, obs, dni))
        self.app.conn.commit()
        
        messagebox.showinfo("Éxito", "La ficha del paciente ha sido actualizada correctamente.")
        
        # Guardar en cache local y volver a modo vista
        self.current_paciente = (dni, nombre, fecha, telefono, os_paciente, obs)
        self.is_editing = False
        self.render_ficha()
        
    def eliminar_paciente(self):
        dni = self.current_paciente[0]
        nombre = self.current_paciente[1]
        
        confirm = messagebox.askyesno("Confirmar Eliminación", f"¿Está seguro de que desea eliminar permanentemente al paciente {nombre}?\nEsta acción no se puede deshacer.")
        if confirm:
            self.app.cursor.execute("DELETE FROM pacientes WHERE dni = ?", (dni,))
            self.app.conn.commit()
            messagebox.showinfo("Eliminado", f"El paciente {nombre} ha sido eliminado correctamente.")
            self.current_paciente = None
            if self.patient_card:
                self.patient_card.destroy()
            self.entry_busqueda_dni.delete(0, "end")
            self.empty_label.grid(row=0, column=0, pady=120)

    def cerrar_ficha(self):
        self.current_paciente = None
        if self.patient_card:
            self.patient_card.destroy()
        self.entry_busqueda_dni.delete(0, "end")
        self.empty_label.grid(row=0, column=0, pady=120)


# =====================================================================
# VISTA: LISTADO COMPLETO DE PACIENTES
# =====================================================================
class ListadoFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)  # Barra de filtro
        self.grid_rowconfigure(1, weight=1)  # Contenedor de lista
        
        # --- 1. BARRA DE FILTRADO ---
        self.filter_bar = ctk.CTkFrame(self, fg_color=("#ffffff", "#1e293b"), corner_radius=16, border_width=1, border_color=("#e2e8f0", "#334155"))
        self.filter_bar.grid(row=0, column=0, padx=20, pady=12, sticky="ew")
        self.filter_bar.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(self.filter_bar, text="🔍 Filtrar Paciente:", font=ctk.CTkFont(weight="bold", size=15)).grid(row=0, column=0, padx=(25, 10), pady=15)
        
        self.entry_filtro = ctk.CTkEntry(self.filter_bar, height=42, font=ctk.CTkFont(size=15), placeholder_text="Filtrar por Nombre o DNI...")
        self.entry_filtro.grid(row=0, column=1, padx=(0, 25), pady=15, sticky="ew")
        self.entry_filtro.bind("<KeyRelease>", lambda e: self.filtrar_pacientes())
        
        # --- 2. CONTENEDOR DE LA TABLA ---
        self.table_container = ctk.CTkFrame(self, fg_color=("#ffffff", "#1e293b"), corner_radius=20, border_width=1, border_color=("#e2e8f0", "#334155"))
        self.table_container.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.table_container.grid_columnconfigure(0, weight=1)
        self.table_container.grid_rowconfigure(1, weight=1)
        
        # Fila de Encabezados (Header)
        self.header_frame = ctk.CTkFrame(self.table_container, fg_color=("#f1f5f9", "#334155"), corner_radius=0, height=50)
        self.header_frame.grid(row=0, column=0, sticky="ew")
        self.header_frame.grid_columnconfigure((0, 1, 2), weight=2)
        self.header_frame.grid_columnconfigure(3, weight=1)
        
        ctk.CTkLabel(self.header_frame, text="Nombre y Apellido", font=ctk.CTkFont(weight="bold", size=15)).grid(row=0, column=0, padx=25, pady=12, sticky="w")
        ctk.CTkLabel(self.header_frame, text="DNI", font=ctk.CTkFont(weight="bold", size=15)).grid(row=0, column=1, padx=25, pady=12, sticky="w")
        ctk.CTkLabel(self.header_frame, text="Obra Social", font=ctk.CTkFont(weight="bold", size=15)).grid(row=0, column=2, padx=25, pady=12, sticky="w")
        ctk.CTkLabel(self.header_frame, text="Acción", font=ctk.CTkFont(weight="bold", size=15)).grid(row=0, column=3, padx=25, pady=12, sticky="w")
        
        # Contenedor de filas con Scroll
        self.scroll_frame = ctk.CTkScrollableFrame(self.table_container, fg_color="transparent", corner_radius=0)
        self.scroll_frame.grid(row=1, column=0, sticky="nsew")
        self.scroll_frame.grid_columnconfigure((0, 1, 2), weight=2)
        self.scroll_frame.grid_columnconfigure(3, weight=1)
        
    def refresh(self):
        self.entry_filtro.delete(0, "end")
        self.cargar_datos("SELECT nombre_apellido, dni, obra_social FROM pacientes ORDER BY nombre_apellido ASC")
        
    def cargar_datos(self, query, params=()):
        # Limpiar filas previas
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
            
        self.app.cursor.execute(query, params)
        pacientes = self.app.cursor.fetchall()
        
        if not pacientes:
            ctk.CTkLabel(
                self.scroll_frame, 
                text="No hay pacientes registrados que coincidan con la búsqueda.", 
                font=ctk.CTkFont(size=16, slant="italic"), 
                text_color="gray"
            ).grid(row=0, column=0, columnspan=4, pady=50)
            return
            
        for idx, (name, dni, os_name) in enumerate(pacientes):
            r = idx
            
            # Crear frame contenedor de fila con bordes redondeados y alternancia de fondo
            row_frame = ctk.CTkFrame(self.scroll_frame, height=50, corner_radius=8)
            row_frame.grid(row=r, column=0, columnspan=4, sticky="ew", pady=4, padx=5)
            row_frame.grid_columnconfigure((0, 1, 2), weight=2)
            row_frame.grid_columnconfigure(3, weight=1)
            
            bg_row = ("#f8fafc", "#1e293b") if idx % 2 == 0 else "transparent"
            row_frame.configure(fg_color=bg_row)
            
            ctk.CTkLabel(row_frame, text=name, font=ctk.CTkFont(size=15)).grid(row=0, column=0, padx=20, pady=10, sticky="w")
            ctk.CTkLabel(row_frame, text=dni, font=ctk.CTkFont(size=15)).grid(row=0, column=1, padx=20, pady=10, sticky="w")
            ctk.CTkLabel(row_frame, text=os_name if os_name else "Particular", font=ctk.CTkFont(size=15)).grid(row=0, column=2, padx=20, pady=10, sticky="w")
            
            btn_ver = ctk.CTkButton(
                row_frame, 
                text="📂 Ver Ficha", 
                width=120, 
                height=34, 
                fg_color=("#475569", "#475569"), 
                hover_color=("#334155", "#334155"), 
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda d=dni: self.ver_ficha_paciente(d)
            )
            btn_ver.grid(row=0, column=3, padx=20, pady=8, sticky="w")
            
    def filtrar_pacientes(self):
        filtro = self.entry_filtro.get().strip()
        if not filtro:
            self.cargar_datos("SELECT nombre_apellido, dni, obra_social FROM pacientes ORDER BY nombre_apellido ASC")
            return
            
        query = "SELECT nombre_apellido, dni, obra_social FROM pacientes WHERE nombre_apellido LIKE ? OR dni LIKE ? ORDER BY nombre_apellido ASC"
        self.cargar_datos(query, (f"%{filtro}%", f"%{filtro}%"))
        
    def ver_ficha_paciente(self, dni):
        # Transiciona a la vista Buscar y pre-carga la ficha
        self.app.show_frame("buscar")
        self.app.frames["buscar"].buscar_paciente(dni)


# =====================================================================
# CLASE PRINCIPAL: SISTEMA DE PACIENTES
# =====================================================================
class SistemaPacientes(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Sistema Local de Registro de Pacientes")
        
        # Color de fondo general de la aplicación
        self.configure(fg_color=("#f1f5f9", "#0f172a"))
        
        # Iniciar por defecto en pantalla completa
        self.is_fullscreen = True
        self.attributes("-fullscreen", self.is_fullscreen)
        
        # Enlazar teclas rápidas
        self.bind("<F11>", self.toggle_fullscreen)
        self.bind("<Escape>", self.exit_fullscreen)
        
        # Inicializar Base de Datos SQLite
        self.init_db()
        
        # Configurar la cuadrícula del contenedor principal de la app
        self.grid_columnconfigure(0, weight=0)  # Panel Lateral (Sidebar)
        self.grid_columnconfigure(1, weight=1)  # Contenido principal
        self.grid_rowconfigure(0, weight=0)     # Cabecera (Header)
        self.grid_rowconfigure(1, weight=1)     # Workspace
        
        # --- 1. SIDEBAR (Panel Lateral Izquierdo) ---
        self.sidebar = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=("#e2e8f0", "#1e293b"))
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar.pack_propagate(False)  # Mantiene el ancho fijo a 260px
        
        # Título / Logo
        self.logo_label = ctk.CTkLabel(self.sidebar, text="Historias Clínicas", font=ctk.CTkFont(size=22, weight="bold"))
        self.logo_label.pack(pady=(35, 25), padx=25, anchor="w")
        
        # Divisor visual sutil
        self.divider = ctk.CTkFrame(self.sidebar, height=2, fg_color=("#cbd5e1", "#334155"))
        self.divider.pack(fill="x", padx=25, pady=(0, 25))
        
        # Botones de Navegación Lateral
        self.nav_buttons = {}
        nav_items = [
            ("dashboard", "Panel General"),
            ("registrar", "Registrar Paciente"),
            ("buscar", "Buscar Paciente"),
            ("listado", "Listado Completo")
        ]
        
        for name, label in nav_items:
            btn = ctk.CTkButton(
                self.sidebar, 
                text=label, 
                height=42, 
                anchor="w",
                fg_color="transparent", 
                text_color=("#475569", "#94a3b8"),
                hover_color=("#cbd5e1", "#334155"),
                font=ctk.CTkFont(size=14, weight="bold"),
                command=lambda n=name: self.show_frame(n)
            )
            btn.pack(fill="x", padx=15, pady=6)
            self.nav_buttons[name] = btn
            
        # Switch de Modo Claro/Oscuro en la parte inferior del Sidebar
        self.theme_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.theme_frame.pack(side="bottom", fill="x", padx=25, pady=35)
        
        self.theme_switch = ctk.CTkSwitch(
            self.theme_frame, 
            text="Modo Oscuro", 
            command=self.toggle_theme,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.theme_switch.pack(anchor="w")
        
        # Establece el interruptor según el tema inicial
        if ctk.get_appearance_mode() == "Dark":
            self.theme_switch.select()
        else:
            self.theme_switch.deselect()
            
        # --- 2. CABECERA (Header Superior) ---
        self.header_frame = ctk.CTkFrame(self, height=75, corner_radius=0, fg_color="transparent")
        self.header_frame.grid(row=0, column=1, sticky="ew")
        self.header_frame.pack_propagate(False)  # Alto fijo a 75px
        
        # Título dinámico de sección
        self.header_title = ctk.CTkLabel(self.header_frame, text="Panel General", font=ctk.CTkFont(size=24, weight="bold"))
        self.header_title.pack(side="left", padx=30, pady=20)
        
        # Botones de control del sistema (Pantalla Completa y Salir)
        self.header_controls = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.header_controls.pack(side="right", padx=30, pady=20)
        
        self.btn_fs = ctk.CTkButton(
            self.header_controls, 
            text="🗖 Restaurar Ventana", 
            width=160, 
            height=34,
            fg_color=("#cbd5e1", "#475569"), 
            hover_color=("#94a3b8", "#334155"), 
            text_color=("#0f172a", "#f8fafc"),
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.toggle_fullscreen
        )
        self.btn_fs.pack(side="left", padx=6)
        
        self.btn_close = ctk.CTkButton(
            self.header_controls, 
            text="❌ Salir", 
            width=90, 
            height=34,
            fg_color=("#fca5a5", "#7f1d1d"), 
            hover_color=("#f87171", "#991b1b"), 
            text_color=("#7f1d1d", "#fca5a5"),
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self.safe_close
        )
        self.btn_close.pack(side="left", padx=6)
        
        # --- 3. CONTENEDOR PRINCIPAL DE TRABAJO (Workspace) ---
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.grid(row=1, column=1, sticky="nsew", padx=30, pady=(0, 30))
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)
        
        # Instanciar frames de contenido
        self.frames = {}
        self.frames["dashboard"] = DashboardFrame(self.main_container, self)
        self.frames["registrar"] = RegistrarFrame(self.main_container, self)
        self.frames["buscar"] = BuscarFrame(self.main_container, self)
        self.frames["listado"] = ListadoFrame(self.main_container, self)
        
        # Mostrar el Dashboard como inicio por defecto
        self.show_frame("dashboard")
        
    def init_db(self):
        """Crea la base de datos local y la tabla si no existen."""
        self.conn = sqlite3.connect("pacientes.db", check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS pacientes (
                dni TEXT PRIMARY KEY,
                nombre_apellido TEXT NOT NULL,
                fecha_nacimiento TEXT,
                telefono TEXT,
                obra_social TEXT,
                observaciones TEXT
            )
        """)
        # Agregar columnas si no existen (soporte para DB existente)
        try:
            self.cursor.execute("ALTER TABLE pacientes ADD COLUMN telefono TEXT")
        except sqlite3.OperationalError:
            pass
        self.conn.commit()
        
    def show_frame(self, frame_name):
        """Alterna el frame visible en el área de contenido principal."""
        for frame in self.frames.values():
            frame.grid_remove()
            
        self.frames[frame_name].grid(row=0, column=0, sticky="nsew")
        
        # Actualiza el estilo del menú lateral (resalta el botón seleccionado)
        for name, btn in self.nav_buttons.items():
            if name == frame_name:
                btn.configure(fg_color=("#4f46e5", "#6366f1"), text_color="white")
            else:
                btn.configure(fg_color="transparent", text_color=("#475569", "#94a3b8"))
                
        # Actualiza el título del Header según la sección activa
        titles = {
            "dashboard": "Panel General",
            "registrar": "Registrar Nuevo Paciente",
            "buscar": "Búsqueda y Ficha de Pacientes",
            "listado": "Listado General de Pacientes"
        }
        self.header_title.configure(text=titles.get(frame_name, ""))
        
        # Refresca la información del frame si corresponde
        if hasattr(self.frames[frame_name], "refresh"):
            self.frames[frame_name].refresh()
            
    def toggle_theme(self):
        """Alterna el modo de apariencia entre Claro y Oscuro."""
        if self.theme_switch.get() == 1:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")
            
    def toggle_fullscreen(self, event=None):
        """Alterna el estado de pantalla completa de la ventana."""
        self.is_fullscreen = not self.is_fullscreen
        self.attributes("-fullscreen", self.is_fullscreen)
        if self.is_fullscreen:
            self.btn_fs.configure(text="🗖 Restaurar Ventana")
        else:
            self.btn_fs.configure(text="🗖 Pantalla Completa")
            # Restablece a dimensiones de ventana por defecto y la centra de forma simple
            self.geometry("1200x800")
            
    def exit_fullscreen(self, event=None):
        """Sale del modo pantalla completa al pulsar Escape."""
        if self.is_fullscreen:
            self.toggle_fullscreen()
            
    def safe_close(self):
        """Cierra de forma segura las conexiones y la ventana de la app."""
        self.conn.close()
        self.destroy()

if __name__ == "__main__":
    app = SistemaPacientes()
    app.mainloop()
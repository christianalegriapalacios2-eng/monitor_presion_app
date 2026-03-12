import streamlit as st
import random
import time
from datetime import datetime
import pandas as pd

# --- Configuración de la página ---
st.set_page_config(page_title="Monitor de Presión Arterial Profesional", layout="wide")

# --- Banner superior tipo hospital ---
st.markdown(
    """
    <div style='background-color: #0099ff; padding: 10px; text-align: center; border-radius: 10px'>
        <h2 style='color: white;'>🏥 Monitor de Presión Arterial - Simulación Avanzada</h2>
    </div>
    """,
    unsafe_allow_html=True
)

# --- Logo médico decorativo ---
st.image(
    "https://upload.wikimedia.org/wikipedia/commons/4/4e/Heartbeat_icon.png",
    caption="Simulación médica",
    width=80
)

# --- Sidebar para información del paciente ---
st.sidebar.header("Información del paciente")
nombre = st.sidebar.text_input("Nombre")
edad = st.sidebar.number_input("Edad", 10, 100, 30)
sexo = st.sidebar.selectbox("Sexo", ["Masculino", "Femenino"])
peso = st.sidebar.number_input("Peso (kg)", 30, 200, 70)
estatura = st.sidebar.number_input("Estatura (cm)", 100, 250, 170)
antecedentes = st.sidebar.text_area("Antecedentes familiares (opcional)")
ubicacion = st.sidebar.text_input("Ciudad/Estado")
estilo_vida = st.sidebar.selectbox("Estilo de vida", ["Activo", "Sedentario", "Fumador", "Mixto"])

# --- Cálculo de IMC ---
altura_m = estatura / 100
imc = round(peso / (altura_m ** 2), 1)
if imc < 18.5:
    imc_cat = "Bajo peso"
elif imc < 25:
    imc_cat = "Normal"
elif imc < 30:
    imc_cat = "Sobrepeso"
else:
    imc_cat = "Obesidad"

st.sidebar.markdown(f"*IMC:* {imc} ({imc_cat})")

# --- Inicializar variables de sesión ---
if "running" not in st.session_state:
    st.session_state.running = False
if "historial_completo" not in st.session_state:
    st.session_state.historial_completo = []

# --- Variables de control de simulación ---
intervalo_grafica = 5
contador_lecturas = 0

# --- Función para presión atmosférica simulada ---
def presion_atmosferica(ciudad):
    ciudades_altas = ["Ciudad de México", "Bogotá", "Quito", "La Paz"]
    if ciudad in ciudades_altas:
        return random.randint(970, 990)
    else:
        return random.randint(1010, 1025)

# --- Botones de control ---
col_inicio, col_pausa = st.columns(2)
with col_inicio:
    if st.button("Iniciar"):
        st.session_state.running = True
with col_pausa:
    if st.button("Pausar"):
        st.session_state.running = False

# --- Placeholders para gráficos y alertas ---
placeholder = st.empty()
grafica_placeholder = st.empty()
alertas_placeholder = st.empty()

# --- Simulación ---
while st.session_state.running:
    sistolica = random.randint(110, 140)
    diastolica = random.randint(70, 95)
    pulso = random.randint(60, 100)
    fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    presion = presion_atmosferica(ubicacion)
    
    riesgo = 0.03*edad + 0.02*sistolica + 0.015*diastolica + 0.01*pulso
    indice = riesgo / 10
    
    st.session_state.historial_completo.append({
        "fecha_hora": fecha_hora,
        "sistolica": sistolica,
        "diastolica": diastolica,
        "pulso": pulso,
        "presion_atm": presion,
        "riesgo": round(indice,2)
    })
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.subheader("💓 Sistólica")
        st.write(f"{sistolica} mmHg")
    with col2:
        st.subheader("🫀 Diastólica")
        st.write(f"{diastolica} mmHg")
    with col3:
        st.subheader("🩺 Pulso")
        st.write(f"{pulso} bpm")
    
    if indice < 3:
        st.success(f"Riesgo bajo (Índice: {round(indice,2)})")
    elif indice < 6:
        st.warning(f"Riesgo moderado (Índice: {round(indice,2)})")
    else:
        st.error(f"Riesgo alto (Índice: {round(indice,2)})")
    
    st.write(f"Edad estimada de posible enfermedad: {int(edad + 25*indice)} años")
    
    # --- Alertas ---
    alertas = []
    ultimas = st.session_state.historial_completo[-3:]
    if any(x["sistolica"] > 150 for x in ultimas):
        alertas.append("⚠️ Hipertensión temporal detectada")
    if any(x["sistolica"] < 90 for x in ultimas):
        alertas.append("⚠️ Presión baja detectada")
    if any(x["pulso"] < 50 for x in ultimas):
        alertas.append("⚠️ Ritmo cardíaco lento detectado")
    if any(x["pulso"] > 100 for x in ultimas):
        alertas.append("⚠️ Ritmo cardíaco alto detectado")
    if indice > 6:
        alertas.append("⚠️ Riesgo cardiovascular alto")
    alertas_placeholder.write(alertas)
    
    contador_lecturas += 1
    if contador_lecturas % intervalo_grafica == 0:
        grafica_placeholder.line_chart({
            'Sistólica': [x["sistolica"] for x in st.session_state.historial_completo],
            'Diastólica': [x["diastolica"] for x in st.session_state.historial_completo],
            'Pulso': [x["pulso"] for x in st.session_state.historial_completo]
        })
    
    placeholder.text("Simulación en curso...")
    time.sleep(1)

# --- Resumen final ---
if not st.session_state.running and st.session_state.historial_completo:
    st.subheader(f"📊 Resumen de la sesión para {nombre}")
    df_historial = pd.DataFrame(st.session_state.historial_completo)
    st.write(f"Edad: {edad}, Sexo: {sexo}, Ubicación: {ubicacion}")
    st.write(f"Peso: {peso} kg, Estatura: {estatura} cm, IMC: {imc} ({imc_cat})")
    st.write(f"Antecedentes familiares: {antecedentes}")
    st.write(f"Estilo de vida: {estilo_vida}")
    st.write(f"Lecturas totales: {len(df_historial)}")
    
    riesgo_final = df_historial['riesgo'].mean()
    st.write(f"Riesgo promedio final: {round(riesgo_final,2)}")
    st.dataframe(df_historial)
    
    csv = df_historial.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Descargar historial CSV",
        data=csv,
        file_name='historial_presion.csv',
        mime='text/csv'
    )
    
    # --- Recomendaciones generales ---
    st.subheader("✅ Recomendaciones generales")
    if riesgo_final < 3:
        st.success("Riesgo bajo: Mantener hábitos saludables, alimentación balanceada y ejercicio regular.")
    elif riesgo_final < 6:
        st.warning("Riesgo moderado: Vigila tu presión regularmente, reduce estrés, mantén dieta baja en sodio y actividad física.")
    else:
        st.error("Riesgo alto: Consulta con un especialista, controla tu presión y pulso, evita alimentos altos en grasa y sal, y realiza chequeos periódicos.")
    
    # --- Recomendaciones según última lectura ---
    ultima = st.session_state.historial_completo[-1]
    st.subheader("💡 Recomendaciones según última lectura")
    if ultima["sistolica"] < 90:
        st.info("Presión sistólica baja: Mantente hidratado y evita cambios bruscos de posición.")
    elif ultima["sistolica"] > 140:
        st.warning("Presión sistólica alta: Reduce sal, estrés, y consulta a tu médico si persiste.")
    
    if ultima["pulso"] < 60:
        st.info("Pulso bajo: Revisa si hay fatiga o mareos.")
    elif ultima["pulso"] > 100:
        st.warning("Pulso alto: Controla estrés, evita esfuerzo intenso y consulta especialista si persiste.")
    
    # --- Créditos ---
    st.markdown(
        """
        ---
        📝 Desarrollado por: Christian Alegría  
        💡 Esta es una simulación educativa de presión arterial con IMC
        """
    )
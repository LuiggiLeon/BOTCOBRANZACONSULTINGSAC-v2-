import streamlit as st
import pandas as pd
from datetime import datetime, date
import os

# Configuración
SUPERVISOR_USER = "admin"
SUPERVISOR_PASS = "consulting2025"

@st.cache_data
def cargar_datos():
    df = pd.read_excel("clientes_cobranza.xlsx", dtype=str)
    df = df.fillna("")
    return df

def registrar_log(dni, nombre, accion):
    with open("historial_log.txt", "a", encoding="utf-8") as log:
        log.write(f"{datetime.now().isoformat()} - DNI: {dni} - {nombre} - Acción: {accion}\n")

def agendar_pago(dni, nombre, fecha):
    with open("agenda_pagos.xlsx", "a", encoding="utf-8") as f:
        f.write(f"{dni},{nombre},{fecha}\n")

df = cargar_datos()
st.set_page_config(page_title="Bot de Cobranza", layout="centered")
st.title("🤖 Bot de Cobranza - CONSULTING SAC")

# Sección de Supervisor protegida
if st.sidebar.checkbox("👨‍💼 Modo supervisor"):
    usuario = st.sidebar.text_input("Usuario", type="default")
    clave = st.sidebar.text_input("Contraseña", type="password")
    if usuario == SUPERVISOR_USER and clave == SUPERVISOR_PASS:
        st.subheader("📊 Panel Supervisor")
        st.markdown("### Historial de acciones:")
        if os.path.exists("historial_log.txt"):
            with open("historial_log.txt", "r", encoding="utf-8") as f:
                st.text(f.read())
        else:
            st.info("Aún no hay historial registrado.")

        st.markdown("### Pagos Agendados:")
        if os.path.exists("agenda_pagos.xlsx"):
            df_agenda = pd.read_csv("agenda_pagos.xlsx", names=["DNI", "Nombre", "Fecha"])
            st.dataframe(df_agenda)
        else:
            st.info("Aún no hay pagos agendados.")
        st.stop()
    else:
        st.warning("⚠️ Acceso denegado al panel de supervisor.")
        st.stop()

# Sección Cliente
dni = st.text_input("Ingrese su DNI:")
if dni:
    cliente = df[df["DNI"] == dni]
    if cliente.empty:
        st.warning("DNI no encontrado. Verifique e intente nuevamente.")
    else:
        datos = cliente.iloc[0]
        st.success(f"👋 ¡Hola {datos['TITULAR']}! Soy el bot de CONSULTING SAC.")

        # Recordatorio de vencimiento
        hoy = date.today()
        try:
            fecha_vcto = datetime.strptime(datos['F.VCTO'], "%Y-%m-%d").date()
            if fecha_vcto == hoy:
                st.warning("⚠️ ¡Su deuda vence HOY!")
            elif fecha_vcto == hoy.replace(day=hoy.day + 1):
                st.info("📆 Su deuda vence MAÑANA.")
        except:
            pass

        # Menú de opciones
        opcion = st.radio("¿Cómo te puedo ayudar?", [
            "Ver deuda",
            "Fecha de deuda",
            "Fecha de inicio del préstamo",
            "Cómo pagar",
            "Comunicar con asesor",
            "Agendar fecha de pago"
        ])

        if opcion == "Ver deuda":
            st.info(f"💰 Su deuda es de S/ {datos['SALDO F.']}")
            registrar_log(dni, datos['TITULAR'], "Ver deuda")

        elif opcion == "Fecha de deuda":
            st.info(f"📅 La fecha de su deuda es {datos['F.VCTO']}")
            registrar_log(dni, datos['TITULAR'], "Fecha de deuda")

        elif opcion == "Fecha de inicio del préstamo":
            st.info(f"📆 Su préstamo inició el {datos['F.TRX']}")
            registrar_log(dni, datos['TITULAR'], "Fecha inicio préstamo")

        elif opcion == "Cómo pagar":
            st.info(f"💳 Su deuda es de S/ {datos['SALDO F.']}")
            st.info(f"🔢 Su código de pago es: {datos['COD RECAUDO']}")
            st.info("💼 Puede pagar por Yape, BCP o Agente BCP.")
            registrar_log(dni, datos['TITULAR'], "Cómo pagar")

        elif opcion == "Comunicar con asesor":
            st.info("📞 Comuníquese con un asesor al 937 867 790.")
            registrar_log(dni, datos['TITULAR'], "Comunicar con asesor")

        elif opcion == "Agendar fecha de pago":
            fecha = st.date_input("Seleccione una fecha de pago:")
            if st.button("📆 Agendar"):
                agendar_pago(dni, datos['TITULAR'], fecha)
                st.success(f"✅ Fecha {fecha} agendada correctamente.")
                registrar_log(dni, datos['TITULAR'], f"Agendó pago para {fecha}")

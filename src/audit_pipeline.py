import pandas as pd
import sqlite3
import os

def run_audit_pipeline():
    print("Iniciando el Pipeline de Auditoría de Portafolio...")

    # 1. LEER LOS DATOS CRUDOS (Simulando la ingesta)
    print("-> Leyendo datos origen (CSVs)...")
    df_snapshot = pd.read_csv('data/collections_snapshot.csv')
    df_transactions = pd.read_csv('data/core_banking_transactions.csv')

    # 2. CREAR BASE DE DATOS EN MEMORIA (Simulando Databricks/BigQuery)
    # Esto vive solo en la RAM mientras corre el script
    conn = sqlite3.connect(':memory:')
    
    # Subimos los dataframes a nuestra base de datos temporal
    df_snapshot.to_sql('collections_snapshot', conn, index=False)
    df_transactions.to_sql('core_banking_transactions', conn, index=False)

    # 3. EL MOTOR DE REGLAS (Nuestro SQL)
    print("-> Ejecutando validaciones de Data Quality y Reglas de Negocio...")
    
    audit_query = """
    WITH pagos_post_corte AS (
        -- Sumamos los pagos hechos después de la fecha de corte (2026-05-10)
        SELECT 
            account_id,
            SUM(payment_amount) as total_pagado_reciente
        FROM core_banking_transactions
        WHERE transaction_date > '2026-05-10'
        GROUP BY account_id
    ),
    
    auditoria_base AS (
        -- Cruzamos la foto del portafolio con los pagos recientes
        SELECT 
            c.account_id,
            c.collection_status,
            c.debt_amount,
            COALESCE(p.total_pagado_reciente, 0) as total_pagado_reciente
        FROM collections_snapshot c
        LEFT JOIN pagos_post_corte p ON c.account_id = p.account_id
    ),
    
    motor_de_reglas AS (
        -- Etiquetamos cada registro según nuestros guardrails
        SELECT 
            *,
            CASE 
                WHEN debt_amount < 1000 THEN 'FAIL: Anomalía de Saldo Mínimo/Cero'
                WHEN total_pagado_reciente >= debt_amount THEN 'FAIL: Deuda saldada en gap de tiempo'
                ELSE 'PASS: Válido para Vendor'
            END as data_quality_status
        FROM auditoria_base
    )
    
    -- Extraemos únicamente las excepciones (los errores) para el equipo de Operaciones
    SELECT * FROM motor_de_reglas 
    WHERE data_quality_status LIKE 'FAIL%';
    """

    # 4. EJECUTAR EL QUERY Y GUARDAR EL REPORTE
    print("-> Generando reporte de excepciones...")
    df_exceptions = pd.read_sql_query(audit_query, conn)
    
    # Guardamos el resultado en la carpeta data
    output_path = 'data/audit_exceptions_report.csv'
    df_exceptions.to_csv(output_path, index=False)
    
    print(f"✅ Pipeline finalizado. Se encontraron {len(df_exceptions)} cuentas con errores estructurales.")
    print(f"-> Reporte guardado en: {output_path}")

    # Cerramos la conexión para liberar la memoria RAM
    conn.close()

if __name__ == "__main__":
    run_audit_pipeline()
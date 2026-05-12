import pandas as pd
import numpy as np
from faker import Faker
import random
import os
from datetime import datetime, timedelta

# Inicializamos Faker con contexto colombiano para mayor realismo en los IDs
fake = Faker('es_CO')

# Parámetros del modelo de negocio
NUM_ACCOUNTS = 2000
CUT_OFF_DATE = datetime(2026, 5, 10)
BUG_RATE = 0.05  # 5% de anomalías (100 cuentas problemáticas)

def generate_synthetic_data():
    print("Iniciando la fábrica de datos sintéticos...")
    
    # 1. GENERAR EL UNIVERSO DE CUENTAS
    accounts = [fake.unique.random_number(digits=8, fix_len=True) for _ in range(NUM_ACCOUNTS)]
    
    # 2. CONSTRUIR LA FOTO DEL PORTAFOLIO (collections_snapshot)
    snapshot_data = []
    for acc in accounts:
        # Asignamos deudas realistas (entre 50k y 5M COP)
        debt = round(random.uniform(50000, 5000000), 0)
        snapshot_data.append({
            'account_id': f"ACC-{acc}",
            'cut_off_date': CUT_OFF_DATE.strftime('%Y-%m-%d'),
            'collection_status': 'OPEN',
            'debt_amount': debt
        })
    
    df_snapshot = pd.DataFrame(snapshot_data)

    # --- INYECCIÓN DE ANOMALÍAS (Bugs de negocio) ---
    print(f"Inyectando anomalías estructurales (Target: {BUG_RATE*100}% del portafolio)...")
    
    # Seleccionamos aleatoriamente el 5% de las cuentas para arruinarlas intencionalmente
    buggy_indices = df_snapshot.sample(frac=BUG_RATE, random_state=42).index
    
    # Dividimos los bugs en dos grupos
    mid_point = len(buggy_indices) // 2
    bug_group_1_indices = buggy_indices[:mid_point]  # Para el Bug de Integridad (Saldo 0)
    bug_group_2_indices = buggy_indices[mid_point:]  # Para el Bug de Latencia (Pagos tardíos)

    # Aplicar Bug 1: Deuda menor a 1000 o cero (Error de origen ETL)
    df_snapshot.loc[bug_group_1_indices, 'debt_amount'] = [random.choice([0, 500, 999]) for _ in range(len(bug_group_1_indices))]
    
    # 3. CONSTRUIR EL CORE BANCARIO DE TRANSACCIONES (core_banking_transactions)
    transactions_data = []
    
    # Generamos pagos normales (antes de la fecha de corte)
    # Solo un 30% de la gente normal hace pagos parciales
    normal_accounts = df_snapshot.drop(buggy_indices)
    for _, row in normal_accounts.sample(frac=0.3).iterrows():
        transactions_data.append({
            'transaction_id': f"TRX-{fake.unique.random_number(digits=10)}",
            'account_id': row['account_id'],
            'transaction_date': (CUT_OFF_DATE - timedelta(days=random.randint(1, 15))).strftime('%Y-%m-%d'),
            'payment_amount': round(row['debt_amount'] * random.uniform(0.1, 0.5), 0) # Pagos parciales
        })

    # Aplicar Bug 2: El Gap de Tiempo (Race Condition)
    # Estos clientes pagan el 100% de su deuda DESPUÉS de la fecha de corte
    for idx in bug_group_2_indices:
        row = df_snapshot.loc[idx]
        transactions_data.append({
            'transaction_id': f"TRX-{fake.unique.random_number(digits=10)}",
            'account_id': row['account_id'],
            'transaction_date': (CUT_OFF_DATE + timedelta(days=random.randint(1, 3))).strftime('%Y-%m-%d'),
            'payment_amount': row['debt_amount'] # Pagan TODO
        })

    df_transactions = pd.DataFrame(transactions_data)

    # 4. GUARDAR LOS RESULTADOS
    # Aseguramos que la carpeta data exista
    os.makedirs('../data', exist_ok=True)
    
    # Guardamos asumiendo que ejecutamos desde la raíz del proyecto
    df_snapshot.to_csv('data/collections_snapshot.csv', index=False)
    df_transactions.to_csv('data/core_banking_transactions.csv', index=False)
    
    print("✅ Generación exitosa.")
    print(f"-> collections_snapshot.csv creado con {len(df_snapshot)} registros.")
    print(f"-> core_banking_transactions.csv creado con {len(df_transactions)} registros.")

if __name__ == "__main__":
    generate_synthetic_data()
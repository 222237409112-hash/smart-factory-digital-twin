

import os
import time
import random
import psycopg2

def connect_db():
    while True:
        try:
            connection = psycopg2.connect(
                host=os.getenv("DB_HOST", "database"),
                database=os.getenv("DB_NAME", "factory"),
                user=os.getenv("DB_USER", "admin"),
                password=os.getenv("DB_PASSWORD", "factory123")
            )
            print("Connexion PostgreSQL réussie !")
            return connection

        except psycopg2.OperationalError as error:
            print("Attente de PostgreSQL :", error)
            time.sleep(3)

conn = connect_db()
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS sensor_data (
    id SERIAL PRIMARY KEY,
    machine_id VARCHAR(20),
    temperature FLOAT,
    vibration FLOAT,
    speed FLOAT,
    anomaly BOOLEAN,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()

print("Smart Factory Simulator démarré !")

try:
    while True:
        for machine in ["M1", "M2", "M3"]:

            temperature = random.uniform(40, 75)
            vibration = random.uniform(0.1, 4)
            speed = random.uniform(1000, 1800)

            # Génération artificielle d'une anomalie
            if random.random() < 0.10:
                temperature = random.uniform(90, 110)
                vibration = random.uniform(6, 10)

            anomaly = temperature > 85 or vibration > 5

            cursor.execute("""
                INSERT INTO sensor_data
                (machine_id, temperature, vibration, speed, anomaly)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                machine,
                temperature,
                vibration,
                speed,
                anomaly
            ))

            conn.commit()

            print(
                f"{machine} | "
                f"Température: {temperature:.2f} | "
                f"Vibration: {vibration:.2f} | "
                f"Vitesse: {speed:.2f} | "
                f"Anomalie: {anomaly}"
            )

        time.sleep(3)

except KeyboardInterrupt:
    print("Arrêt du simulateur.")

finally:
    cursor.close()
    conn.close()

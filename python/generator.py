import os, random, time
from datetime import datetime
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

conn = mysql.connector.connect(
    host="localhost", user="root",
    password=os.getenv("DB_PASSWORD"), database="upi_monitor"
)
cur = conn.cursor()

# bank: failure probability (simulated)
banks = {"SBI": 0.08, "HDFC": 0.03, "ICICI": 0.04, "Axis": 0.05, "Canara": 0.06}
cities = ["Bengaluru", "Hyderabad", "Chennai", "Mumbai", "Anantapur"]
categories = ["Food", "Grocery", "Travel", "Recharge", "Shopping"]

sql = """INSERT INTO transactions
(txn_time, bank, city, category, amount, status)
VALUES (%s, %s, %s, %s, %s, %s)"""

print("Generator started. Stop: Ctrl+C")
while True:
    bank = random.choice(list(banks))

    fail_prob = banks[bank]
    if bank == "SBI" and datetime.now().minute % 10 < 3:
        fail_prob = 0.60   # simulated outage
    status = "FAILED" if random.random() < fail_prob else "SUCCESS"

    row = (datetime.now(), bank, random.choice(cities),
           random.choice(categories),
           round(random.lognormvariate(6, 1), 2), status)
    cur.execute(sql, row)
    conn.commit()
    print(row[1], row[4], status)
    time.sleep(1)
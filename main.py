from fastapi import FastAPI
import requests

app = FastAPI(title="FraudLens API")

# ==============================
# CONFIG (UPDATE THESE)
# ==============================
TIGERGRAPH_URL = "http://localhost:9000"   # replace later
GRAPH_NAME = "FraudLens"
API_TOKEN = "YOUR_TOKEN_HERE"


# ==============================
# HOME ROUTE
# ==============================
@app.get("/")
def home():
    return {"message": "FraudLens API running 🚀"}


# ==============================
# FETCH ACCOUNT GRAPH FROM TIGERGRAPH
# ==============================
def fetch_account_graph():
    try:
        url = f"{TIGERGRAPH_URL}/query/{GRAPH_NAME}/getAccountNetwork"
        headers = {
            "Authorization": f"Bearer {API_TOKEN}"
        }

        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            data = response.json()

            nodes = set()
            edges = []

            for res in data.get("results", []):
                for edge in res.get("edges", []):
                    src = edge["from_id"]
                    tgt = edge["to_id"]

                    nodes.add(src)
                    nodes.add(tgt)
                    edges.append((src, tgt))

            return list(nodes), edges

        else:
            return None, None

    except Exception as e:
        print("TigerGraph Error:", e)
        return None, None


# ==============================
# GET GRAPH API
# ==============================
@app.get("/get-graph")
def get_graph():
    nodes, edges = fetch_account_graph()

    # fallback demo
    if not nodes:
        nodes = ["A1", "A2", "A3", "A4"]
        edges = [
            ("A1", "A2"),
            ("A2", "A3"),
            ("A3", "A1"),
            ("A1", "A4")
        ]

    return {
        "accounts": nodes,
        "transactions": edges
    }


# ==============================
# FRAUD LOGIC (ACCOUNT BASED)
# ==============================
def fraud_detection(nodes, edges):
    connection_count = {node: 0 for node in nodes}

    for src, tgt in edges:
        connection_count[src] += 1
        connection_count[tgt] += 1

    suspicious = []

    for acc, count in connection_count.items():
        risk_score = 0
        reasons = []

        # Rule 1: Too many transactions
        if count >= 3:
            risk_score += 40
            reasons.append("High transaction activity")

        # Rule 2: Possible fraud ring
        if count >= 5:
            risk_score += 40
            reasons.append("Possible fraud ring")

        if risk_score > 0:
            suspicious.append({
                "account_id": acc,
                "connections": count,
                "risk_score": min(risk_score, 100),
                "reason": ", ".join(reasons)
            })

    return suspicious


# ==============================
# DETECT FRAUD API
# ==============================
@app.get("/detect-fraud")
def detect_fraud():
    nodes, edges = fetch_account_graph()

    # fallback demo data
    if not nodes:
        nodes = ["A1", "A2", "A3", "A4"]
        edges = [
            ("A1", "A2"),
            ("A2", "A3"),
            ("A3", "A1"),
            ("A1", "A4"),
            ("A1", "A3")
        ]

    suspicious_accounts = fraud_detection(nodes, edges)

    return {
        "total_accounts": len(nodes),
        "suspicious_accounts": suspicious_accounts
    }
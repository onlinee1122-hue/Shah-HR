import os
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

app = Flask(__name__, template_folder='templates', static_folder='static')

SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://mock-supabase.supabase.co")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "mock-supabase-key")

supabase: Client = None
try:
    if SUPABASE_URL and SUPABASE_KEY and "mock" not in SUPABASE_URL:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception as e:
    print("Supabase connection warning:", e)

db_mock = {
    "departments": [
        {"id": 1, "name": "Engineering", "code": "ENG", "description": "Software & Infrastructure"},
        {"id": 2, "name": "Human Resources", "code": "HR", "description": "Talent & Culture"},
        {"id": 3, "name": "Finance", "code": "FIN", "description": "Accounting & Budgeting"},
        {"id": 4, "name": "Marketing", "code": "MKT", "description": "Growth & Brand"}
    ],
    "positions": [
        {"id": 1, "title": "Senior Full-Stack Engineer", "department_id": 1, "salary_range": "$120k - $160k"},
        {"id": 2, "title": "HR Manager", "department_id": 2, "salary_range": "$90k - $120k"},
        {"id": 3, "title": "Financial Analyst", "department_id": 3, "salary_range": "$85k - $110k"},
        {"id": 4, "title": "Growth Marketing Lead", "department_id": 4, "salary_range": "$95k - $130k"}
    ],
    "employees": [
        {
            "id": 1,
            "first_name": "Aiden",
            "last_name": "Shah",
            "email": "aiden.shah@shahdigital.hr",
            "phone": "+1 (555) 019-2834",
            "department_id": 1,
            "position_id": 1,
            "salary": 140000.00,
            "status": "Active",
            "profile_pic": "https://api.dicebear.com/7.x/initials/svg?backgroundColor=7C3AED&seed=AidenShah",
            "hire_date": "2023-01-15"
        },
        {
            "id": 2,
            "first_name": "Sophia",
            "last_name": "Martinez",
            "email": "sophia.m@shahdigital.hr",
            "phone": "+1 (555) 014-9921",
            "department_id": 2,
            "position_id": 2,
            "salary": 105000.00,
            "status": "Active",
            "profile_pic": "https://api.dicebear.com/7.x/initials/svg?backgroundColor=4F46E5&seed=SophiaMartinez",
            "hire_date": "2023-04-10"
        }
    ],
    "attendance": [
        {"id": 1, "employee_id": 1, "date": "2026-11-27", "clock_in": "08:55:00", "clock_out": "17:10:00", "status": "Present", "notes": "On time"},
        {"id": 2, "employee_id": 2, "date": "2026-11-27", "clock_in": "09:12:00", "clock_out": "17:00:00", "status": "Late", "notes": "Traffic delay"}
    ],
    "leaves": [
        {"id": 1, "employee_id": 2, "leave_type": "Annual", "start_date": "2026-12-01", "end_date": "2026-12-05", "status": "Approved", "reason": "Family vacation"}
    ],
    "payroll": [
        {"id": 1, "employee_id": 1, "pay_period": "November 2026", "basic_salary": 11666.67, "allowances": 500.00, "deductions": 1200.00, "net_pay": 10966.67, "payment_status": "Paid", "payment_date": "2026-11-25"}
    ]
}

@app.route("/healthz")
def healthz():
    return jsonify({"status": "healthy", "app": "Shah Digital HR"}), 200

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.json or {}
    email = data.get("email")
    password = data.get("password")
    
    if email == "admin@javagoat.hr" and password == "password123":
        return jsonify({
            "success": True,
            "token": "shd_mock_jwt_token_9988776655",
            "user": {
                "name": "Admin Shah",
                "email": email,
                "role": "Super Admin"
            }
        }), 200
    return jsonify({"success": False, "message": "Invalid email or password. Use admin@javagoat.hr / password123"}), 401

@app.route("/api/dashboard/stats", methods=["GET"])
def api_dashboard_stats():
    employees = db_mock["employees"]
    departments = db_mock["departments"]
    positions = db_mock["positions"]
    leaves = db_mock["leaves"]
    payroll = db_mock["payroll"]
    
    total_payroll = sum(p["net_pay"] for p in payroll)
    
    dept_counts = {}
    for e in employees:
        d_id = e.get("department_id")
        dept_counts[d_id] = dept_counts.get(d_id, 0) + 1
        
    return jsonify({
        "stats": {
            "total_employees": len(employees),
            "total_departments": len(departments),
            "total_positions": len(positions),
            "pending_leaves": len([l for l in leaves if l["status"] == "Pending"]),
            "monthly_payroll": total_payroll
        },
        "hiring_trend": {"labels": ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov"], "data": [2, 4, 3, 5, 6, len(employees)]},
        "department_mix": {
            "labels": [d["name"] for d in departments],
            "data": [dept_counts.get(d["id"], 0) for d in departments]
        },
        "attendance_trend": {"labels": ["Mon", "Tue", "Wed", "Thu", "Fri"], "data": [95, 92, 96, 94, 98]},
        "status_breakdown": {
            "labels": ["Active", "On Leave", "Terminated"],
            "data": [
                len([e for e in employees if e["status"] == "Active"]),
                len([e for e in employees if e["status"] == "On Leave"]),
                len([e for e in employees if e["status"] == "Terminated"])
            ]
        },
        "employees_by_position": [
            {
                "id": e["id"],
                "name": f"{e['first_name']} {e['last_name']}",
                "profile_pic": e.get("profile_pic"),
                "position": next((p["title"] for p in positions if p["id"] == e.get("position_id")), "Unassigned"),
                "department": next((d["name"] for d in departments if d["id"] == e.get("department_id")), "General")
            } for e in employees
        ]
    }), 200

def create_crud_routes(table_name):
    @app.route(f"/api/{table_name}", methods=["GET", "POST"])
    def handle_collection():
        if request.method == "GET":
            return jsonify(db_mock[table_name]), 200
        elif request.method == "POST":
            data = request.json or {}
            new_id = max([item["id"] for item in db_mock[table_name]], default=0) + 1
            data["id"] = new_id
            db_mock[table_name].append(data)
            return jsonify(data), 201

    @app.route(f"/api/{table_name}/<int:item_id>", methods=["PUT", "DELETE"])
    def handle_item(item_id):
        item_idx = next((i for i, item in enumerate(db_mock[table_name]) if item["id"] == item_id), None)
        if item_idx is None:
            return jsonify({"error": "Item not found"}), 404
            
        if request.method == "DELETE":
            removed = db_mock[table_name].pop(item_idx)
            return jsonify(removed), 200
            
        elif request.method == "PUT":
            data = request.json or {}
            for k, v in data.items():
                db_mock[table_name][item_idx][k] = v
            return jsonify(db_mock[table_name][item_idx]), 200

create_crud_routes("employees")
create_crud_routes("departments")
create_crud_routes("positions")
create_crud_routes("attendance")
create_crud_routes("leaves")
create_crud_routes("payroll")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

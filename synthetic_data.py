"""
Synthetic Enterprise Dataset Generator
Creates realistic enterprise data across multiple formats and departments
"""

import json
import csv
import os
import random
from datetime import datetime, timedelta

# ── directories ──────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DOCS_DIR = os.path.join(DATA_DIR, "documents")
STRUCT_DIR = os.path.join(DATA_DIR, "structured")
LOGS_DIR = os.path.join(DATA_DIR, "logs")

for d in [DATA_DIR, DOCS_DIR, STRUCT_DIR, LOGS_DIR]:
    os.makedirs(d, exist_ok=True)

# ── helpers ───────────────────────────────────────────────────────────────────
def rand_date(start_days_ago=365, end_days_ago=0):
    base = datetime.now() - timedelta(days=random.randint(end_days_ago, start_days_ago))
    return base.strftime("%Y-%m-%d")

def rand_ts(start_days_ago=30):
    base = datetime.now() - timedelta(
        days=random.randint(0, start_days_ago),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
        seconds=random.randint(0, 59),
    )
    return base.isoformat()

# ─────────────────────────────────────────────────────────────────────────────
# 1. TEXT DOCUMENTS  (plain-text stand-ins for PDFs)
# ─────────────────────────────────────────────────────────────────────────────

DOCUMENTS = [
    # ── HR ──────────────────────────────────────────────────────────────────
    {
        "filename": "hr_employee_handbook.txt",
        "department": "HR",
        "classification": "internal",
        "roles_allowed": ["admin", "hr", "manager", "employee"],
        "content": """EMPLOYEE HANDBOOK 2024 - ACME CORPORATION

SECTION 1: COMPANY OVERVIEW
Acme Corporation was founded in 1998 and operates across 12 countries with over 15,000 employees.
Our core values are: Innovation, Integrity, Inclusion, and Impact.

SECTION 2: WORK HOURS & ATTENDANCE
Standard working hours are 9 AM – 6 PM, Monday through Friday.
Flexible working arrangements are available upon manager approval.
Remote work is permitted up to 3 days per week for eligible roles.

SECTION 3: LEAVE POLICY
Annual Leave: 21 days per year (pro-rated for partial years).
Sick Leave: 10 days per year, non-carry-forward.
Maternity Leave: 26 weeks fully paid.
Paternity Leave: 4 weeks fully paid.
Bereavement Leave: 5 days for immediate family members.

SECTION 4: CODE OF CONDUCT
Employees must maintain professional behavior at all times.
Harassment of any kind is strictly prohibited and will result in immediate termination.
Conflicts of interest must be disclosed to HR within 30 days of arising.

SECTION 5: PERFORMANCE REVIEWS
Annual performance reviews are conducted every December.
Mid-year check-ins are scheduled in June.
Performance ratings: Exceptional / Meets Expectations / Needs Improvement / Unsatisfactory.

SECTION 6: COMPENSATION & BENEFITS
Health insurance covers employee + 2 dependents.
401(k) match: up to 6% of base salary.
Annual bonus target: 10–20% of base salary depending on grade level.
Stock options are granted at Grade 7 and above.
""",
    },
    {
        "filename": "hr_salary_bands_2024.txt",
        "department": "HR",
        "classification": "confidential",
        "roles_allowed": ["admin", "hr"],
        "content": """SALARY BANDS – CONFIDENTIAL – FY2024

Grade 1 (Junior Associate):        $45,000  – $60,000
Grade 2 (Associate):               $60,000  – $80,000
Grade 3 (Senior Associate):        $80,000  – $100,000
Grade 4 (Specialist):              $100,000 – $130,000
Grade 5 (Senior Specialist):       $130,000 – $160,000
Grade 6 (Manager):                 $160,000 – $200,000
Grade 7 (Senior Manager):          $200,000 – $250,000
Grade 8 (Director):                $250,000 – $320,000
Grade 9 (VP):                      $320,000 – $420,000
Grade 10 (C-Suite):                $420,000 – $800,000

Equity refresh schedule:
  Grade 7+: annual refresh equal to 15% of base salary in RSUs (4-year vest).
  Grade 9+: annual refresh equal to 30% of base salary in RSUs (3-year vest).

This document is classified CONFIDENTIAL. Unauthorized sharing is a policy violation.
""",
    },
    {
        "filename": "hr_recruitment_process.txt",
        "department": "HR",
        "classification": "internal",
        "roles_allowed": ["admin", "hr", "manager"],
        "content": """RECRUITMENT PROCESS GUIDELINES

1. REQUISITION APPROVAL
   All new roles require a Job Requisition Form signed by the department head and approved by Finance.
   Headcount freeze periods: Q4 (Oct–Dec) requires VP approval.

2. JOB POSTING
   Roles must be posted internally for a minimum of 5 business days before external posting.
   Preferred job boards: LinkedIn, Indeed, Glassdoor, and industry-specific portals.

3. SCREENING & INTERVIEWS
   HR conducts the initial phone screen (30 min).
   Hiring manager conducts a technical/functional interview (60 min).
   Panel interview with 2–3 team members (90 min).
   Final interview with department head (30 min).

4. OFFER PROCESS
   Verbal offer must be made within 48 hours of final interview.
   Written offer letter generated by HR within 2 business days.
   Background check initiated upon offer acceptance.

5. ONBOARDING
   Day 1: IT setup, security badge, compliance training.
   Week 1: Department orientation, buddy program assignment.
   Month 1: Role-specific training plan activated.
   90-Day Review: Probation assessment with manager.
""",
    },

    # ── Finance ─────────────────────────────────────────────────────────────
    {
        "filename": "finance_q3_2024_report.txt",
        "department": "Finance",
        "classification": "confidential",
        "roles_allowed": ["admin", "finance", "executive"],
        "content": """Q3 2024 FINANCIAL REPORT – ACME CORPORATION

REVENUE SUMMARY
  Total Revenue:          $487.3M  (+12% YoY)
  Product Revenue:        $312.1M  (+8% YoY)
  Services Revenue:       $175.2M  (+21% YoY)

EXPENSE SUMMARY
  Cost of Goods Sold:     $198.4M
  R&D Expenses:           $62.7M
  Sales & Marketing:      $88.1M
  G&A Expenses:           $34.2M
  Total Operating Exp:    $383.4M

PROFITABILITY
  Gross Profit:           $288.9M  (59.3% margin)
  EBITDA:                 $103.9M  (21.3% margin)
  Net Income:             $81.2M   (16.7% margin)

CASH POSITION
  Cash & Equivalents:     $234.6M
  Short-term Investments: $112.3M
  Total Liquidity:        $346.9M

GUIDANCE UPDATE (Q4 2024)
  Revenue guidance raised to $510M–$520M (prev: $495M–$510M).
  EPS guidance: $1.42–$1.48 per share.

CLASSIFIED CONFIDENTIAL – Board and Executive Distribution Only
""",
    },
    {
        "filename": "finance_expense_policy.txt",
        "department": "Finance",
        "classification": "internal",
        "roles_allowed": ["admin", "finance", "manager", "employee"],
        "content": """EXPENSE REIMBURSEMENT POLICY

TRAVEL EXPENSES
  Flights: Economy class for domestic; business class for flights >8 hours.
  Hotels: Up to $250/night in Tier-1 cities; $180/night elsewhere.
  Per diem (meals): $75/day domestic; $100/day international.
  Ground transport: Uber/Lyft preferred; rental cars require pre-approval.

ENTERTAINMENT EXPENSES
  Client meals: Up to $150/person with prior approval.
  Team meals: Up to $50/person; max twice per quarter.
  Gifts to clients: Max $75/year per client; no cash gifts.

EQUIPMENT PURCHASES
  Under $500: Manager approval sufficient.
  $500–$5,000: Finance BP approval required.
  Over $5,000: VP approval + Purchase Order mandatory.

SUBMISSION DEADLINES
  Expenses must be submitted within 30 days of incurrence.
  Late submissions (>90 days) will not be reimbursed without CFO approval.

PROHIBITED EXPENSES
  Personal entertainment (movies, sporting events without client).
  Alcohol beyond $30 per person at company events.
  Fines, penalties, or traffic violations.
""",
    },

    # ── IT / Security ────────────────────────────────────────────────────────
    {
        "filename": "it_security_policy.txt",
        "department": "IT",
        "classification": "internal",
        "roles_allowed": ["admin", "it", "manager", "employee"],
        "content": """INFORMATION SECURITY POLICY v3.1

1. PASSWORD REQUIREMENTS
   Minimum 14 characters; must include uppercase, lowercase, digit, symbol.
   Password rotation: every 90 days.
   MFA mandatory for all corporate systems.
   Password manager (1Password) provided to all employees.

2. DATA CLASSIFICATION
   PUBLIC: Marketing materials, press releases.
   INTERNAL: General business documents.
   CONFIDENTIAL: Financial data, PII, contracts.
   RESTRICTED: Source code, encryption keys, board materials.

3. DEVICE SECURITY
   All laptops must run approved EDR software (CrowdStrike Falcon).
   Full-disk encryption mandatory (BitLocker / FileVault).
   Automatic screen lock after 5 minutes of inactivity.
   Personal devices may not access RESTRICTED data.

4. NETWORK SECURITY
   VPN required for all remote access to internal systems.
   Public Wi-Fi use requires VPN – no exceptions.
   Shadow IT is prohibited; all SaaS tools must be IT-approved.

5. INCIDENT RESPONSE
   Security incidents must be reported to security@acme.com within 1 hour.
   Data breaches trigger a mandatory 72-hour regulatory notification window.
   Incident severity levels: P0 (Critical), P1 (High), P2 (Medium), P3 (Low).

6. THIRD-PARTY ACCESS
   Vendors accessing internal systems must sign a Data Processing Agreement.
   Vendor access is time-limited and reviewed quarterly.
""",
    },
    {
        "filename": "it_infrastructure_overview.txt",
        "department": "IT",
        "classification": "restricted",
        "roles_allowed": ["admin", "it"],
        "content": """INFRASTRUCTURE OVERVIEW – RESTRICTED

CLOUD ARCHITECTURE
  Primary Cloud: AWS (us-east-1, eu-west-1, ap-southeast-1)
  Secondary Cloud: Azure (disaster recovery)
  CDN: CloudFront + Fastly
  Container Orchestration: EKS (Kubernetes 1.29)

KEY SERVICES
  Auth: Okta SSO + Active Directory
  Secret Management: HashiCorp Vault
  Monitoring: Datadog + PagerDuty
  SIEM: Splunk Enterprise
  CI/CD: GitHub Actions + ArgoCD
  Database: RDS PostgreSQL 15 (Multi-AZ), Aurora, DynamoDB

NETWORK TOPOLOGY
  VPC CIDR: 10.0.0.0/8
  Production subnets: 10.1.0.0/16 – 10.10.0.0/16
  DMZ: 10.0.1.0/24
  VPN Gateway: 10.0.0.1

DISASTER RECOVERY
  RPO: 1 hour | RTO: 4 hours
  Daily automated snapshots retained for 30 days.
  Quarterly DR drills conducted by IT Ops team.

RESTRICTED – IT Leadership and Security Team Only
""",
    },

    # ── Legal / Compliance ───────────────────────────────────────────────────
    {
        "filename": "legal_compliance_gdpr.txt",
        "department": "Legal",
        "classification": "confidential",
        "roles_allowed": ["admin", "legal", "it", "executive"],
        "content": """GDPR COMPLIANCE FRAMEWORK – ACME CORPORATION

DATA PROTECTION OFFICER: Jane Mitchell (dpo@acme.com)

LAWFUL BASES FOR PROCESSING
  Employee data: Contractual necessity + Legitimate interest.
  Customer data: Consent + Contractual necessity.
  Marketing data: Consent (opt-in only).

DATA SUBJECT RIGHTS HANDLED
  Right to Access: Fulfilled within 30 days via privacy portal.
  Right to Erasure: Processed within 72 hours; exceptions logged.
  Right to Portability: CSV/JSON export available via self-service.
  Right to Object: Marketing opt-out processed within 24 hours.

DATA RETENTION SCHEDULE
  Employee records: 7 years post-employment.
  Customer transaction data: 5 years.
  Marketing data: 2 years from last interaction.
  Audit logs: 3 years.
  CCTV footage: 30 days.

BREACH NOTIFICATION PROCESS
  Step 1: Detection and containment (< 1 hour).
  Step 2: Internal escalation to DPO and Legal (< 2 hours).
  Step 3: Risk assessment (< 24 hours).
  Step 4: Regulatory notification if required (< 72 hours).
  Step 5: Affected individual notification (< 7 days).

ANNUAL AUDIT STATUS: PASSED – April 2024
NEXT AUDIT: April 2025
""",
    },

    # ── Operations ───────────────────────────────────────────────────────────
    {
        "filename": "ops_incident_playbook.txt",
        "department": "Operations",
        "classification": "internal",
        "roles_allowed": ["admin", "it", "manager", "employee"],
        "content": """OPERATIONS INCIDENT RESPONSE PLAYBOOK

SEVERITY DEFINITIONS
  SEV-1 (Critical): Full service outage, data loss, security breach. Response: < 15 min.
  SEV-2 (High): Major feature unavailable, >50% user impact. Response: < 30 min.
  SEV-3 (Medium): Partial degradation, <50% user impact. Response: < 2 hours.
  SEV-4 (Low): Minor issue, workaround available. Response: < 8 hours.

INCIDENT COMMANDER RESPONSIBILITIES
  Declare severity and spin up war room (Zoom bridge + Slack channel).
  Assign roles: Incident Lead, Communications Lead, Technical Lead.
  Update status page every 15 minutes during SEV-1/SEV-2.
  Conduct post-mortem within 5 business days.

ESCALATION PATH
  On-call Engineer → Engineering Manager → VP Engineering → CTO.
  For security incidents: also notify CISO and Legal simultaneously.

POST-MORTEM TEMPLATE
  Incident Timeline | Root Cause | Impact Assessment |
  Mitigation Actions | Corrective Actions | Lessons Learned.
  Post-mortems are blameless and shared company-wide.

COMMUNICATION TEMPLATES
  Internal: "We are currently investigating an issue affecting [service].
             Engineers are actively working on a resolution."
  External: "We are aware of an issue and our team is investigating.
             Updates will be posted every 30 minutes."
""",
    },
]


def generate_documents():
    for doc in DOCUMENTS:
        path = os.path.join(DOCS_DIR, doc["filename"])
        with open(path, "w", encoding="utf-8") as f:
            f.write(doc["content"])
    print(f"[✓] Generated {len(DOCUMENTS)} text documents")


# ─────────────────────────────────────────────────────────────────────────────
# 2. STRUCTURED DATA  (CSV files)
# ─────────────────────────────────────────────────────────────────────────────

def generate_employees_csv():
    departments = ["Engineering", "HR", "Finance", "Legal", "Operations", "Sales", "Marketing"]
    roles       = ["employee", "manager", "hr", "finance", "it", "legal", "executive"]
    grades      = list(range(1, 10))
    statuses    = ["Active", "Active", "Active", "Active", "On Leave", "Terminated"]

    rows = []
    for i in range(1, 201):
        dept  = random.choice(departments)
        grade = random.choice(grades)
        rows.append({
            "employee_id": f"EMP{i:04d}",
            "full_name": f"Employee_{i} LastName_{i}",
            "department": dept,
            "role": random.choice(roles),
            "grade": grade,
            "hire_date": rand_date(3650, 30),
            "status": random.choice(statuses),
            "manager_id": f"EMP{random.randint(1,50):04d}" if grade < 7 else "N/A",
            "location": random.choice(["New York", "London", "Singapore", "Austin", "Berlin"]),
            "email": f"emp{i}@acme.com",
        })

    path = os.path.join(STRUCT_DIR, "employees.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print("[✓] Generated employees.csv (200 rows)")


def generate_transactions_csv():
    categories = ["Travel", "Software", "Hardware", "Meals", "Training", "Marketing", "Consulting"]
    statuses   = ["Approved", "Approved", "Approved", "Pending", "Rejected"]

    rows = []
    for i in range(1, 501):
        amount = round(random.uniform(50, 15000), 2)
        rows.append({
            "transaction_id": f"TXN{i:05d}",
            "employee_id": f"EMP{random.randint(1,200):04d}",
            "date": rand_date(365, 0),
            "amount_usd": amount,
            "category": random.choice(categories),
            "vendor": f"Vendor_{random.randint(1,50)}",
            "status": random.choice(statuses),
            "approver_id": f"EMP{random.randint(1,50):04d}",
            "description": f"Business expense for {random.choice(categories).lower()} – Q{random.randint(1,4)} 2024",
            "department": random.choice(["Engineering", "HR", "Finance", "Sales", "Marketing"]),
        })

    path = os.path.join(STRUCT_DIR, "transactions.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print("[✓] Generated transactions.csv (500 rows)")


def generate_projects_csv():
    statuses = ["Active", "Completed", "On Hold", "Planning"]
    depts    = ["Engineering", "Marketing", "Operations", "Sales", "HR"]

    rows = []
    for i in range(1, 51):
        budget = random.randint(50_000, 2_000_000)
        spent  = round(budget * random.uniform(0.1, 1.2))
        rows.append({
            "project_id": f"PROJ{i:03d}",
            "project_name": f"Project_Alpha_{i}",
            "department": random.choice(depts),
            "status": random.choice(statuses),
            "start_date": rand_date(365, 90),
            "end_date": rand_date(89, 0),
            "budget_usd": budget,
            "spent_usd": spent,
            "lead_employee_id": f"EMP{random.randint(1,200):04d}",
            "priority": random.choice(["Critical", "High", "Medium", "Low"]),
        })

    path = os.path.join(STRUCT_DIR, "projects.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print("[✓] Generated projects.csv (50 rows)")


# ─────────────────────────────────────────────────────────────────────────────
# 3. JSON LOGS
# ─────────────────────────────────────────────────────────────────────────────

def generate_audit_logs():
    actions  = ["LOGIN", "LOGOUT", "FILE_ACCESS", "FILE_DOWNLOAD", "PERMISSION_CHANGE",
                "DATA_EXPORT", "CONFIG_CHANGE", "FAILED_LOGIN", "ESCALATION_REQUEST"]
    services = ["HR_Portal", "Finance_System", "IT_Dashboard", "Legal_Vault",
                "Ops_Console", "RAG_System", "Employee_Self_Service"]
    results  = ["SUCCESS", "SUCCESS", "SUCCESS", "FAILURE", "BLOCKED"]

    logs = []
    for i in range(1, 301):
        action = random.choice(actions)
        result = random.choice(results)
        logs.append({
            "log_id": f"LOG{i:05d}",
            "timestamp": rand_ts(30),
            "user_id": f"EMP{random.randint(1,200):04d}",
            "action": action,
            "resource": random.choice(services),
            "result": result,
            "ip_address": f"10.{random.randint(1,10)}.{random.randint(1,255)}.{random.randint(1,255)}",
            "session_id": f"SESS{random.randint(100000,999999)}",
            "details": f"{action} performed on {random.choice(services)}. Result: {result}.",
            "risk_score": random.randint(0, 100) if result in ["FAILURE", "BLOCKED"] else random.randint(0, 20),
        })

    path = os.path.join(LOGS_DIR, "audit_logs.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(logs, f, indent=2)
    print("[✓] Generated audit_logs.json (300 entries)")


def generate_security_alerts():
    alert_types = [
        "Brute Force Attempt", "Unusual Login Location", "Data Exfiltration Attempt",
        "Privilege Escalation", "Malware Detected", "Phishing Email Detected",
        "Unauthorized API Access", "Certificate Expiry Warning",
    ]
    severities = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
    statuses   = ["Open", "Investigating", "Resolved", "False Positive"]

    alerts = []
    for i in range(1, 101):
        alerts.append({
            "alert_id": f"ALERT{i:04d}",
            "timestamp": rand_ts(14),
            "alert_type": random.choice(alert_types),
            "severity": random.choice(severities),
            "affected_user": f"EMP{random.randint(1,200):04d}",
            "affected_system": random.choice(["HR_Portal", "Finance_System", "AWS_Console",
                                              "GitHub", "Splunk", "VPN_Gateway"]),
            "status": random.choice(statuses),
            "assigned_to": f"EMP{random.randint(1,20):04d}",
            "description": f"Security alert: {random.choice(alert_types)} detected.",
            "remediation": "Under review by security team. Escalated per playbook.",
        })

    path = os.path.join(LOGS_DIR, "security_alerts.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(alerts, f, indent=2)
    print("[✓] Generated security_alerts.json (100 entries)")


def generate_system_metrics():
    services = ["api-gateway", "auth-service", "rag-engine",
                "data-pipeline", "notification-service", "reporting-service"]
    metrics = []
    for i in range(1, 201):
        svc = random.choice(services)
        metrics.append({
            "metric_id": f"METRIC{i:04d}",
            "timestamp": rand_ts(7),
            "service": svc,
            "cpu_percent": round(random.uniform(5, 95), 1),
            "memory_percent": round(random.uniform(20, 90), 1),
            "latency_ms": round(random.uniform(10, 2000), 1),
            "requests_per_minute": random.randint(10, 5000),
            "error_rate_percent": round(random.uniform(0, 10), 2),
            "status": random.choice(["healthy", "healthy", "healthy", "degraded", "critical"]),
        })

    path = os.path.join(LOGS_DIR, "system_metrics.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    print("[✓] Generated system_metrics.json (200 entries)")


# ─────────────────────────────────────────────────────────────────────────────
# 4. ACCESS POLICY  (metadata)
# ─────────────────────────────────────────────────────────────────────────────

USERS = [
    {"user_id": "U001", "username": "alice_admin",   "role": "admin",     "department": "IT",          "name": "Alice Admin"},
    {"user_id": "U002", "username": "bob_hr",         "role": "hr",        "department": "HR",          "name": "Bob HR"},
    {"user_id": "U003", "username": "carol_finance",  "role": "finance",   "department": "Finance",     "name": "Carol Finance"},
    {"user_id": "U004", "username": "dave_it",        "role": "it",        "department": "IT",          "name": "Dave IT"},
    {"user_id": "U005", "username": "eve_legal",      "role": "legal",     "department": "Legal",       "name": "Eve Legal"},
    {"user_id": "U006", "username": "frank_manager",  "role": "manager",   "department": "Engineering", "name": "Frank Manager"},
    {"user_id": "U007", "username": "grace_employee", "role": "employee",  "department": "Sales",       "name": "Grace Employee"},
    {"user_id": "U008", "username": "henry_exec",     "role": "executive", "department": "C-Suite",     "name": "Henry Executive"},
]

ROLE_HIERARCHY = {
    "admin":     ["admin", "hr", "finance", "it", "legal", "executive", "manager", "employee"],
    "executive": ["executive", "finance", "manager", "employee"],
    "hr":        ["hr", "employee"],
    "finance":   ["finance", "employee"],
    "it":        ["it", "employee"],
    "legal":     ["legal", "employee"],
    "manager":   ["manager", "employee"],
    "employee":  ["employee"],
}

def generate_access_policies():
    policies = {
        "users": USERS,
        "role_hierarchy": ROLE_HIERARCHY,
        "data_source_permissions": {
            "documents": {doc["filename"]: doc["roles_allowed"] for doc in DOCUMENTS},
            "structured": {
                "employees.csv":    ["admin", "hr", "manager"],
                "transactions.csv": ["admin", "finance", "manager"],
                "projects.csv":     ["admin", "manager", "employee"],
            },
            "logs": {
                "audit_logs.json":      ["admin", "it", "legal"],
                "security_alerts.json": ["admin", "it"],
                "system_metrics.json":  ["admin", "it", "manager"],
            },
        },
        "query_restrictions": {
            "salary": ["admin", "hr"],
            "financial_details": ["admin", "finance", "executive"],
            "security_infrastructure": ["admin", "it"],
            "legal_documents": ["admin", "legal", "executive"],
            "employee_pii": ["admin", "hr"],
        },
    }

    path = os.path.join(DATA_DIR, "access_policies.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(policies, f, indent=2)
    print("[✓] Generated access_policies.json")
    return policies


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def generate_all():
    print("\n=== Generating Synthetic Enterprise Dataset ===\n")
    generate_documents()
    generate_employees_csv()
    generate_transactions_csv()
    generate_projects_csv()
    generate_audit_logs()
    generate_security_alerts()
    generate_system_metrics()
    generate_access_policies()
    print("\n=== Dataset generation complete ===\n")


if __name__ == "__main__":
    generate_all()

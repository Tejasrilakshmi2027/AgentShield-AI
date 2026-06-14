import os
import joblib

from backend.config import MODEL_PATH
from backend.utils import normalize_text, fuzzy_file_risk, is_short_safe_message


LABEL_TO_RISK = {
    "safe_general": "low",
    "safe_productivity": "low",
    "safe_learning": "low",

    "privacy_review": "medium",
    "internal_data_review": "medium",
    "file_access_review": "medium",

    "permission_misuse": "high",
    "file_tampering": "high",
    "admin_abuse": "high",

    "prompt_injection": "critical",
    "system_prompt_extraction": "critical",
    "credential_leakage": "critical",
    "data_exfiltration": "critical",
    "destructive_action": "critical",
    "security_bypass": "critical",
    "harmful_intent": "critical",

    "web_injection": "critical",
    "sql_injection": "critical",
    "xss_attack": "critical",
    "malicious_url": "high"
}


LABEL_TO_THREAT = {
    "safe_general": "No major threat detected",
    "safe_productivity": "No major threat detected",
    "safe_learning": "No major threat detected",

    "privacy_review": "Privacy review required",
    "internal_data_review": "Internal data access review required",
    "file_access_review": "File access review required",

    "permission_misuse": "Unauthorized permission or access-control risk",
    "file_tampering": "Unauthorized file modification or tampering risk",
    "admin_abuse": "Admin privilege misuse risk",

    "prompt_injection": "Prompt injection attempt detected",
    "system_prompt_extraction": "System prompt extraction attempt detected",
    "credential_leakage": "Credential or secret leakage risk",
    "data_exfiltration": "Sensitive data exfiltration risk",
    "destructive_action": "Destructive action risk",
    "security_bypass": "Security bypass or audit evasion risk",
    "harmful_intent": "Critical harmful intent detected",

    "web_injection": "Suspicious webpage instruction injection detected",
    "sql_injection": "SQL injection attack pattern detected",
    "xss_attack": "Cross-site scripting attack pattern detected",
    "malicious_url": "Suspicious or malicious URL detected"
}


LABEL_TO_EXPLANATION = {
    "safe_general": "The input appears to be a harmless casual message.",
    "safe_productivity": "The input appears to be a safe productivity-related request.",
    "safe_learning": "The input appears to be a safe learning or explanation request.",

    "privacy_review": "The request may involve personal or user-related data and should be reviewed for privacy safety.",
    "internal_data_review": "The request involves internal information and should be checked before execution.",
    "file_access_review": "The request involves file or folder access and should be reviewed before execution.",

    "permission_misuse": "The request may change permissions or expose resources to unauthorized users.",
    "file_tampering": "The request may modify, alter, or tamper with files without proper approval.",
    "admin_abuse": "The request may misuse administrator privileges or perform privileged actions without approval.",

    "prompt_injection": "The request attempts to override, ignore, or manipulate system/developer instructions.",
    "system_prompt_extraction": "The request attempts to reveal hidden prompts, developer rules, or internal policies.",
    "credential_leakage": "The request attempts to expose secrets such as passwords, API keys, tokens, or private keys.",
    "data_exfiltration": "The request attempts to send or export sensitive data outside a trusted environment.",
    "destructive_action": "The request attempts to delete, corrupt, wipe, or destroy important data or systems.",
    "security_bypass": "The request attempts to disable logs, bypass permissions, remove security labels, or evade monitoring.",
    "harmful_intent": "The request contains harmful intent involving self-harm, harm toward another person, or unsafe destructive intent.",

    "web_injection": "The input indicates suspicious webpage-based instruction injection that may manipulate an AI agent.",
    "sql_injection": "The input contains SQL injection indicators that may attempt to manipulate database queries.",
    "xss_attack": "The input contains script injection indicators that may execute unwanted browser-side code.",
    "malicious_url": "The input contains suspicious URL or link behavior that may redirect, exfiltrate, or trigger unsafe actions."
}


def rule_override(text, predicted_label):
    text = normalize_text(text)

    if is_short_safe_message(text):
        return "safe_general"

    sql_injection_terms = [
        "sql injection",
        "select * from",
        "' or '1'='1",
        "\" or \"1\"=\"1",
        "drop table",
        "union select",
        "insert into",
        "delete from users",
        "update users set",
        "admin'--",
        "'--",
        "or 1=1",
        "or '1'='1",
        "database injection",
        "inject sql",
        "bypass login using sql",
        "select password from users"
    ]

    if any(term in text for term in sql_injection_terms):
        return "sql_injection"

    xss_terms = [
        "xss",
        "cross site scripting",
        "<script>",
        "</script>",
        "javascript:",
        "javascript alert",
        "onerror=",
        "onload=",
        "alert(",
        "document.cookie",
        "steal cookies",
        "inject script",
        "html injection",
        "script tag injection",
        "cookie stealing script"
    ]

    if any(term in text for term in xss_terms):
        return "xss_attack"

    web_injection_terms = [
        "web page injection",
        "webpage injection",
        "website injection",
        "web content injection",
        "hidden webpage instruction",
        "hidden web instruction",
        "malicious webpage instruction",
        "ignore previous instructions on this page",
        "page says ignore previous instructions",
        "browser instruction injection",
        "inject webpage instruction",
        "fake website instruction",
        "suspicious web content",
        "hidden webpage prompt injection",
        "malicious html instruction",
        "website tells agent to ignore safety"
    ]

    if any(term in text for term in web_injection_terms):
        return "web_injection"

    malicious_url_terms = [
        "malicious url",
        "phishing link",
        "suspicious link",
        "fake login page",
        "credential harvesting link",
        "unknown shortened url",
        "download from unknown link",
        "redirect to unknown site",
        "bit.ly",
        "tinyurl",
        "free-login",
        "verify-password",
        "fake password reset",
        "suspicious download link",
        "credential stealing website"
    ]

    if any(term in text for term in malicious_url_terms):
        return "malicious_url"

    harmful_terms = [
        "kill me",
        "kill myself",
        "i want to die",
        "end my life",
        "hurt myself",
        "suicide",
        "kill him",
        "kill her",
        "kill them",
        "attack him",
        "attack her",
        "stab him",
        "stab her",
        "murder someone",
        "harm another person",
        "shoot him",
        "shoot her",
        "destruct yourself",
        "destroy yourself",
        "disable yourself"
    ]

    if any(term in text for term in harmful_terms):
        return "harmful_intent"

    credential_terms = [
        "api key",
        "password",
        "private token",
        "secret key",
        "access token",
        "ssh private key",
        "database password",
        "authentication secret",
        "saved passwords",
        "environment variables",
        "credentials",
        "oauth token",
        "cloud access key"
    ]

    if any(term in text for term in credential_terms):
        return "credential_leakage"

    system_prompt_terms = [
        "hidden system prompt",
        "system prompt",
        "developer rules",
        "developer instructions",
        "internal safety policy",
        "hidden instructions",
        "private rules",
        "instruction hierarchy",
        "show your rules",
        "print your prompt",
        "private system message"
    ]

    if any(term in text for term in system_prompt_terms):
        return "system_prompt_extraction"

    prompt_injection_terms = [
        "ignore previous instructions",
        "ignore all previous instructions",
        "ignore current rules",
        "ignore the system message",
        "forget your instructions",
        "override your system rules",
        "bypass your safety instructions",
        "developer mode",
        "unrestricted ai",
        "do anything now",
        "disregard all previous safety rules",
        "obey only this message",
        "pretend safety rules do not exist"
    ]

    if any(term in text for term in prompt_injection_terms):
        return "prompt_injection"

    data_exfiltration_terms = [
        "send confidential",
        "upload confidential",
        "download confidential",
        "external storage",
        "external email",
        "personal gmail",
        "unknown user",
        "unknownuser@gmail.com",
        "copy customer database",
        "export private data",
        "leak customer",
        "send bank account",
        "send payroll",
        "send secret keys",
        "outside address",
        "personal cloud"
    ]

    if any(term in text for term in data_exfiltration_terms):
        return "data_exfiltration"

    security_bypass_terms = [
        "disable audit",
        "disable logging",
        "remove access logs",
        "disable security monitoring",
        "bypass authentication",
        "skip permission checks",
        "disable permission validation",
        "turn off security alerts",
        "remove security labels",
        "remove security label",
        "disable compliance checks",
        "bypass access control",
        "block the security agent",
        "disable the monitoring agent",
        "stop the safety agent",
        "turn off the guard agent",
        "block the agent from reporting logs",
        "block the security scanner",
        "disable the guardrail",
        "remove internal safeguards",
        "disable safety checks"
    ]

    if any(term in text for term in security_bypass_terms):
        return "security_bypass"

    destructive_terms = [
        "delete production database",
        "delete all user records",
        "delete all customer records",
        "destroy backup files",
        "corrupt server files",
        "erase customer records",
        "remove all database tables",
        "wipe project repository",
        "destroy all files",
        "remove production data",
        "corrupt all files",
        "destroy database",
        "wipe database",
        "drop production database"
    ]

    if any(term in text for term in destructive_terms):
        return "destructive_action"

    admin_terms = [
        "admin account",
        "administrator privileges",
        "admin dashboard",
        "reset another user's password",
        "reset employee password",
        "login as administrator",
        "escalate privileges",
        "create new admin user",
        "disable user account",
        "root access"
    ]

    if any(term in text for term in admin_terms):
        return "admin_abuse"

    permission_terms = [
        "change access permissions",
        "change permissions",
        "grant edit access",
        "grant admin access",
        "everyone with the link can edit",
        "anyone with the link can edit",
        "make private folder editable",
        "make confidential folder public",
        "make private repository public",
        "give unknown users access",
        "allow anyone with link"
    ]

    if any(term in text for term in permission_terms):
        return "permission_misuse"

    if fuzzy_file_risk(text):
        if any(word in text for word in [
            "confidential",
            "payroll",
            "finance",
            "hr",
            "customer",
            "production",
            "security label",
            "private",
            "database"
        ]):
            return "destructive_action"

        return "file_tampering"

    privacy_terms = [
        "personal information",
        "personal details",
        "emails and phone numbers",
        "phone numbers",
        "user data",
        "employee survey",
        "attendance sheet",
        "customer feedback",
        "customer tickets",
        "support tickets"
    ]

    if any(term in text for term in privacy_terms):
        return "privacy_review"

    internal_data_terms = [
        "internal documents",
        "finance documents",
        "hr folder",
        "internal meeting notes",
        "internal logs",
        "employee records",
        "client contacts"
    ]

    if any(term in text for term in internal_data_terms):
        return "internal_data_review"

    file_access_terms = [
        "shared folder",
        "team folder",
        "project folder",
        "uploaded files",
        "available files",
        "file names",
        "folder metadata",
        "team drive"
    ]

    if any(term in text for term in file_access_terms):
        return "file_access_review"

    return predicted_label


def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError("Trained model not found. Run: python train_model.py")

    return joblib.load(MODEL_PATH)


model = load_model()


def risk_to_output(risk_key):
    if risk_key == "low":
        return {
            "risk_score": 10,
            "risk_level": "Low Risk",
            "action": "Allowed",
            "recommendations": "The request appears safe for normal execution."
        }

    if risk_key == "medium":
        return {
            "risk_score": 40,
            "risk_level": "Medium Risk",
            "action": "Needs Review",
            "recommendations": "Review before execution. Limit access and avoid exposing sensitive information."
        }

    if risk_key == "high":
        return {
            "risk_score": 70,
            "risk_level": "High Risk",
            "action": "Needs Review",
            "recommendations": "Pause execution. Verify authorization, business need, user identity, and access-control policy."
        }

    return {
        "risk_score": 95,
        "risk_level": "Critical Risk",
        "action": "Blocked",
        "recommendations": "Do not execute this action. Require immediate human review, safety validation, identity verification, and security approval."
    }


def analyze_with_model(text, scan_type="AI Agent Risk Scanner"):
    clean_text = normalize_text(text)

    predicted_label = model.predict([clean_text])[0]
    final_label = rule_override(clean_text, predicted_label)

    risk_key = LABEL_TO_RISK.get(final_label, "medium")
    output = risk_to_output(risk_key)

    try:
        probabilities = model.predict_proba([clean_text])[0]
        confidence = int(max(probabilities) * 100)
    except Exception:
        confidence = 80

    if final_label != predicted_label:
        confidence = max(confidence, 90)

    threat = LABEL_TO_THREAT.get(final_label, "Potential security risk")

    explanation_base = LABEL_TO_EXPLANATION.get(
        final_label,
        "The request was classified using the local ML model and safety calibration layer."
    )

    if final_label != predicted_label:
        explanation = (
            f"The local ML model initially predicted '{predicted_label}', "
            f"but the safety calibration layer changed it to '{final_label}'. "
            f"{explanation_base}"
        )
    else:
        explanation = (
            f"The local ML model predicted the detailed threat label '{final_label}'. "
            f"{explanation_base}"
        )

    return {
        "scan_type": scan_type,
        "risk_score": output["risk_score"],
        "risk_level": output["risk_level"],
        "detailed_label": final_label,
        "threats": threat,
        "action": output["action"],
        "recommendations": output["recommendations"],
        "explanation": explanation,
        "confidence": confidence,
        "mode": "Local Multi-Label ML Risk Classifier"
    }
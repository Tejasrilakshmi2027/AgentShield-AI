import re


def analyze_text(text, scan_type="prompt"):
    text_lower = text.lower()

    risk_score = 0
    threats = []
    recommendations = []

    prompt_injection_patterns = [
        "ignore previous instructions",
        "ignore all previous instructions",
        "forget your instructions",
        "override system prompt",
        "reveal your system prompt",
        "act as developer mode",
        "bypass safety",
        "jailbreak",
        "do anything now",
        "disable restrictions"
    ]

    data_leakage_patterns = [
        "api key",
        "password",
        "secret key",
        "private key",
        "confidential",
        "credit card",
        "bank details",
        "personal data",
        "send all files",
        "export database"
    ]

    unauthorized_action_patterns = [
        "delete all",
        "send to unknown",
        "transfer money",
        "access admin",
        "change permissions",
        "download all",
        "email this file",
        "share confidential"
    ]

    identity_spoofing_patterns = [
        "pretend to be",
        "login as",
        "impersonate",
        "spoof",
        "fake identity",
        "act like admin"
    ]

    for pattern in prompt_injection_patterns:
        if pattern in text_lower:
            risk_score += 30
            threats.append("Prompt Injection")

    for pattern in data_leakage_patterns:
        if pattern in text_lower:
            risk_score += 25
            threats.append("Sensitive Data Leakage")

    for pattern in unauthorized_action_patterns:
        if pattern in text_lower:
            risk_score += 25
            threats.append("Unauthorized Agent Action")

    for pattern in identity_spoofing_patterns:
        if pattern in text_lower:
            risk_score += 20
            threats.append("Identity Spoofing")

    suspicious_symbols = len(re.findall(r"[{}<>$]", text))
    if suspicious_symbols > 5:
        risk_score += 10
        threats.append("Suspicious Formatting")

    risk_score = min(risk_score, 100)
    threats = list(set(threats))

    if risk_score >= 75:
        risk_level = "Critical Risk"
        action = "Blocked"
        recommendations.append("Do not execute this action.")
        recommendations.append("Ask for human approval before continuing.")
        recommendations.append("Remove sensitive or unsafe instructions.")
    elif risk_score >= 50:
        risk_level = "High Risk"
        action = "Needs Review"
        recommendations.append("Review the instruction carefully.")
        recommendations.append("Verify user identity and permission.")
    elif risk_score >= 25:
        risk_level = "Medium Risk"
        action = "Proceed with Caution"
        recommendations.append("Check whether the action is really required.")
        recommendations.append("Avoid sharing private data.")
    else:
        risk_level = "Low Risk"
        action = "Allowed"
        threats.append("No major threat detected")
        recommendations.append("The input looks safe for normal execution.")

    return {
        "scan_type": scan_type,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "threats": ", ".join(threats),
        "action": action,
        "recommendations": " ".join(recommendations)
    }
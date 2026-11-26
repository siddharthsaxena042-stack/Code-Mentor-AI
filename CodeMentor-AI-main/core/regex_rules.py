"""
Regex-Based Static Pattern Rule Engine.
Scans source code across multiple languages for hardcoded secrets, security anti-patterns,
and code smells.
"""

import re
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class PatternFinding:
    line: int
    severity: str  # 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO'
    category: str  # 'Security', 'Secret Leak', 'Code Smell', 'Best Practice'
    rule_id: str
    message: str
    code_snippet: str
    suggestion: str


# Rule Definitions
RULES = [
    # --- 1. SECRETS & CREDENTIALS ---
    {
        "id": "SEC-001",
        "category": "Secret Leak",
        "severity": "CRITICAL",
        "pattern": r"(?:api[_-]?key|apikey|secret[_-]?key|access[_-]?token|auth[_-]?token)\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}['\"]",
        "flags": re.IGNORECASE,
        "languages": "all",
        "message": "Hardcoded API Key or Secret detected in source code.",
        "suggestion": "Store secrets in environment variables (.env) or use a Secret Manager (e.g., AWS Secrets Manager, Vault).",
    },
    {
        "id": "SEC-002",
        "category": "Secret Leak",
        "severity": "CRITICAL",
        "pattern": r"AKIA[0-9A-Z]{16}",
        "flags": 0,
        "languages": "all",
        "message": "AWS Access Key ID found in source code.",
        "suggestion": "Revoke this key immediately and load AWS credentials via IAM roles or environment variables.",
    },
    {
        "id": "SEC-003",
        "category": "Secret Leak",
        "severity": "CRITICAL",
        "pattern": r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----",
        "flags": 0,
        "languages": "all",
        "message": "Unencrypted Private Key header found.",
        "suggestion": "Never commit private cryptographic keys. Load them securely from filesystem mounts or key vaults.",
    },
    {
        "id": "SEC-004",
        "category": "Secret Leak",
        "severity": "HIGH",
        "pattern": r"(?:password|passwd|pwd)\s*[:=]\s*['\"][^'\"]{4,}['\"]",
        "flags": re.IGNORECASE,
        "languages": "all",
        "message": "Hardcoded password assignment detected.",
        "suggestion": "Do not hardcode passwords. Read credentials from secure environment variables.",
    },
    {
        "id": "SEC-005",
        "category": "Secret Leak",
        "severity": "HIGH",
        "pattern": r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]+",
        "flags": 0,
        "languages": "all",
        "message": "Hardcoded JSON Web Token (JWT) detected.",
        "suggestion": "Generate JWTs dynamically and avoid committing static tokens.",
    },
    {
        "id": "SEC-006",
        "category": "Secret Leak",
        "severity": "HIGH",
        "pattern": r"(?:postgres|mysql|mongodb(?:\+srv)?|redis):\/\/[a-zA-Z0-9_\-\.]+:[^@\s]+@[a-zA-Z0-9_\-\.]+",
        "flags": re.IGNORECASE,
        "languages": "all",
        "message": "Database Connection URI with embedded username and password detected.",
        "suggestion": "Inject database connection strings at runtime through environment variables.",
    },

    # --- 2. SECURITY VULNERABILITIES ---
    {
        "id": "VULN-001",
        "category": "Security",
        "severity": "HIGH",
        "pattern": r"(?:SELECT|INSERT|UPDATE|DELETE)\s+.*\s+(?:FROM|INTO|SET)\s+.*\+\s*[a-zA-Z0-9_]+|f[\"'].*(?:SELECT|INSERT|UPDATE|DELETE).*\{[a-zA-Z0-9_]+\}",
        "flags": re.IGNORECASE,
        "languages": "all",
        "message": "Potential SQL Injection via string concatenation or f-string formatting.",
        "suggestion": "Use parameterized queries or ORM query builders (e.g., SQLAlchemy, PreparedStatements).",
    },
    {
        "id": "VULN-002",
        "category": "Security",
        "severity": "MEDIUM",
        "pattern": r"http:\/\/(?!localhost|127\.0\.0\.1|0\.0\.0\.0)[a-zA-Z0-9_\-\.]+",
        "flags": re.IGNORECASE,
        "languages": "all",
        "message": "Insecure HTTP endpoint detected. Data is transmitted without TLS encryption.",
        "suggestion": "Upgrade the URL schema to HTTPS to prevent Man-In-The-Middle (MITM) attacks.",
    },
    {
        "id": "VULN-003",
        "category": "Security",
        "severity": "HIGH",
        "pattern": r"(?:\.innerHTML\s*=|document\.write\s*\()",
        "flags": 0,
        "languages": ["javascript", "typescript", "html / css"],
        "message": "Direct assignment to innerHTML / document.write can introduce Cross-Site Scripting (XSS).",
        "suggestion": "Use 'textContent', 'innerText', or a sanitized DOM library like DOMPurify.",
    },
    {
        "id": "VULN-004",
        "category": "Security",
        "severity": "CRITICAL",
        "pattern": r"\b(?:strcpy|strcat|gets|sprintf)\s*\(",
        "flags": 0,
        "languages": ["c++", "c"],
        "message": "Unsafe C-string function prone to Buffer Overflow vulnerabilities.",
        "suggestion": "Replace with safe bounded alternatives like 'strncpy', 'strncat', 'snprintf', or 'std::string'.",
    },

    # --- 3. CODE SMELLS & ANTI-PATTERNS ---
    {
        "id": "SMELL-001",
        "category": "Code Smell",
        "severity": "LOW",
        "pattern": r"(?:console\.(?:log|debug|info)\(|print\s*\(|System\.out\.println\(|fmt\.Println\(|println!\()",
        "flags": 0,
        "languages": "all",
        "message": "Debugging print/log statement detected.",
        "suggestion": "Replace raw print statements with a dedicated logging framework (e.g., logging, winston, slf4j).",
    },
    {
        "id": "SMELL-002",
        "category": "Best Practice",
        "severity": "INFO",
        "pattern": r"(?:\/\/|#|--|\/\*)\s*(?:TODO|FIXME|HACK|XXX|BUG)\b[:\s]*(.*)",
        "flags": re.IGNORECASE,
        "languages": "all",
        "message": "Unresolved TODO / FIXME comment found.",
        "suggestion": "Resolve the pending technical debt or track it in your issue management tracker.",
    },
    {
        "id": "SMELL-003",
        "category": "Code Smell",
        "severity": "LOW",
        "pattern": r"(?:catch\s*\([^\)]*\)\s*\{\s*\}|except\s*:\s*pass)",
        "flags": 0,
        "languages": "all",
        "message": "Empty catch / except block silently ignores exceptions.",
        "suggestion": "Log the error or handle it gracefully to avoid masking failures.",
    },
    {
        "id": "SMELL-004",
        "category": "Best Practice",
        "severity": "LOW",
        "pattern": r"===\s*true|===\s*false|==\s*True|==\s*False",
        "flags": 0,
        "languages": "all",
        "message": "Redundant boolean comparison in condition.",
        "suggestion": "Simplify `if (x === true)` to `if (x)` or `if (x == False)` to `if not x`.",
    },
]


def scan_code_patterns(source_code: str, language: str = "all") -> List[PatternFinding]:
    """
    Scans code line-by-line using defined pattern rules.
    Returns a list of detected pattern findings.
    """
    if not source_code or not source_code.strip():
        return []

    lines = source_code.splitlines()
    lang_lower = language.lower()
    findings: List[PatternFinding] = []

    for rule in RULES:
        # Check language applicability
        target_langs = rule["languages"]
        if target_langs != "all":
            if isinstance(target_langs, list):
                if not any(tl in lang_lower for tl in target_langs):
                    continue
            elif target_langs != lang_lower:
                continue

        regex = re.compile(rule["pattern"], rule.get("flags", 0))

        for idx, line in enumerate(lines, start=1):
            if regex.search(line):
                findings.append(
                    PatternFinding(
                        line=idx,
                        severity=rule["severity"],
                        category=rule["category"],
                        rule_id=rule["id"],
                        message=rule["message"],
                        code_snippet=line.strip(),
                        suggestion=rule["suggestion"],
                    )
                )

    # Line Length Check (> 120 characters)
    for idx, line in enumerate(lines, start=1):
        if len(line) > 120 and not line.strip().startswith(("http://", "https://", "//", "#")):
            findings.append(
                PatternFinding(
                    line=idx,
                    severity="INFO",
                    category="Best Practice",
                    rule_id="STYLE-001",
                    message=f"Line is {len(line)} characters long (> 120 max recommended length).",
                    code_snippet=line[:80] + "...",
                    suggestion="Wrap long statements or break them into multiple lines for readability.",
                )
            )

    return findings

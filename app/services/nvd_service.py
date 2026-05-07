import re
from typing import Optional

import httpx

from app.schemas.security import NvdRecord


CVE_PATTERN = re.compile(r"^CVE-\d{4}-\d{4,}$", re.IGNORECASE)


def is_cve_query(query: str) -> bool:
    return bool(CVE_PATTERN.match(query.strip()))


def fetch_nvd_cve(cve_id: str) -> Optional[NvdRecord]:
    url = "https://services.nvd.nist.gov/rest/json/cves/2.0"
    params = {"cveId": cve_id}

    with httpx.Client(timeout=15.0) as client:
        resp = client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()

    vulns = data.get("vulnerabilities", [])
    if not vulns:
        return None

    cve = vulns[0].get("cve", {})

    desc_text = ""
    for item in cve.get("descriptions", []):
        if item.get("lang") == "en":
            desc_text = item.get("value", "")
            break

    metrics = cve.get("metrics", {})
    base_score = None
    severity = ""

    if metrics.get("cvssMetricV31"):
        metric = metrics["cvssMetricV31"][0]
        base_score = metric.get("cvssData", {}).get("baseScore")
        severity = metric.get("cvssData", {}).get("baseSeverity", "")
    elif metrics.get("cvssMetricV30"):
        metric = metrics["cvssMetricV30"][0]
        base_score = metric.get("cvssData", {}).get("baseScore")
        severity = metric.get("cvssData", {}).get("baseSeverity", "")
    elif metrics.get("cvssMetricV2"):
        metric = metrics["cvssMetricV2"][0]
        base_score = metric.get("cvssData", {}).get("baseScore")
        severity = metric.get("baseSeverity", "")

    return NvdRecord(
        cve_id=cve.get("id", ""),
        source_identifier=cve.get("sourceIdentifier", ""),
        published=cve.get("published", ""),
        last_modified=cve.get("lastModified", ""),
        vuln_status=cve.get("vulnStatus", ""),
        description=desc_text,
        base_score=base_score,
        severity=severity,
    )
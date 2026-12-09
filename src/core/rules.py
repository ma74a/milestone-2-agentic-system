from typing import Dict, Tuple


DOA_CONTROLLER_THRESHOLD=25_000.0
DOA_CFO_THRESHOLD=10_000.0
DEFAULT_DISCOUNT_RATE=0.10
MAX_PAYBACK_MONTH=24
MIN_ROI_PERCENT=20.0


def get_doa_tier(amount: float) -> str:
    """Return the corporate Delegation of Authority approval tier."""
    if amount <= DOA_CFO_THRESHOLD:
        return "tier 1 department manager"
    elif amount <= DOA_CONTROLLER_THRESHOLD:
        return "tier 2 financial controller"
    else:
        return "tier 3 chief financial officer / investment committee"



def compute_financial_metrics(
    amount: float,
    expected_annual_benefits: float,
    project_years: int,
    discount_rate: float = DEFAULT_DISCOUNT_RATE
) -> Dict[str, float | None]:
    """
    Calculate the financial metrics for a proposal.

    Returns:
        Dictionary containing:
        - total_cost
        - total_benefit
        - net_benefit
        - roi
        - payback_month
        - npv
    """

    # Validate inputs
    if amount < 0:
        raise ValueError("Amount cannot be negative.")
    if expected_annual_benefits < 0:
        raise ValueError("Annual benefits cannot be negative.")
    if project_years <= 0:
        raise ValueError("Project years must be greater than zero.")
    if discount_rate <= -1:
        raise ValueError("Discount rate must be greater than -1.")

    # 1. Total cost
    total_cost = amount

    # 2. Total benefit
    total_benefit = expected_annual_benefits * project_years

    # 3. Net benefit
    net_benefit = total_benefit - total_cost

    # 4. Return on Investment (ROI)
    roi = (
        (net_benefit / total_cost) * 100
        if total_cost != 0
        else None
    )

    # 5. Payback Period (months)
    payback_month = (
        (total_cost / expected_annual_benefits) * 12
        if expected_annual_benefits > 0
        else None
    )

    # 6. Net Present Value (NPV)
    npv = -total_cost
    for year in range(1, project_years + 1):
        discounted_benefit = (
            expected_annual_benefits / (1 + discount_rate) ** year
        )
        npv += discounted_benefit

    return {
        "total_cost": total_cost,
        "total_benefit": total_benefit,
        "net_benefit": net_benefit,
        "roi": roi,
        "payback_month": payback_month,
        "npv": npv,
    }


def evaluate_signoff_requirements(
    amount: float,
    decision: str,
    risk_level: str
) -> Tuple[bool, str]:
    """determine Deterministic signoff requiremnts based on amount, decision and risk level"""
    reason = []
    if amount > DOA_CFO_THRESHOLD:
        reason.append("amount exceed cfo threshold")
    if risk_level == "high":
        reason.append("risk level assesed as high")
    if decision in ("reject", "escalate"):
        reason.append(f"decision is {decision}")

    if not reason:
        return False, "within policy bounds, standard manager approval aplies" 

    return True, ' ; '.join(reason)
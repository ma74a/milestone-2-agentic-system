from pydantic import BaseModel, Field
from typing import List, Literal


class ProposalInput(BaseModel):
    """Input describing a business, vendor or proposal for the council"""
    title: str=Field(..., description="short title for proposal")
    department: str=Field(..., description="department submitting proposal")
    vendor: str=Field(..., description="vendor submitting proposal")
    amount: float=Field(..., description="amount requested for proposal")
    expected_annual_benefits: float=Field(..., description="expected annual benefits for proposal")
    description: str=Field(..., description="description for proposal")


class FinancialMetrics(BaseModel):
    """Deterministic financial calculations output by python tools"""
    total_cost: float=Field(..., description="total cost of proposal")
    total_benefit: float=Field(..., description="total benefit of proposal")
    net_benefit: float=Field(..., description="net benefit of proposal")
    roi: float=Field(..., description="return on investment of proposal")
    payback_month: float=Field(..., description="payback in months of proposal")
    npv: float=Field(..., description="net present value of proposal")


class DecisionMemo(BaseModel):
    """Structured decision memo output"""
    decision: Literal["approved", "rejected"]=Field(..., description="decision of proposal")
    risk_level: Literal["low", "medium", "high"]=Field(..., description="risk level of proposal")
    doa_tier: Literal["1", "2", "3"]=Field(..., description="delegation of authority tier of proposal")
    need_human_review: bool=Field(..., description="whether proposal needs human review")
    executive_summary: str=Field(..., description="excutive summary for proposal")
    recommended_action: str=Field(..., description="recommendation for proposal")


class AgentStepTrace(BaseModel):
    """Human readable log entry of one agent tool for ui and cli display"""
    speaker: str=Field(..., description="speaker of agent step trace")
    step_type: Literal["tool", "reasoning"]=Field(..., description="step type of agent step trace")
    content: str=Field(..., description="content of agent step trace")


class CouncilResult(BaseModel):
    """Complete output returned by AI council for a proposal"""
    proposal: ProposalInput
    memo: DecisionMemo
    trace: List[AgentStepTrace]=Field(default_factory=List)
    run_id: str|None=None

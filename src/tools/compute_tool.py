from typing import Dict, Any, Optional
import logging
import json

logger = logging.getLogger(__name__)

class ComputeTool:
    """
    Business modeling and code execution for financial calculations.
    Can execute Python code snippets for complex calculations.
    """

    def __init__(self):
        # TODO: Set up sandboxed execution environment if needed
        pass

    def calculate_unit_economics(
        self,
        cac: float,
        ltv: float,
        churn_rate: float,
        gross_margin: float
    ) -> Dict[str, Any]:
        """
        Calculates unit economics metrics.
        
        Args:
            cac: Customer Acquisition Cost
            ltv: Lifetime Value
            churn_rate: Monthly churn rate (0-1)
            gross_margin: Gross margin percentage (0-1)
            
        Returns:
            Dictionary with calculated metrics
        """
        logger.info("Calculating unit economics")
        
        ltv_cac_ratio = ltv / cac if cac > 0 else 0
        payback_period = cac / (ltv * (1 - churn_rate)) if ltv > 0 else 0
        
        return {
            "ltv_cac_ratio": round(ltv_cac_ratio, 2),
            "payback_period_months": round(payback_period, 2),
            "gross_margin": round(gross_margin * 100, 2),
            "healthy_ratio": ltv_cac_ratio >= 3
        }

    def project_revenue(
        self,
        initial_customers: int,
        growth_rate: float,
        arpu: float,
        months: int = 36
    ) -> Dict[str, Any]:
        """
        Projects revenue over time.
        
        Args:
            initial_customers: Starting number of customers
            growth_rate: Monthly growth rate (0-1)
            arpu: Average Revenue Per User
            months: Number of months to project
            
        Returns:
            Dictionary with monthly projections
        """
        logger.info(f"Projecting revenue for {months} months")
        
        projections = []
        customers = initial_customers
        total_revenue = 0
        
        for month in range(1, months + 1):
            customers = int(customers * (1 + growth_rate))
            monthly_revenue = customers * arpu
            total_revenue += monthly_revenue
            
            projections.append({
                "month": month,
                "customers": customers,
                "monthly_revenue": round(monthly_revenue, 2),
                "cumulative_revenue": round(total_revenue, 2)
            })
        
        return {
            "projections": projections,
            "total_revenue": round(total_revenue, 2),
            "final_customers": customers
        }

    def execute_code(self, code: str, context: Optional[Dict[str, Any]] = None) -> Any:
        """
        Executes Python code in a controlled environment.
        WARNING: Only use with trusted code.
        
        Args:
            code: Python code string to execute
            context: Optional context variables to inject
            
        Returns:
            Result of code execution
        """
        logger.warning("Executing user-provided code - ensure sandboxing is enabled")
        # TODO: Implement sandboxed execution (e.g., using RestrictedPython or Docker)
        # For now, this is a placeholder
        try:
            if context:
                exec(code, context)
            else:
                exec(code)
            return {"status": "success", "result": "Code executed"}
        except Exception as e:
            logger.error(f"Code execution error: {e}")
            return {"status": "error", "error": str(e)}


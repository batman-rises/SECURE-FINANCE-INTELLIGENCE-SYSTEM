from fastapi import APIRouter, HTTPException

from src.simulation.loan_data import generate_loan_data
from src.simulation.monte_carlo import simulate_portfolio_losses
from src.simulation.npa_analysis import analyse_npa_risk

router = APIRouter(
    prefix="/simulation",
    tags=["Financial Risk Simulation"]
)


@router.get("/monte-carlo")
def run_monte_carlo_simulation():

    try:
        # Generate a synthetic loan portfolio
        loan_data = generate_loan_data(1000)

        # Run Monte Carlo financial risk simulation
        results = simulate_portfolio_losses(
            loan_data,
            number_of_simulations=10000
        )

        # Remove individual simulation values from the API response
        results.pop("simulated_losses", None)

        return {
            "status": "success",
            "message": "Monte Carlo simulation completed",
            "results": results
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Simulation failed: {str(e)}"
        )

@router.get("/npa-analysis")
def run_npa_analysis():

    try:
        # Generate the synthetic loan portfolio
        loan_data = generate_loan_data(1000)

        # Analyse NPA and credit risk
        results = analyse_npa_risk(loan_data)

        return {
            "status": "success",
            "message": "NPA analysis completed",
            "results": results
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"NPA analysis failed: {str(e)}"
        )
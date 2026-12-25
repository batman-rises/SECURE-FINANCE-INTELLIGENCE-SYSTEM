
def analyse_npa_risk(loan_data):
    """
    Calculate NPA and credit-risk statistics
    from a simulated loan portfolio.
    """

    # Calculate the total number of loans
    total_loans = len(loan_data)

    # Count NPA and non-NPA loans
    npa_loans = int(loan_data["is_npa"].sum())
    standard_loans = total_loans - npa_loans

    # Calculate total outstanding loan amount
    total_outstanding = loan_data["outstanding_amount"].sum()

    # Calculate outstanding amount associated with NPAs
    npa_outstanding = loan_data.loc[
        loan_data["is_npa"] == 1,
        "outstanding_amount"
    ].sum()

    # Calculate NPA ratio by number of loans
    npa_ratio = (
        (npa_loans / total_loans) * 100
        if total_loans > 0 else 0
    )

    # Calculate Gross NPA ratio by outstanding amount
    gross_npa_ratio = (
        (npa_outstanding / total_outstanding) * 100
        if total_outstanding > 0 else 0
    )

    return {
        "total_loans": total_loans,
        "npa_loans": npa_loans,
        "standard_loans": standard_loans,
        "npa_ratio": round(npa_ratio, 2),
        "total_outstanding": round(float(total_outstanding), 2),
        "npa_outstanding": round(float(npa_outstanding), 2),
        "gross_npa_ratio": round(gross_npa_ratio, 2)
    }

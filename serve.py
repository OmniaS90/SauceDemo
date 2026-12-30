"""Keeps TC-001 available in the Prefect dashboard, ready for Run. Stop with Ctrl+C."""
from flow import order_processing

if __name__ == "__main__":
    order_processing.serve(name="tc-001-on-demand", tags=["tc-001"])

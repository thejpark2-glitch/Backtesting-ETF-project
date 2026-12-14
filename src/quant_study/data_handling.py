import yaml
import yfinance as yf
import pandas as pd

def load_config(path: str) -> dict:
    """
    Load a YAML configuration file and return its contents as a dictionary.

    Args:
        path (str): The path to the YAML configuration file.
    """
    with open(path, "r") as file:
        return yaml.safe_load(file)

def download_etf(tickers: list, start_date: str, end_date: str, raw_path: str) -> pd.DataFrame:
    """
    Returns ETF data for the specified tickers and date range, and save it to the path given as raw path

    Args:
        tickers (list): List of ETF tickers to download.
        start_date (str): Start date for the data in "YYYY-MM-DD" format.
        end_date (str): End date for the data in "YYYY-MM-DD" format.
        raw_path (str): Path to save the downloaded data as a Parquet file.
    """
    # Download data using yfinance
    data = yf.download(tickers, start=start_date, end=end_date, auto_adjust=False)
    data.to_parquet(raw_path)
    return data

def validate_and_download_etf(tickers: list, start_date: str, end_date: str, raw_path: str) -> pd.DataFrame:
    """
    Similar to download_etf, download ETF data and validate it with a few assertions.

    Args:
        tickers (list): List of ETF tickers to download.
        start_date (str): Start date for the data in "YYYY-MM-DD" format.
        end_date (str): End date for the data in "YYYY-MM-DD" format.
        raw_path (str): Path to save the downloaded data as a Parquet file.
    """
    # Download data using yfinance
    data = yf.download(tickers, start=start_date, end=end_date, auto_adjust=False)
    
    # Validate the downloaded data
    validate_data(data)
    data.to_parquet(raw_path)    
    return data

def validate_data(data: pd.DataFrame) -> None:
    """
    Validate the downloaded ETF data with a few assertions

    Args:
        data (pd.DataFrame): The ETF data to validate.
    """
    if data.empty:
        raise ValueError("Downloaded data is empty.")
    if data.index.has_duplicates:
        raise ValueError("Downloaded data contains duplicate indices.")
    if data.isna().any().any():
        raise ValueError("Downloaded data contains missing values.")
    if (data["Close"] <= 0).any().any():
        raise ValueError("Downloaded data contains non-positive closing prices.")

def save_snapshot(data: pd.DataFrame, snapshot_path: str) -> None:
    """
    Save a snapshot of the ETF data to a Parquet file.

    Args:
        data (pd.DataFrame): The ETF data to save.
        snapshot_path (str): Path to save the snapshot as a Parquet file.
    """
    data.to_parquet(snapshot_path)

if __name__ == "__main__":
    # Load configuration
    config = load_config("config/baseline.yaml")
    tickers = config["data"]["tickers"]
    start_date = config["data"]["start_date"]
    end_date = config["data"]["end_date"]
    raw_path = config["data"]["raw_path"]
    
    # Download ETF data after validating it
    etf_data = validate_and_download_etf(tickers, start_date, end_date, raw_path)
    
    # Save a snapshot of the data
    save_snapshot(etf_data, raw_path)
    print("Shape:", etf_data.shape)
    print("Date range:", etf_data.index.min(), "to", etf_data.index.max())
    print("Missing per column:\n", etf_data.isna().sum())
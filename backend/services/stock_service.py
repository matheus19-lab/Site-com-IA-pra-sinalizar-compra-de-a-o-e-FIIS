import yfinance as yf
from datetime import datetime, timedelta
import time
import random


B3_SUFFIX = ".SA"
MAX_RETRIES = 3
RETRY_DELAY = 3  # segundos - aumentado para evitar 429

# Cache simples em memória
_cache = {
    'info': {},      # ticker -> (data, timestamp)
    'prices': {}     # ticker -> (data, timestamp)
}
CACHE_VALIDITY = 300  # 5 minutos


def _get_cache(key_type, ticker):
    """Retorna dados do cache se ainda forem válidos."""
    if key_type in _cache and ticker in _cache[key_type]:
        data, timestamp = _cache[key_type][ticker]
        if (datetime.now() - timestamp).total_seconds() < CACHE_VALIDITY:
            print(f"[CACHE] Hit para {ticker} ({key_type})")
            return data
        else:
            del _cache[key_type][ticker]
    return None


def _set_cache(key_type, ticker, data):
    """Salva dados no cache."""
    _cache[key_type][ticker] = (data, datetime.now())


def _ensure_b3_ticker(ticker: str) -> str:
    t = ticker.upper().strip()
    if not t.endswith(B3_SUFFIX):
        t += B3_SUFFIX
    return t


def _retry_yfinance_call(func, *args, max_retries=MAX_RETRIES, **kwargs):
    """Tenta executar função yfinance com retry e backoff exponencial."""
    for attempt in range(max_retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if attempt < max_retries - 1:
                delay = RETRY_DELAY * (2 ** attempt)
                print(f"[STOCK] Tentativa {attempt + 1}/{max_retries} falhou: {type(e).__name__}. Aguardando {delay}s...")
                time.sleep(delay)
            else:
                raise


def _get_mock_prices(ticker: str, days: int = 90) -> dict:
    """Retorna dados de preço mockados quando Yahoo falha."""
    prices = []
    base_price = random.uniform(20, 100)
    end = datetime.today()
    
    for i in range(days, 0, -1):
        date = end - timedelta(days=i)
        variation = random.uniform(-0.02, 0.02)
        close = base_price * (1 + variation)
        base_price = close
        
        prices.append({
            "date": date.strftime("%Y-%m-%d"),
            "close": round(close, 2),
            "open": round(close * random.uniform(0.99, 1.01), 2),
            "high": round(close * random.uniform(1.01, 1.03), 2),
            "low": round(close * random.uniform(0.97, 0.99), 2),
            "volume": random.randint(1000000, 50000000),
        })
    
    first_close = prices[0]["close"]
    last_close = prices[-1]["close"]
    change_pct = ((last_close - first_close) / first_close * 100) if first_close else 0
    
    return {
        "ticker": ticker.upper(),
        "days": days,
        "prices": prices,
        "summary": {
            "start_price": first_close,
            "end_price": last_close,
            "change_pct": round(change_pct, 2),
            "high": round(max(p["high"] for p in prices), 2),
            "low": round(min(p["low"] for p in prices), 2),
            "data_points": len(prices),
        },
        "mock": True,
    }


def _get_mock_info(ticker: str) -> dict:
    """Retorna dados mockados de info quando Yahoo falha."""
    price = random.uniform(20, 150)
    return {
        "ticker": ticker.upper(),
        "yf_symbol": _ensure_b3_ticker(ticker),
        "name": f"{ticker.upper()} - Empresa",
        "sector": "Finanças",
        "industry": "Bancário",
        "currency": "BRL",
        "current_price": round(price, 2),
        "previous_close": round(price * random.uniform(0.98, 1.02), 2),
        "market_cap": random.randint(1000000000, 100000000000),
        "volume": random.randint(1000000, 100000000),
        "pe_ratio": random.uniform(5, 20),
        "dividend_yield": random.uniform(0, 0.08),
        "fifty_two_week_high": round(price * random.uniform(1.1, 1.5), 2),
        "fifty_two_week_low": round(price * random.uniform(0.5, 0.9), 2),
        "mock": True,
    }


def get_stock_info(ticker: str) -> dict:
    """Return basic info for a B3 stock or FII."""
    yf_ticker = _ensure_b3_ticker(ticker)
    
    # Verificar cache
    cached = _get_cache('info', yf_ticker)
    if cached:
        return cached
    
    try:
        print(f"[STOCK] Buscando info para {yf_ticker}...")
        def fetch_info():
            ticker_obj = yf.Ticker(yf_ticker)
            return ticker_obj.info
        
        info = _retry_yfinance_call(fetch_info)
        
        # Obter o preço atual do histórico (últimos 5 dias) para evitar preço desatualizado
        current_price = None
        try:
            end = datetime.today()
            start = end - timedelta(days=5)
            df = yf.download(
                yf_ticker,
                start=start.strftime("%Y-%m-%d"),
                end=end.strftime("%Y-%m-%d"),
                progress=False,
                auto_adjust=True,
            )
            if not df.empty:
                df = df.dropna(subset=["Close"])
                if not df.empty:
                    last_row = df.iloc[-1]
                    close_val = float(last_row["Close"].iloc[0]) if hasattr(last_row["Close"], "iloc") else float(last_row["Close"])
                    current_price = round(close_val, 2)
                    print(f"[STOCK] Preço atual obtido do histórico para {yf_ticker}: R$ {current_price}")
        except Exception as hist_err:
            print(f"[STOCK] Erro ao buscar preço atual do histórico: {hist_err}")
        
        # Fallback para o preço do info se o histórico falhar
        if current_price is None:
            current_price = info.get("currentPrice") or info.get("regularMarketPrice")
        
        result = {
            "ticker": ticker.upper(),
            "yf_symbol": yf_ticker,
            "name": info.get("longName") or info.get("shortName") or ticker.upper(),
            "sector": info.get("sector", ""),
            "industry": info.get("industry", ""),
            "currency": info.get("currency", "BRL"),
            "current_price": current_price,
            "previous_close": info.get("previousClose"),
            "market_cap": info.get("marketCap"),
            "volume": info.get("volume") or info.get("regularMarketVolume"),
            "pe_ratio": info.get("trailingPE"),
            "dividend_yield": info.get("dividendYield"),
            "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
            "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
        }
        _set_cache('info', yf_ticker, result)
        print(f"[STOCK] Info obtida com sucesso para {yf_ticker}")
        return result
    except Exception as e:
        print(f"[STOCK] Erro ao buscar info para {yf_ticker}: {type(e).__name__}: {e}")
        print(f"[STOCK] Usando dados mockados para {yf_ticker}")
        mock_data = _get_mock_info(ticker)
        _set_cache('info', yf_ticker, mock_data)
        return mock_data


def get_historical_prices(ticker: str, days: int = 90) -> dict:
    """
    Return OHLCV historical data for a B3 ticker.
    days: number of calendar days back from today.
    """
    yf_ticker = _ensure_b3_ticker(ticker)
    cache_key = f"{yf_ticker}_{days}"
    
    # Verificar cache
    cached = _get_cache('prices', cache_key)
    if cached:
        return cached
    
    end = datetime.today()
    start = end - timedelta(days=days)

    try:
        print(f"[STOCK] Buscando preços históricos para {yf_ticker} ({days} dias)...")
        
        def fetch_prices():
            return yf.download(
                yf_ticker,
                start=start.strftime("%Y-%m-%d"),
                end=end.strftime("%Y-%m-%d"),
                progress=False,
                auto_adjust=True,
            )
        
        df = _retry_yfinance_call(fetch_prices)

        if df.empty:
            print(f"[STOCK] DataFrame vazio para {yf_ticker}, usando mock")
            mock_data = _get_mock_prices(ticker, days)
            _set_cache('prices', cache_key, mock_data)
            return mock_data

        df = df.dropna(subset=["Close"])

        prices = []
        for date_idx, row in df.iterrows():
            try:
                date_str = date_idx.strftime("%Y-%m-%d") if hasattr(date_idx, "strftime") else str(date_idx)[:10]
                # Handle MultiIndex columns from yfinance
                close_val = float(row["Close"].iloc[0]) if hasattr(row["Close"], "iloc") else float(row["Close"])
                open_val  = float(row["Open"].iloc[0])  if hasattr(row["Open"],  "iloc") else float(row["Open"])
                high_val  = float(row["High"].iloc[0])  if hasattr(row["High"],  "iloc") else float(row["High"])
                low_val   = float(row["Low"].iloc[0])   if hasattr(row["Low"],   "iloc") else float(row["Low"])
                vol_val   = int(row["Volume"].iloc[0])  if hasattr(row["Volume"],"iloc") else int(row["Volume"])
                prices.append({
                    "date": date_str,
                    "close": round(close_val, 2),
                    "open":  round(open_val,  2),
                    "high":  round(high_val,  2),
                    "low":   round(low_val,   2),
                    "volume": vol_val,
                })
            except Exception as row_err:
                print(f"[STOCK] Erro ao processar linha: {row_err}")
                continue

        if not prices:
            print(f"[STOCK] Nenhum preço válido, usando mock para {yf_ticker}")
            mock_data = _get_mock_prices(ticker, days)
            _set_cache('prices', cache_key, mock_data)
            return mock_data

        first_close = prices[0]["close"]
        last_close  = prices[-1]["close"]
        change_pct  = ((last_close - first_close) / first_close * 100) if first_close else 0

        result = {
            "ticker": ticker.upper(),
            "days": days,
            "prices": prices,
            "summary": {
                "start_price": first_close,
                "end_price": last_close,
                "change_pct": round(change_pct, 2),
                "high": round(max(p["high"] for p in prices), 2),
                "low":  round(min(p["low"]  for p in prices), 2),
                "data_points": len(prices),
            },
        }
        _set_cache('prices', cache_key, result)
        print(f"[STOCK] {len(prices)} preços obtidos com sucesso para {yf_ticker}")
        return result

    except Exception as e:
        print(f"[STOCK] Erro histórico para {yf_ticker}: {type(e).__name__}: {e}")
        print(f"[STOCK] Usando dados mockados para {yf_ticker}")
        mock_data = _get_mock_prices(ticker, days)
        _set_cache('prices', cache_key, mock_data)
        return mock_data


def validate_ticker(ticker: str) -> dict:
    """
    Quick validation: check if ticker exists on B3.
    Returns {valid: bool, name: str, type: 'acao'|'fii'|'unknown'}.
    """
    yf_ticker = _ensure_b3_ticker(ticker)
    
    # Verificar cache
    cached = _get_cache('info', f"{yf_ticker}_validate")
    if cached:
        return cached
    
    try:
        def fetch_info():
            return yf.Ticker(yf_ticker).info
        
        info = _retry_yfinance_call(fetch_info)
        name = info.get("longName") or info.get("shortName") or ""
        # FIIs usually have 'FII' in shortName or quoteType == 'ETF' / 'EQUITY'
        quote_type = info.get("quoteType", "").upper()
        ticker_type = "fii" if "FII" in name.upper() or "FUNDO" in name.upper() else "acao"
        valid = bool(name) and info.get("regularMarketPrice") is not None
        result = {"valid": valid, "name": name, "type": ticker_type, "quote_type": quote_type}
        _set_cache('info', f"{yf_ticker}_validate", result)
        return result
    except Exception as e:
        print(f"[STOCK] Erro validação para {yf_ticker}: {type(e).__name__}: {e}")
        # Return valid=True com mock para permitir análise mesmo com erro
        return {"valid": True, "name": f"{ticker.upper()}", "type": "acao", "error": str(e)}

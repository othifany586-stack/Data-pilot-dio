from pathlib import Path
import pandas as pd

STATUS_ALIASES = {
    "concluido": "concluido",
    "concluida": "concluido",
    "concluído": "concluido",
    "concluída": "concluido",
    "cancelado": "cancelado",
    "cancelada": "cancelado",
}

def prepare_sales(input_path: str | Path) -> pd.DataFrame:
    input_path = Path(input_path)
    if not input_path.exists():
        raise FileNotFoundError(f"Arquivo de vendas não encontrado: {input_path}")
    if input_path.suffix.lower() == ".csv":
        df = pd.read_csv(input_path, sep=";", decimal=",")
    else:
        df = pd.read_excel(input_path)
    df = df.drop_duplicates()
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    required = {"data", "pedido", "categoria", "status", "cliente", "cidade", "quantidade", "preco"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Colunas ausentes: {', '.join(sorted(missing))}")
    df["data"] = pd.to_datetime(df["data"], dayfirst=True, errors="coerce")
    df["status"] = df["status"].astype(str).str.strip().str.lower().map(
        lambda value: STATUS_ALIASES.get(value, value)
    )
    for column in ("categoria", "cidade", "cliente", "pedido"):
        df[column] = df[column].astype(str).str.strip()
    df["categoria"] = df["categoria"].str.title()
    df["cidade"] = df["cidade"].str.title()
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0)
    df["preco"] = pd.to_numeric(df["preco"], errors="coerce").fillna(0)
    df["receita"] = df["quantidade"] * df["preco"]
    return df.dropna(subset=["data", "pedido"])

def save_clean_sales(df: pd.DataFrame, output_path: str | Path) -> None:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, sep=";", decimal=",", index=False)

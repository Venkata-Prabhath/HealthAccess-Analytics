from pathlib import Path

from src.ingestion.readers import list_input_files, read_csv, read_html_table

ROOT = Path(__file__).resolve().parents[1]


def test_source_inventory_and_actual_inputs():
    files = list_input_files(ROOT / "data" / "raw")
    assert len(files) == 42
    assert sum(path.suffix.lower() == ".csv" for path in files) == 35
    assert sum(path.suffix.lower() == ".pdf" for path in files) == 2


def test_csv_ingestion_preserves_source_tokens(tmp_path):
    source = tmp_path / "sample.csv"
    source.write_text("District,Count,Note\nA,0,NA\nB,12,*\n", encoding="utf-8")
    frame = read_csv(source)
    assert frame.loc[0, "Count"] == "0"
    assert frame.loc[0, "Note"] == "NA"
    assert frame.loc[1, "Note"] == "*"


def test_actual_sas_html_xls_table_expands_colspan():
    table, info = read_html_table(ROOT / "data" / "raw" / "ALL.xls")
    assert table.shape == (36, 398)
    assert info["table_count"] == 1
    assert table.iloc[1, 0].startswith("Total number of pregnant women")
    assert table.iloc[1, 1] == table.iloc[1, 0]
    assert table.iloc[2, 0] == "2019-20"
    assert table.iloc[2, 1] == "2018-19"

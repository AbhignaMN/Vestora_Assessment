import endp

def test_oversell_rejects_whole_sale(tmp_path, monkeypatch):
    f = tmp_path / "t.csv"
    f.write_text(
        "txn_id,investor,date,type,units,price\n"
        "T1,A,2026-01-01,BUY,10,5\n"
        "T2,A,2026-01-02,SELL,15,9\n"
        "T3,A,2026-01-03,SELL,4,7\n"
    )
    monkeypatch.setattr(endp, "CSV_FILE", f)
    assert endp.report()["A"] == {"units": "6", "cost": "30.00", "gain": "8.00"}

    #Test to add (test_endp.py, run with python -m pytest):
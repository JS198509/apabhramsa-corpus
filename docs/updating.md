# Updating the data

The working database lives as `apabhramsa_term_database_vN.xlsx` in Drive (rebuilt by the
Apabhraṃśa pipeline; the Jaina_Doha stratum from the Paramātmaprakāśa work joins it at the
close-out of that project). The repo is rebuilt from the newest `vN`:

```bash
python3 scripts/export_public.py path/to/apabhramsa_term_database_vN.xlsx
python3 scripts/validate.py
git add -A && git commit -m "Update data from vN" && git push
```

`data/SOURCE.json` records which workbook version the data comes from. A weekly scheduled task
checks Drive for a newer `vN` and runs exactly these steps.

New sheets in the workbook are **not** exported until added to `SPEC` in `export_public.py`
(the script warns). Rights-restricted material is handled by `RESTRICTED_*` rules in the same file.
